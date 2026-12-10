#!/usr/bin/env python3
"""Assemble Episode 1 in the approved still-image documentary style.

The camera moves over AI-generated stills; the depicted characters do not move.
Run from any directory after all approved narration is available. The program
fails rather than falling back to unapproved narration. Requires numpy, scipy,
soundfile and imageio-ffmpeg. Subtitles are approximate, not forced-aligned.
"""
import json
import math
import re
import subprocess
import tempfile
from math import gcd
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / 'playlist/timetravel/ep01/full/scenes.json'
VOICE = ROOT / 'playlist/timetravel/ep01/full/voice-script.txt'
APPROVED = ROOT / 'audio/timetravel/ep01-full-approved'
SUBTITLES = ROOT / 'playlist/timetravel/ep01/full/documentary-subtitles-hi.srt'
OUTPUT = ROOT / 'video/timetravel/ep01-full-documentary.mp4'
FF = imageio_ffmpeg.get_ffmpeg_exe()
SR, FPS, GAP = 44100, 30, .25
IMAGES = {
    'lab': ['assets/timetravel/documentary/gupta-detail-lab.jpg', 'assets/timetravel/documentary/gupta-style-lab-v2.jpg'],
    'slip': ['assets/timetravel/documentary/full/slip.jpg', 'assets/timetravel/documentary/gupta-detail-lab.jpg'],
    'arrival': ['assets/timetravel/documentary/full/arrival.jpg', 'assets/timetravel/documentary/gupta-detail-arrival.jpg'],
    'explore': ['assets/timetravel/documentary/full/village.jpg', 'assets/timetravel/documentary/gupta-detail-arrival.jpg', 'assets/timetravel/documentary/full/arrival.jpg'],
    'army': ['assets/timetravel/documentary/full/army.jpg', 'assets/timetravel/documentary/full/village.jpg'],
    'rescue': ['assets/timetravel/documentary/full/rescue.jpg', 'assets/timetravel/documentary/full/army.jpg'],
    'outro': ['assets/timetravel/documentary/full/portal.jpg', 'assets/timetravel/documentary/gupta-detail-arrival.jpg'],
}


def timecode(seconds):
    ms = round(seconds * 1000)
    return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'


def groups(text, limit=38):
    lines, line = [], ''
    for word in text.split():
        candidate = (line + ' ' + word).strip()
        if len(candidate) > limit and line:
            lines.append(line)
            line = word
        else:
            line = candidate
    if line: lines.append(line)
    return ['\n'.join(lines[i:i+2]) for i in range(0, len(lines), 2)]


def run(cmd):
    subprocess.run(cmd, check=True)


def main():
    cfg = json.loads(CONFIG.read_text(encoding='utf-8'))
    matches = [re.fullmatch(r'\[([^]]+)\]\s*(.*)', line) for line in VOICE.read_text(encoding='utf-8').splitlines() if line.strip()]
    entries = [(scene, Path(path)) for scene in cfg['scenes'] for path in scene['audio']]
    if not all(matches) or len(entries) != len(matches):
        raise ValueError('Voice script and scene audio list must agree')
    # Validate all inputs before creating an incomplete final video.
    paths = []
    for (_, original), match in zip(entries, matches):
        if match.group(1).lower() not in original.stem:
            raise ValueError(f'Speaker mismatch for {original}')
        path = APPROVED / original.name if match.group(1) == 'NARRATOR' else ROOT / original
        if not path.is_file(): raise FileNotFoundError(f'Missing required recording: {path}')
        paths.append(path)
    for images in IMAGES.values():
        for img in images:
            if not (ROOT / img).is_file(): raise FileNotFoundError(img)
    cues, audio, scene_samples, position = [], [], {}, 0
    for ((scene, _), match, path) in zip(entries, matches, paths):
        wave, rate = sf.read(path, dtype='float32', always_2d=True)
        wave = wave.mean(axis=1)
        if rate != SR:
            g = gcd(rate, SR)
            wave = resample_poly(wave, SR//g, rate//g).astype('float32')
        scene_samples.setdefault(scene['id'], 0)
        pause = np.zeros(int(GAP*SR), dtype='float32')
        scene_samples[scene['id']] += len(wave) + len(pause)
        parts = groups(match.group(2))
        weights = [len(part.replace('\n', '')) for part in parts]
        start = position / SR
        cursor = start
        for i, (part, weight) in enumerate(zip(parts, weights)):
            end = start + len(wave)/SR if i == len(parts)-1 else cursor + len(wave)/SR * weight/sum(weights)
            cues.append((cursor, end, part)); cursor = end
        audio.extend((wave, pause)); position += len(wave) + len(pause)
    duration = position / SR
    if not 240 <= duration <= 300:
        raise ValueError(f'Dialogue length {duration:.1f}s is outside 4–5 minutes; adjust script')
    SUBTITLES.write_text('\n\n'.join(f'{i}\n{timecode(a)} --> {timecode(b)}\n{text}' for i,(a,b,text) in enumerate(cues,1))+'\n',encoding='utf-8')
    dialogue = np.concatenate(audio)
    t = np.arange(len(dialogue), dtype='float32') / SR
    fade = np.minimum(1, np.minimum(t/2, np.maximum(0, (duration-t)/2)))
    score = (.008*np.sin(2*np.pi*110*t) + .005*np.sin(2*np.pi*164.81*t))*fade
    for i in range(int(duration/2)+1):
        start=int(i*2*SR); stop=min(len(t),start+int(1.5*SR))
        x=np.arange(stop-start,dtype='float32')/SR
        freq=[220,261.63,293.66,329.63,293.66,261.63,196,220][i%8]
        score[start:stop]+=.007*np.sin(2*np.pi*freq*x)*np.exp(-x*2.3)*fade[start:stop]
    OUTPUT.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='tt-doc-') as td:
        tmp=Path(td); wav=tmp/'mix.wav'
        sf.write(wav,np.clip(dialogue+score,-.97,.97),SR)
        pieces=[]
        for i,scene in enumerate(cfg['scenes']):
            sid=scene['id']; frames=math.ceil(scene_samples[sid]/SR*FPS)
            # Cut between relevant illustrations at most every 12 seconds;
            # each shot also has a slow push-in or pull-out. All are stills.
            remaining=frames; shot=0
            while remaining:
                shotframes=min(remaining, 12*FPS)
                out=tmp/f'{i:02d}-{shot:02d}.mp4'; pieces.append(out)
                if shot % 2:
                    zoom="max(1.09-on*0.00025,1.0)"
                else:
                    zoom="min(1+on*0.00025,1.09)"
                vf=("scale=1600:900:force_original_aspect_ratio=increase,crop=1600:900,"
                    f"zoompan=z='{zoom}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1280x720:fps={FPS},"
                    "setsar=1,format=yuv420p")
                img=IMAGES[sid][shot % len(IMAGES[sid])]
                run([FF,'-y','-loglevel','error','-loop','1','-framerate',str(FPS),'-i',str(ROOT/img),'-vf',vf,'-frames:v',str(shotframes),'-an','-c:v','libx264','-preset','veryfast','-crf','20',str(out)])
                remaining-=shotframes; shot+=1
            print(f'Rendered {sid}: {frames/FPS:.1f}s ({shot} shots)',flush=True)
        concat=tmp/'concat.txt'; concat.write_text(''.join(f"file '{p}'\n" for p in pieces))
        subs=str(SUBTITLES).replace(':','\\:').replace("'","\\'")
        fonts=str(ROOT/'tools/fonts').replace(':','\\:')
        vf=("scale=1920:1080:flags=lanczos,drawbox=x=0:y=ih-155:w=iw:h=155:color=black@0.72:t=fill,"
            f"subtitles=filename='{subs}':fontsdir='{fonts}':force_style='FontName=Noto Sans Devanagari,FontSize=15,PrimaryColour=&H00FFFFFF,Outline=1,Shadow=0,Alignment=2,MarginV=14'")
        run([FF,'-y','-loglevel','error','-f','concat','-safe','0','-i',str(concat),'-i',str(wav),'-vf',vf,'-c:v','libx264','-pix_fmt','yuv420p','-preset','veryfast','-crf','21','-c:a','aac','-b:a','160k','-movflags','+faststart','-shortest',str(OUTPUT)])
    print(f'Created {OUTPUT} ({duration:.1f}s); subtitles {SUBTITLES}')

if __name__ == '__main__': main()
