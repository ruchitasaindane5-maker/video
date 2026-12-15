#!/usr/bin/env python3
"""Rebuild the audio track of a rendered video: narration + band-limited music bed.

Fixes the harsh "kirrrr" bed (the old music synth produced a click storm above
8 kHz) without re-rendering a single frame — the video stream is copied.

Usage:
    python tools/fix_video_audio.py video/out.mp4 audio/master.wav audio/music/bed.wav --music 0.12
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()


def duration(path):
    s = subprocess.run([FF, "-i", str(path)], capture_output=True, text=True).stderr
    m = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", s)
    if not m:
        sys.exit(f"cannot read duration of {path}")
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


def rebuild(video, voice, bed, music_gain, loudness):
    dur = duration(video)
    tmp = video.with_suffix(".audiofix.mp4")
    # narration: gentle presence lift only (no compressor — it clicks on sibilants)
    # music: band-limited and low so it sits under the voice, never on top
    fc = (
        "[1:a]aresample=48000,highpass=f=75,"
        "equalizer=f=2800:width_type=o:width=1.4:g=1.5,"
        f"alimiter=limit=0.95,apad=whole_dur={dur:.3f}[voice];"
        f"[2:a]aresample=48000,volume={music_gain},lowpass=f=1700,"
        f"afade=t=in:st=0:d=2.0,afade=t=out:st={max(0.0, dur-2.0):.3f}:d=2.0[mus];"
        "[voice][mus]amix=inputs=2:duration=first:normalize=0,"
        f"loudnorm=I={loudness}:TP=-1.5:LRA=11[a]"
    )
    cmd = [FF, "-y", "-i", str(video), "-i", str(voice), "-stream_loop", "-1", "-i", str(bed),
           "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy",
           "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "1",
           "-t", f"{dur:.3f}", "-movflags", "+faststart", str(tmp)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(r.stderr[-2000:])
    tmp.replace(video)
    return dur


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video", type=Path)
    ap.add_argument("voice", type=Path)
    ap.add_argument("bed", type=Path)
    ap.add_argument("--music", type=float, default=0.12)
    ap.add_argument("--loudness", default="-15.5")
    a = ap.parse_args()
    d = rebuild(a.video, a.voice, a.bed, a.music, a.loudness)
    print(f"rebuilt audio: {a.video} ({d:.2f}s, music {a.music}, {a.loudness} LUFS)")


if __name__ == "__main__":
    main()
