#!/usr/bin/env python3
"""
Time Travel Adventures — episode renderer (puppet animation, no GPU).
Reads a scenes.json (playlist/timetravel/ep01/short/scenes.json), renders each
scene as moving puppet animation with lip-sync from the scene audio envelope,
burns Hindi captions, and concatenates to MP4.

Usage:
    python3 tools/make_timetravel_ep.py --scenes playlist/timetravel/ep01/short/scenes.json \
        --out video/timetravel/ep01-short.mp4
"""
import argparse
import json
import math
import os
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from make_video import FFMPEG, make_caption_overlay, run
from make_timetravel_preview import (
    W, H, FPS, vgrad, audio_envelope, draw_gopuram, draw_palm,
    draw_cart, draw_person, draw_tiko,
)

SKIN_A = (190, 140, 100, 255)
SKIN_N = (195, 145, 105, 255)


def bg_village(img, p, tilt=0.0):
    arr = np.asarray(img).astype(np.float32)
    vgrad(arr, 0, int(H * 0.62), (255, 150, 70), (255, 205, 130))
    vgrad(arr, int(H * 0.62), H, (150, 95, 55), (90, 55, 35))
    img.paste(Image.fromarray(arr.astype(np.uint8)), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    sx, sy = int(W * 0.78), int(H * (0.30 - tilt * 0.12))
    for r, a in ((150, 60), (110, 90), (70, 130)):
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 230, 160, a))
    d.ellipse([sx - 48, sy - 48, sx + 48, sy + 48], fill=(255, 244, 200, 255))
    draw_gopuram(d, int(W * 0.20), int(H * 0.62), 300, int(520 + tilt * 220), (120, 70, 50, 235))
    draw_palm(d, int(W * 0.88), int(H * 0.62), 1.1, (90, 60, 40, 255))
    draw_palm(d, int(W * 0.55), int(H * 0.62), 0.8, (100, 66, 44, 255))
    d.rectangle([0, int(H * 0.62), W, H], fill=(170, 120, 70, 255))
    d.rectangle([0, int(H * 0.62), W, int(H * 0.635)], fill=(200, 150, 95, 255))
    return d


def villagers(d, p, lanes=(0.70, 0.74, 0.68)):
    for i, (lane, speed, phase, tint) in enumerate([
            (lanes[0], 0.35, 0.0, (235, 225, 200, 255)),
            (lanes[1], 0.30, 0.4, (200, 170, 140, 255)),
            (lanes[2], 0.40, 0.7, (220, 190, 160, 255))]):
        vx = int(((phase + p * speed) % 1.0) * (W + 200) - 100)
        draw_person(d, vx, int(H * lane), 0.055 * H, tint, (120, 90, 60, 255),
                    (170, 120, 85, 255), p * speed * 3 + phase, walk=True, face=1)


def frame_hook(img, p, t, mouth, blink):
    d = bg_village(img, p)
    # close-up: Aarav head big center
    draw_person(d, int(W * 0.5), int(H * 0.72), 0.52 * H, (40, 90, 180, 255),
                (30, 30, 35, 255), SKIN_A, t * 0.5, walk=False, mouth=mouth,
                gesture=0.0, blink=blink, face=1, head_turn=0.0)
    for i in range(30):
        dx = ((i * 137 + int(t * 30) * 3) % W)
        dy = int(H * 0.3 + ((i * 89 + int(t * 30) * 2) % int(H * 0.4)))
        d.ellipse([dx - 3, dy - 3, dx + 3, dy + 3], fill=(255, 240, 200, 120))


def frame_road(img, p, t, mouth, blink):
    d = bg_village(img, p)
    cart_x = int(W * 1.15 - ((p * 1.35) % 1.35) * W)
    draw_cart(d, cart_x, int(H * 0.66), 0.9, p * 2)
    villagers(d, p)
    ax = int(W * (0.10 + 0.80 * p))
    draw_person(d, ax, int(H * 0.84), 0.30 * H, (40, 90, 180, 255),
                (30, 30, 35, 255), SKIN_A, t * 1.6, walk=True, mouth=mouth,
                gesture=0.0, blink=blink, face=1)


def frame_anaya(img, p, t, mouth, blink):
    d = bg_village(img, p)
    villagers(d, p)
    draw_person(d, int(W * 0.34), int(H * 0.84), 0.30 * H, (40, 90, 180, 255),
                (30, 30, 35, 255), SKIN_A, t * 0.4, walk=False, mouth=0.0,
                gesture=0.0, blink=blink, face=1, head_turn=0.4)
    draw_person(d, int(W * 0.66), int(H * 0.84), 0.30 * H, (200, 60, 60, 255),
                (50, 50, 90, 255), SKIN_N, t * 0.5, walk=False, mouth=mouth,
                gesture=0.5 + 0.5 * math.sin(t * 2.4), blink=blink, face=-1)


def frame_tiko(img, p, t, mouth, blink):
    d = bg_village(img, p)
    villagers(d, p)
    draw_person(d, int(W * 0.5), int(H * 0.84), 0.28 * H, (40, 90, 180, 255),
                (30, 30, 35, 255), SKIN_A, t * 0.4, walk=False, mouth=0.0,
                gesture=0.0, blink=blink, face=1, head_turn=0.2)
    draw_tiko(d, int(W * 0.5), int(H * 0.42), 1.6, t * 0.9)
    # sparks
    for i in range(10):
        ang = t * 4 + i * 0.63
        r = 60 + 30 * math.sin(t * 3 + i)
        sx = int(W * 0.5 + math.cos(ang) * r)
        sy = int(H * 0.42 + math.sin(ang) * r * 0.6)
        d.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=(150, 230, 255, 200))


def frame_villager(img, p, t, mouth, blink):
    d = bg_village(img, p)
    villagers(d, p)
    draw_person(d, int(W * 0.30), int(H * 0.84), 0.30 * H, (40, 90, 180, 255),
                (30, 30, 35, 255), SKIN_A, t * 0.4, walk=False, mouth=0.0,
                gesture=0.0, blink=blink, face=1, head_turn=0.3)
    draw_person(d, int(W * 0.68), int(H * 0.84), 0.30 * H, (235, 225, 200, 255),
                (120, 90, 60, 255), (170, 120, 85, 255), t * 0.5, walk=False,
                mouth=mouth, gesture=0.4 + 0.4 * math.sin(t * 2.0), blink=blink, face=-1)


def frame_temple(img, p, t, mouth, blink):
    d = bg_village(img, p, tilt=p)
    villagers(d, p)
    draw_person(d, int(W * 0.5), int(H * 0.84), 0.30 * H, (40, 90, 180, 255),
                (30, 30, 35, 255), SKIN_A, t * 0.4, walk=False, mouth=mouth,
                gesture=0.0, blink=blink, face=1, head_turn=0.0)
    draw_tiko(d, int(W * 0.68), int(H * 0.55), 0.9, t * 0.8)


def frame_narration(img, p, t, mouth, blink):
    frame_temple(img, p, t, 0.0, blink)


SCENE_FN = {
    "hook": frame_hook, "road": frame_road, "anaya": frame_anaya,
    "tiko": frame_tiko, "villager": frame_villager, "temple": frame_temple,
    "fact": frame_narration, "outro": frame_narration,
}


def render_scene(idx, scene, workdir):
    fn = SCENE_FN.get(scene["id"], frame_road)
    audio_files = scene["audio"]
    nframes = 0
    env = None
    # duration from first audio file (approx via envelope render)
    import subprocess
    tmp_wav = workdir / f"scene-{idx:02d}.wav"
    # concat audio with 0.4s gaps using ffmpeg
    inputs = []
    for f in audio_files:
        inputs += ["-i", str(f)]
    fc = "".join(f"[{i}:a]" for i in range(len(audio_files)))
    # simple concat filter
    fc += f"concat=n={len(audio_files)}:v=0:a=1[a]"
    run([FFMPEG, "-y", "-v", "error"] + inputs + ["-filter_complex", fc,
         "-map", "[a]", "-ar", "44100", str(tmp_wav)])
    import soundfile as sf
    data, sr = sf.read(str(tmp_wav), dtype="float32", always_2d=True)
    dur = len(data) / sr
    nframes = max(1, int(round(dur * FPS)))
    env = audio_envelope(str(tmp_wav), nframes)
    print(f"scene {scene['id']}: {dur:.1f}s, {nframes} frames")
    for i in range(nframes):
        p = i / max(1, nframes - 1)
        t = i / FPS
        img = Image.new("RGB", (W, H), (20, 14, 30))
        blink = 1.0 if (i % 97) < 4 else 0.0
        fn(img, p, t, float(env[i]), blink)
        img.save(workdir / f"s{idx:02d}-f{i:04d}.png")
    overlay_path = workdir / f"overlay-{idx:02d}.png"
    make_caption_overlay(W, H).save(overlay_path)
    caption_path = workdir / f"caption-{idx:02d}.txt"
    caption_path.write_text(scene.get("text", ""), encoding="utf-8")
    noto = Path(__file__).parent / "fonts" / "NotoSansDevanagari-Bold.ttf"
    font_arg = str(noto) if noto.exists() else "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    bar_h = int(H * 0.14)
    cap_y = H - bar_h + (bar_h - 60) // 2
    out = workdir / f"scene-{idx:02d}.mp4"
    run([FFMPEG, "-y", "-framerate", str(FPS), "-i", str(workdir / f"s{idx:02d}-f%04d.png"),
         "-i", str(tmp_wav), "-loop", "1", "-framerate", str(FPS), "-i", str(overlay_path),
         "-filter_complex",
         f"[0:v]format=yuv420p[v];[v][2:v]overlay=0:0[ov];"
         f"[ov]drawtext=fontfile={font_arg}:textfile={caption_path}:"
         f"fontcolor=0xF5E29E:fontsize=64:x=(w-text_w)/2:y={cap_y}[vv];"
         f"[1:a]afade=t=in:st=0:d=0.1,afade=t=out:st={max(0.0, dur - 0.4):.3f}:d=0.4[a]",
         "-map", "[vv]", "-map", "[a]",
         "-c:v", "libx264", "-crf", "20", "-preset", "fast",
         "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
         "-shortest", str(out)])
    return out, dur


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenes", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    os.environ.setdefault("FACTS_BRAND", "TIME TRAVEL ADVENTURES")
    cfg = json.loads(args.scenes.read_text())
    args.out.parent.mkdir(parents=True, exist_ok=True)
    total = 0.0
    with tempfile.TemporaryDirectory(prefix="tt-ep-") as td:
        workdir = Path(td)
        scene_files = []
        for i, scene in enumerate(cfg["scenes"], 1):
            path, dur = render_scene(i, scene, workdir)
            scene_files.append(path)
            total += dur
        concat = workdir / "concat.txt"
        concat.write_text("".join(f"file '{p}'\n" for p in scene_files))
        run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
             "-c", "copy", str(args.out)])
    print(f"\nWrote {args.out}  ({total:.1f}s, {W}x{H}@{FPS})")


if __name__ == "__main__":
    main()
