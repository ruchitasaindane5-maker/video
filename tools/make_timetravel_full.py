#!/usr/bin/env python3
"""CPU-only, stylized 2D Episode 1 assembly (not realistic 3D animation).

Requires Pillow, NumPy, soundfile, scipy and imageio-ffmpeg. Scene dialogue is
read in scenes.json order; voice-script.txt must use the same order. Subtitles
are approximate proportional timings, not forced alignment. Draw at 960x540,
then scale to 1920x1080 for delivery. Run from repository root.
"""
import bisect
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw
from scipy.signal import resample_poly
from math import gcd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_timetravel_preview import draw_person, draw_tiko, draw_cart, draw_gopuram, draw_palm

ROOT = Path(__file__).resolve().parent.parent
CFG = ROOT / 'playlist/timetravel/ep01/full/scenes.json'
SCRIPT = ROOT / 'playlist/timetravel/ep01/full/voice-script.txt'
OUTPUT = ROOT / 'video/timetravel/ep01-full-draft.mp4'
SUBS = ROOT / 'playlist/timetravel/ep01/full/subtitles-hi.srt'
W, H, FPS, SR = 960, 540, 12, 44100


def stamp(s):
    ms = int(round(s * 1000))
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'


def wrap_words(s, limit=30):
    lines, line = [], ''
    for word in s.split():
        candidate = (line + ' ' + word).strip()
        if len(candidate) > limit and line:
            lines.append(line)
            line = word
        else:
            line = candidate
    if line:
        lines.append(line)
    return lines


def base_image(scene):
    im = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(im)
    lab = scene in ('lab', 'slip')
    for y in range(H):
        q = y / H
        if lab:
            c = (int(15 + 12*q), int(24 + 15*q), int(46 + 27*q)) if y < 355 else (26, 40, 53)
        else:
            c = (int(243 - 40*q), int(160 - 42*q), int(90 - 20*q)) if y < 350 else (151, 105, 64)
        d.line((0,y,W,y), fill=c)
    if lab:
        d.rectangle((40, 60, 300, 230), fill=(20, 48, 65), outline=(73, 145, 159), width=4)
        for x in range(65, 280, 32):
            d.line((x, 100, x, 195), fill=(39, 99, 110), width=2)
        d.rectangle((680, 125, 915, 285), fill=(29, 49, 69), outline=(95, 161, 168), width=4)
        d.rectangle((700, 150, 895, 250), fill=(25, 85, 100))
        d.line((0, 355, W, 355), fill=(99, 119, 126), width=3)
        for x in range(0, W, 100):
            d.line((480, 355, x, 540), fill=(43, 62, 72), width=1)
    else:
        d.ellipse((720, 45, 815, 140), fill=(255, 215, 154))
        draw_gopuram(d, 150, 354, 165, 220, (125, 77, 56, 255))
        draw_palm(d, 790, 350, .65, (94, 71, 43, 255))
        draw_palm(d, 585, 350, .45, (94, 71, 43, 255))
        d.rectangle((0, 350, W, 360), fill=(185, 134, 82))
    return im


def draw_frame(bg, scene, local, dur, global_t, speaker, level):
    im = bg.copy(); d = ImageDraw.Draw(im, 'RGBA')
    lab = scene in ('lab', 'slip')
    p = min(1, local/max(dur, .01))
    if lab:
        cx, cy = 485, 260
        pulse = (math.sin(global_t*3)+1)*.5
        if scene == 'slip':
            cx += int(7*math.sin(global_t*13)); cy += int(4*math.cos(global_t*11))
            pulse = .8 + .2*math.sin(global_t*9)
        d.ellipse((cx-115,cy-160,cx+115,cy+125), outline=(65,180,220,255), width=12)
        d.ellipse((cx-96,cy-140,cx+96,cy+106), fill=(24, int(55+45*pulse), int(85+65*pulse), 255), outline=(114,225,245,255), width=3)
        for r in (30,55,80):
            d.ellipse((cx-r,cy-r,cx+r,cy+r), outline=(45, 140+int(50*pulse), 190, 255), width=2)
        ax, nx, gy = 330, 630, 475
    else:
        # Distant travellers and cart move across the village without replacing action with stills.
        for i in range(3):
            x = int((i*310 + global_t*(9+i*3)) % 1150 - 95)
            draw_person(d,x,386,58,(190,170,137,255),(114,87,61,255),(175,125,90,255),global_t*.6+i,walk=True)
        draw_cart(d,int(870-(global_t*11)%1150),390,.6,global_t*.3)
        if scene in ('army', 'rescue'):
            for i in range(3):
                sx=int(1000-((local*20+i*160)%1200))
                draw_person(d,sx,420,110,(110,67,42,255),(83,65,44,255),(169,118,79,255),local*.8+i,walk=True)
                d.line((sx+18,320,sx+18,425), fill=(92,64,44,255), width=3)
        ax, nx, gy = 425, 580, 475
        if scene == 'arrival': ax += int(45*math.sin(p*math.pi)); nx += int(20*p)
        if scene == 'rescue': ax += int(80*math.sin(p*math.pi)); nx -= int(20*p)
    blink = 1 if int(global_t*12)%67 < 2 else 0
    talking = lambda name: level if speaker == name else 0.0
    draw_person(d,ax,gy,180,(39,91,172,255),(31,34,45,255),(194,142,104,255),global_t*.7,walk=scene in ('arrival','rescue'),mouth=talking('aarav'),gesture=.25 if speaker=='aarav' else 0,blink=blink)
    draw_person(d,nx,gy,174,(169,62,73,255),(52,53,81,255),(198,147,109,255),global_t*.5,walk=False,mouth=talking('anaya'),gesture=.4 if speaker=='anaya' else 0,blink=blink,face=-1)
    draw_tiko(d, int((ax+nx)/2), 300, .75 + .04*math.sin(global_t*2), global_t*.35)
    if scene in ('explore','rescue') and speaker == 'villager':
        draw_person(d,735,465,150,(225,207,171,255),(130,97,64,255),(173,123,86,255),global_t*.4,walk=False,mouth=level,gesture=.3,face=-1)
    if scene == 'outro':
        alpha = int(100+50*math.sin(global_t*4))
        d.ellipse((325,65,700,450),outline=(77,220,255,alpha),width=12)
    return im


def main():
    cfg = json.loads(CFG.read_text(encoding='utf-8'))
    lines = [re.match(r'^\[([^]]+)\]\s*(.*)$', line) for line in SCRIPT.read_text(encoding='utf-8').splitlines() if line.strip()]
    if not all(lines): raise ValueError('Invalid voice script line')
    files = [(s, Path(f)) for s in cfg['scenes'] for f in s['audio']]
    if len(files) != len(lines): raise ValueError('Voice script and scene audio count differ')
    clips, segments, cues, now = [], [], [], 0.0
    for (scene, path), match in zip(files, lines):
        speaker = match.group(1).lower()
        if speaker not in path.stem: raise ValueError(f'Speaker mismatch: {path} {speaker}')
        wave, rate = sf.read(ROOT / path, dtype='float32', always_2d=True)
        wave = wave.mean(axis=1)
        if rate != SR:
            g=gcd(rate,SR); wave=resample_poly(wave, SR//g, rate//g).astype('float32')
        duration = len(wave)/SR
        segments.append((now,now+duration,scene['id'],speaker))
        parts = wrap_words(match.group(2))
        total = sum(len(x) for x in parts)
        cursor = now
        for i, part in enumerate(parts):
            end = now+duration if i == len(parts)-1 else cursor+duration*len(part)/total
            cues.append((cursor,end,part)); cursor=end
        clips.extend((wave,np.zeros(int(SR*.22),dtype='float32')))
        now += duration+.22
    SUBS.write_text('\n\n'.join(f'{i}\n{stamp(a)} --> {stamp(b)}\n{text}' for i,(a,b,text) in enumerate(cues,1))+'\n',encoding='utf-8')
    dialogue = np.concatenate(clips)
    duration = len(dialogue)/SR
    t = np.arange(len(dialogue),dtype='float32')/SR
    fade=np.minimum(1,np.minimum(t/2,np.maximum(0,(duration-t)/2)))
    bed=(.011*np.sin(2*np.pi*110*t)+.008*np.sin(2*np.pi*164.81*t))*fade
    for i in range(int(duration/1.7)+1):
        start=int(i*1.7*SR); stop=min(len(t),start+int(1.4*SR))
        x=np.arange(stop-start,dtype='float32')/SR
        freq=[220,261.63,293.66,329.63,293.66,261.63,196,220][i%8]
        bed[start:stop]+=.01*np.sin(2*np.pi*freq*x)*np.exp(-x*2.5)*fade[start:stop]
    mixed=np.clip(dialogue+bed,-.97,.97)
    starts=[s[0] for s in segments]
    scene_bounds={}
    for a,b,scene,speaker in segments:
        if scene not in scene_bounds: scene_bounds[scene]=[a,b]
        else: scene_bounds[scene][1]=b
    backgrounds={scene:base_image(scene) for scene in scene_bounds}
    OUTPUT.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='tt-full-') as td:
        audio=Path(td)/'mix.wav'; sf.write(audio,mixed,SR)
        sub=str(SUBS).replace(':','\\:').replace("'","\\'")
        fonts=str(ROOT/'tools/fonts').replace(':','\\:')
        vf=(f"scale=1920:1080:flags=lanczos,drawbox=x=0:y=ih-155:w=iw:h=155:color=black@0.65:t=fill,"
            f"subtitles=filename='{sub}':fontsdir='{fonts}':force_style='FontName=Noto Sans Devanagari,FontSize=16,PrimaryColour=&H00FFFFFF,Outline=1,Shadow=0,Alignment=2,MarginV=14'")
        cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-i',str(audio),'-vf',vf,'-r','30','-c:v','libx264','-pix_fmt','yuv420p','-preset','veryfast','-crf','22','-c:a','aac','-b:a','160k','-movflags','+faststart','-shortest',str(OUTPUT)]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        try:
            for frame in range(math.ceil(duration*FPS)):
                tm=frame/FPS
                ix=max(0,bisect.bisect_right(starts,tm)-1)
                a,b,scene,speaker=segments[ix]
                if tm>b: speaker=''
                begin,end=scene_bounds[scene]
                sample=int(tm*SR); clip=dialogue[sample:min(sample+int(SR/FPS),len(dialogue))]
                level=min(1,float(np.sqrt(np.mean(clip*clip)))*7) if len(clip) else 0
                im=draw_frame(backgrounds[scene],scene,tm-begin,end-begin,tm,speaker,level)
                proc.stdin.write(im.tobytes())
            proc.stdin.close()
            if proc.wait() != 0: raise RuntimeError('ffmpeg failed')
        except BaseException:
            proc.kill(); proc.wait(); raise
    print(f'Wrote {OUTPUT}, {duration:.1f}s; subtitles {SUBS}')

if __name__=='__main__': main()
