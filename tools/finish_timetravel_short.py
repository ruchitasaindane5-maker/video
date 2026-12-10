#!/usr/bin/env python3
"""Add approximate Hindi subtitles and an original synthesized score to the Ep1 puppet draft.

Run after make_timetravel_ep.py, using its output as --input. This is a simple
CPU-only finishing pass, not a replacement for phoneme-level alignment or 3D.
"""
import argparse
import math
import subprocess
import tempfile
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
# Times are approximate, manually checked against the individual spoken clip
# durations and the 30 fps scene boundaries. Fine timing needs human review.
CUES = [
    (0.0, 3.87, 'आँख खुली… और साल है 1026!'),
    (3.87, 7.3, 'अरे… ये कहाँ हूँ मैं?'),
    (7.3, 12.27, 'ये मिट्टी की सड़क, ये बैलगाड़ी…\nऔर वो इतना ऊँचा मंदिर?'),
    (12.27, 14.8, 'आरव, संभल के! लोग हमें देख रहे हैं।'),
    (14.8, 18.37, 'ये कोई फिल्म का सेट नहीं है।'),
    (18.37, 20.9, 'बीप! टाइम मशीन सिग्नल डैमेज्ड है!'),
    (20.9, 24.10, 'हम फँस गए हैं… एक हज़ार साल पीछे!'),
    (24.10, 27.47, 'कौन हो तुम? इस समय यहाँ क्या कर रहे हो?'),
    (27.47, 31.2, 'ये है दक्षिण भारत का चोल साम्राज्य।'),
    (31.2, 35.0, 'तंजावुर का बृहदीश्वर मंदिर तब भी खड़ा था।'),
    (35.0, 38.27, 'लेकिन टाइम मशीन और ये सफ़र हमारी कल्पना हैं।'),
    (38.27, 44.47, 'अनाया… ये मंदिर तो मैंने सिर्फ़ किताबों में\nदेखा था। अब ये हमारे सामने है!'),
    (44.47, 49.23, 'क्या आरव इस नए ज़माने में ज़िंदा रह पाएगा?\nअगला एपिसोड देखिए!'),
]


def stamp(s):
    ms = round(s * 1000)
    return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    subtitle_path = ROOT / 'playlist/timetravel/ep01/short/subtitles-hi.srt'
    subtitle_path.parent.mkdir(parents=True, exist_ok=True)
    subtitle_path.write_text('\n\n'.join(f'{i}\n{stamp(a)} --> {stamp(b)}\n{text}' for i, (a, b, text) in enumerate(CUES, 1)) + '\n', encoding='utf-8')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    sr = 44100
    t = np.arange(int(49.4 * sr), dtype=np.float32) / sr
    # Quiet original synth bed: slowly changing drone and a sparse pentatonic melody.
    fade = np.minimum(1, np.minimum(t / 2, np.maximum(0, (49.25 - t) / 2)))
    music = (0.013 * np.sin(2 * np.pi * 110 * t) + 0.009 * np.sin(2 * np.pi * 164.81 * t)) * fade
    for i, freq in enumerate([220, 261.63, 293.66, 329.63, 293.66, 261.63, 196, 220] * 4):
        start = i * 1.6
        x = t - start
        env = np.where((x >= 0) & (x < 1.5), np.exp(-np.maximum(x, 0) * 2.4), 0)
        music += 0.012 * np.sin(2 * np.pi * freq * x) * env * fade
    # Soft synthetic transition chimes, distinct from recorded ambience.
    for start in (3.87, 18.37, 27.47, 38.27, 44.47):
        x = t - start
        env = np.where((x >= 0) & (x < 1.4), np.exp(-np.maximum(x, 0) * 3), 0)
        music += 0.012 * (np.sin(2 * np.pi * 660 * x) + 0.5 * np.sin(2 * np.pi * 990 * x)) * env
    with tempfile.TemporaryDirectory(prefix='tt-finish-') as td:
        wav = Path(td) / 'score.wav'
        sf.write(wav, music, sr)
        # Cover the old scene-summary text while preserving the image above it.
        # libass renders Hindi with the bundled font via fontsdir.
        subs = str(subtitle_path).replace('\\', '\\\\').replace(':', '\\:').replace("'", "\\'")
        fonts = str(ROOT / 'tools/fonts').replace(':', '\\:')
        vf = ("drawbox=x=0:y=ih-270:w=iw:h=270:color=0x110e1c@1:t=fill,"
              f"subtitles=filename='{subs}':fontsdir='{fonts}':"
              "force_style='FontName=Noto Sans Devanagari,FontSize=13,PrimaryColour=&H00FFFFFF,"
              "OutlineColour=&H00110E1C,Outline=1,Shadow=0,Alignment=2,MarginV=12'")
        cmd = [imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-i', str(args.input), '-i', str(wav),
               '-filter_complex', f'[0:v]{vf}[v];[0:a][1:a]amix=inputs=2:duration=first:normalize=0[a]',
               '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'fast', '-crf', '20',
               '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', str(args.output)]
        subprocess.run(cmd, check=True)
    print(f'Wrote {args.output} and {subtitle_path}')


if __name__ == '__main__':
    main()
