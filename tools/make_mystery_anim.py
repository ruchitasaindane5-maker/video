#!/usr/bin/env python3
"""
Procedural 2D animation for "Unsolved Mysteries of India" (Episode 1: Saraswati).

Draws every frame with PIL+numpy — flowing river of light, twinkling stars,
water shimmer, drying riverbed with spreading cracks, satellite scan over a
paleo-channel map, Harappan city at dusk, and a diya-lit confluence outro.
Encodes with ffmpeg, burns Devanagari captions via drawtext (HarfBuzz), and
muxes the multi-voice WAVs. Same output contract as tools/make_video.py.

Usage:
    python tools/make_mystery_anim.py --scenes playlist/unsolved-ep1/anim/scenes.json \
        --out video/unsolved-ep1/saraswati-short-animated.mp4
    python tools/make_mystery_anim.py --still river_of_light --out assets/unsolved-ep1-full/05-satellite-paleo.jpg
"""

import argparse
import json
import math
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from make_video import FFMPEG, FONT_CANDIDATES, get_font, load_scene_audio, make_caption_overlay, run  # noqa
from make_anim import base_frame, birds, embers, glow_disc, hill_layer, poly, stars, vgrad  # noqa

W, H = 1080, 1920
GOLD = (214, 178, 80)


def _h(i: int, salt: float = 0.0) -> float:
    x = math.sin(i * 12.9898 + salt * 78.233) * 43758.5453
    return x - math.floor(x)


def base_frame() -> Image.Image:
    """Local base frame honoring this module's W,H (make_anim's is fixed)."""
    return Image.new("RGB", (W, H), (12, 10, 26))


def river_path(x, t, base=0.66, amp=1.0):
    return H * base + (math.sin(x * 0.009 + 0.6 + t * 0.25) * 44 +
                       math.sin(x * 0.023 - t * 0.18) * 16) * amp


def draw_river(img, d, p, width=90, color=(120, 190, 220), glow=(90, 170, 220), flow=True):
    """Flowing river as layered sine ribbons with moving glints."""
    pts = [(x, river_path(x, p * 6.283)) for x in range(0, W + 1, 12)]
    glow_disc(img, W // 2, int(H * 0.66), int(W * 0.62), glow, 55)
    d = ImageDraw.Draw(img, "RGBA")
    d.line(pts, fill=color + (215,), width=width, joint="curve")
    d.line(pts, fill=(210, 235, 245, 120), width=max(4, width // 8), joint="curve")
    if flow:
        for i in range(26):
            cyc = (p * 1.7 + _h(i, 3)) % 1.0
            x = cyc * (W + 80) - 40
            y = river_path(x, p * 6.283) + (_h(i, 4) - 0.5) * width * 0.55
            s = 2 + _h(i, 5) * 4
            a = int(190 * math.sin(cyc * math.pi))
            d.ellipse([x - s * 2.4, y - s, x + s * 2.4, y + s], fill=(255, 240, 200, a))


def scene_river_of_light(img, d, p):
    """Sage by a vast river at dawn — the hook."""
    arr = np.asarray(img).astype(np.float32)
    vgrad(arr, 0, int(H * 0.60), (10, 14, 40), (46, 62, 104))
    vgrad(arr, int(H * 0.60), H, (38, 46, 80), (10, 10, 20))
    img.paste(Image.fromarray(arr.astype(np.uint8)), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    stars(d, p, int(H * 0.42), n=100, salt=2)
    glow_disc(img, int(W * 0.78), int(H * 0.16), 110, (255, 220, 160), 120)
    d = ImageDraw.Draw(img, "RGBA")
    hill_layer(d, p, 0.06, int(H * 0.58), 70, (26, 32, 58), salt=7)
    hill_layer(d, p, 0.12, int(H * 0.62), 44, (20, 26, 46), salt=9)
    draw_river(img, d, p, width=96, color=(96, 168, 208), glow=(80, 150, 210))
    d = ImageDraw.Draw(img, "RGBA")
    # sage silhouette on the bank
    sx, sy = int(W * 0.20), int(H * 0.63)
    d.ellipse([sx - 20, sy - 118, sx + 20, sy - 78], fill=(16, 12, 16, 255))
    poly(d, [(sx - 44, sy + 4), (sx - 30, sy - 78), (sx + 30, sy - 78), (sx + 44, sy + 4)], (16, 12, 16))
    d.line([(sx + 30, sy - 66), (sx + 74, sy - 20)], fill=(16, 12, 16), width=10)
    # palm-leaf manuscript glow
    glow_disc(img, sx + 76, sy - 16, 42, (255, 200, 110), 120)
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([sx + 56, sy - 24, sx + 98, sy - 8], fill=(214, 178, 96, 230))
    birds(d, p, H * 0.26, n=4, salt=13)


def scene_rigveda(img, d, p):
    """Mountains-to-sea river with three golden rings (nadi-sukta triad)."""
    arr = np.asarray(img).astype(np.float32)
    vgrad(arr, 0, int(H * 0.52), (18, 26, 66), (116, 84, 132))
    vgrad(arr, int(H * 0.52), H, (168, 120, 92), (30, 22, 30))
    img.paste(Image.fromarray(arr.astype(np.uint8)), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    stars(d, p, int(H * 0.30), n=55, salt=17)
    # snow peaks
    peak = int(H * 0.40)
    poly(d, [(0, peak + 90), (W * 0.16, peak - 90), (W * 0.30, peak + 60),
             (W * 0.46, peak - 150), (W * 0.64, peak + 70),
             (W * 0.80, peak - 100), (W, peak + 40), (W, H * 0.62), (0, H * 0.62)], (44, 38, 66))
    poly(d, [(W * 0.10, peak - 44), (W * 0.16, peak - 90), (W * 0.22, peak - 42)], (230, 228, 232))
    poly(d, [(W * 0.40, peak - 96), (W * 0.46, peak - 150), (W * 0.53, peak - 86)], (230, 228, 232))
    poly(d, [(W * 0.75, peak - 56), (W * 0.80, peak - 100), (W * 0.86, peak - 48)], (230, 228, 232))
    glow_disc(img, int(W * 0.5), int(H * 0.34), 240, (255, 196, 120), 90)
    d = ImageDraw.Draw(img, "RGBA")
    draw_river(img, d, p, width=78, color=(140, 196, 226), glow=(255, 190, 120))
    d = ImageDraw.Draw(img, "RGBA")
    # three golden rings rising from the river
    for i in range(3):
        t0 = 0.12 + i * 0.20
        local = min(1.0, max(0.0, (p - t0) / 0.20))
        ease = 1 - (1 - local) ** 3
        cy = int(H * 0.70 - ease * H * 0.16)
        r = int(36 + 26 * i)
        if local > 0:
            a = int(230 * ease)
            d.ellipse([W // 2 - r, cy - r // 2, W // 2 + r, cy + r // 2],
                      outline=(244, 208, 120, a), width=7)
    birds(d, p, H * 0.20, n=5, salt=19)


def scene_drying(img, d, p):
    """River shrinks, cracks spread, birds leave — the disappearance."""
    arr = np.asarray(img).astype(np.float32)
    dry = min(1.0, p * 1.15)
    vgrad(arr, 0, int(H * 0.55), (70, 44, 48), (176, 112, 66))
    vgrad(arr, int(H * 0.55), H, (128, 84, 54), (40, 24, 20))
    img.paste(Image.fromarray(arr.astype(np.uint8)), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    hill_layer(d, p, 0.08, int(H * 0.58), 60, (86, 54, 44), salt=23)
    glow_disc(img, int(W * 0.5), int(H * 0.60), 220, (255, 150, 70), 70)
    d = ImageDraw.Draw(img, "RGBA")
    # shrinking ribbon of water
    w = int(96 * (1 - dry) + 5)
    draw_river(img, d, p, width=w, color=(104, 156, 186), glow=(200, 130, 80), flow=(dry < 0.85))
    d = ImageDraw.Draw(img, "RGBA")
    # cracks spreading from the banks
    for i in range(22):
        x = _h(i, 29) * W
        y0 = H * (0.60 + _h(i, 30) * 0.34)
        spread = min(1.0, max(0.0, (p - _h(i, 31) * 0.45) / 0.5))
        if spread > 0:
            ln = 30 + _h(i, 32) * 90
            d.line([(x, y0), (x + (_h(i, 33) - 0.5) * ln * 2 * spread,
                    y0 + ln * spread)], fill=(46, 28, 22, int(200 * spread)), width=3)
    # retreating birds
    if p < 0.9:
        birds(d, p, H * (0.24 - p * 0.10), n=5, salt=37)


def scene_satellite(img, d, p):
    """Dark scientific map: scan line reveals a glowing paleo-channel + sites."""
    arr = np.asarray(img).astype(np.float32)
    vgrad(arr, 0, H, (8, 16, 34), (14, 30, 48))
    img.paste(Image.fromarray(arr.astype(np.uint8)), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    # graticule
    for gx in range(0, W + 1, 90):
        d.line([(gx, 0), (gx, H)], fill=(70, 110, 140, 46), width=1)
    for gy in range(0, H + 1, 90):
        d.line([(0, gy), (W, gy)], fill=(70, 110, 140, 46), width=1)
    # desert patch
    poly(d, [(W * 0.06, H * 0.30), (W * 0.94, H * 0.22), (W * 0.90, H * 0.86),
             (W * 0.10, H * 0.92)], (38, 42, 44, 255))
    # paleo-channel revealed by scan
    scan = min(1.0, p * 1.3)
    n_pts = int(120 * scan)
    pts = []
    for k in range(max(2, n_pts)):
        x = W * 0.10 + (W * 0.80) * (k / 120)
        y = H * 0.55 + math.sin(k * 0.16) * H * 0.08 + math.sin(k * 0.045) * H * 0.05
        pts.append((x, y))
    if len(pts) > 1:
        glow_disc(img, int(pts[-1][0]), int(pts[-1][1]), 90, (90, 200, 230), 120)
        d = ImageDraw.Draw(img, "RGBA")
        d.line(pts, fill=(110, 210, 236, 220), width=14, joint="curve")
        d.line(pts, fill=(190, 240, 250, 160), width=3, joint="curve")
    # settlement dots appear after the scan passes
    for i, (fx, fy) in enumerate([(0.22, 0.46), (0.40, 0.62), (0.62, 0.42), (0.74, 0.66)]):
        if scan > fx:
            x, y = W * fx, H * fy
            s = 7 + 3 * math.sin(p * 10 + i)
            d.ellipse([x - s, y - s, x + s, y + s], fill=(244, 200, 100, 240))
            d.ellipse([x - s * 2.2, y - s * 2.2, x + s * 2.2, y + s * 2.2],
                      outline=(244, 200, 100, 120), width=2)
    # moving scan line
    sy = int((p * 1.4 % 1.0) * H)
    d.rectangle([0, sy, W, sy + 5], fill=(120, 220, 240, 120))
    for k in range(6):
        yy = sy - k * 14
        if yy >= 0:
            d.rectangle([0, yy, W, yy + 2], fill=(120, 220, 240, max(0, 60 - k * 10)))


def scene_harappan(img, d, p):
    """Harappan city reconstruction: brick platforms, ploughed field, life."""
    arr = np.asarray(img).astype(np.float32)
    vgrad(arr, 0, int(H * 0.50), (44, 40, 74), (168, 116, 74))
    vgrad(arr, int(H * 0.50), H, (112, 74, 50), (30, 20, 20))
    img.paste(Image.fromarray(arr.astype(np.uint8)), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    glow_disc(img, int(W * 0.76), int(H * 0.20), 100, (255, 205, 140), 100)
    hill_layer(d, p, 0.08, int(H * 0.52), 46, (70, 46, 40), salt=41)
    # distant river
    draw_river(img, d, p, width=42, color=(120, 170, 196), glow=(255, 180, 110))
    d = ImageDraw.Draw(img, "RGBA")
    # city platform + walls
    base = int(H * 0.66)
    d.rectangle([W * 0.10, base - 120, W * 0.90, base], fill=(98, 62, 44, 255))
    for bx in range(int(W * 0.10), int(W * 0.90), 46):
        d.line([(bx, base - 120), (bx, base)], fill=(70, 44, 32, 255), width=3)
    for by in range(base - 120, base, 30):
        d.line([(W * 0.10, by), (W * 0.90, by)], fill=(70, 44, 32, 255), width=3)
    # houses
    for i in range(7):
        hx = int(W * (0.16 + i * 0.105))
        hh = int(70 + _h(i, 43) * 70)
        d.rectangle([hx - 42, base - 120 - hh, hx + 42, base - 120], fill=(122, 80, 54, 255))
        poly(d, [(hx - 52, base - 120 - hh), (hx, base - 120 - hh - 46), (hx + 52, base - 120 - hh)],
             (74, 44, 34))
    # ploughed field furrows
    for k in range(8):
        y = base + 30 + k * 30
        d.line([(W * 0.06, y), (W * 0.94, y + 14)], fill=(54, 36, 26, 220), width=6)
    # people + bullock cart
    for i in range(9):
        x = int(W * (0.14 + _h(i, 47) * 0.72))
        y = base - 12
        s = 5
        d.ellipse([x - s, y - 22, x + s, y - 10], fill=(28, 20, 18, 255))
        d.line([(x, y - 10), (x, y + 8)], fill=(28, 20, 18, 255), width=5)
    cx = int((p * 0.35 % 1.0) * W)
    d.ellipse([cx - 26, base - 10, cx + 26, base + 42], outline=(30, 20, 16, 255), width=7)
    d.ellipse([cx + 60, base - 10, cx + 112, base + 42], outline=(30, 20, 16, 255), width=7)
    birds(d, p, H * 0.18, n=4, salt=53)


def scene_outro_confluence(img, d, p):
    """Visible river meets an invisible river of light; lamps; expanding rings."""
    arr = np.asarray(img).astype(np.float32)
    vgrad(arr, 0, int(H * 0.62), (10, 12, 34), (44, 30, 70))
    vgrad(arr, int(H * 0.62), H, (30, 22, 44), (8, 6, 14))
    img.paste(Image.fromarray(arr.astype(np.uint8)), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    stars(d, p, int(H * 0.55), n=120, salt=59)
    glow_disc(img, W // 2, int(H * 0.56), 260, (255, 196, 100), 110)
    d = ImageDraw.Draw(img, "RGBA")
    # visible river from the left
    pts = [(x, H * 0.70 + math.sin(x * 0.012 + p * 2) * 22) for x in range(0, int(W * 0.55), 12)]
    d.line(pts, fill=(110, 170, 210, 220), width=64, joint="curve")
    # invisible river of light from the right
    for i in range(34):
        cyc = (p * 1.4 + _h(i, 61)) % 1.0
        x = W - cyc * W * 0.62
        y = H * 0.70 + math.sin(x * 0.012 + p * 2) * 22 + (_h(i, 62) - 0.5) * 30
        s = 2 + _h(i, 63) * 4
        a = int(220 * math.sin(cyc * math.pi))
        d.ellipse([x - s, y - s, x + s, y + s], fill=(255, 224, 150, a))
    # expanding rings at confluence
    for k in range(3):
        frac = (p * 1.1 + k * 0.33) % 1.0
        r = frac * W * 0.40
        a = int(150 * (1 - frac))
        if r > 4:
            d.ellipse([W // 2 - r, H * 0.68 - r * 0.35, W // 2 + r, H * 0.68 + r * 0.35],
                      outline=(255, 210, 120, a), width=5)
    # floating diyas
    for i in range(9):
        x = W * (0.12 + _h(i, 67) * 0.76)
        y = H * 0.70 + math.sin(x * 0.012 + p * 2) * 22 + 20 + _h(i, 68) * 30
        flick = 1 + 0.25 * math.sin(p * 30 + i)
        glow_disc(img, int(x), int(y), int(26 * flick), (255, 170, 70), 130)
        d = ImageDraw.Draw(img, "RGBA")
        d.ellipse([x - 10, y - 6, x + 10, y + 6], fill=(210, 120, 50, 255))
    # temple silhouette
    gy = int(H * 0.78)
    poly(d, [(W * 0.34, H), (W * 0.34, gy), (W * 0.66, gy), (W * 0.66, H)], (6, 5, 10))
    d.polygon([(W * 0.34, gy), (W * 0.50, gy - 120), (W * 0.66, gy)], fill=(6, 5, 10))


SCENE_FNS = {
    "river_of_light": scene_river_of_light,
    "rigveda": scene_rigveda,
    "drying": scene_drying,
    "satellite": scene_satellite,
    "harappan": scene_harappan,
    "outro_confluence": scene_outro_confluence,
}


def render_still(name, out, p=0.55, width=1920, height=1080):
    """Render a single high-quality frame as a JPG still (for scene images)."""
    global W, H
    W, H = width, height
    img = base_frame()
    d = ImageDraw.Draw(img, "RGBA")
    SCENE_FNS[name](img, d, p)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out, quality=92)
    print(f"still {name} -> {out} ({width}x{height})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenes", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--still", choices=sorted(SCENE_FNS))
    ap.add_argument("--still-out", type=Path)
    ap.add_argument("--p", type=float, default=0.55)
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    args = ap.parse_args()

    global W, H

    if args.still:
        render_still(args.still, args.still_out, args.p, args.width, args.height)
        return
    if not args.scenes or not args.out:
        sys.exit("Need --scenes and --out (or --still)")

    cfg = json.loads(args.scenes.read_text())
    fps = int(cfg.get("fps", 30))
    width, height = cfg.get("resolution", [1080, 1920])
    scale = float(cfg.get("render_scale", 1.0))
    W, H = int(width * scale), int(height * scale)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    noto_bold = Path(__file__).parent / "fonts" / "NotoSansDevanagari-Bold.ttf"

    total = 0.0
    with tempfile.TemporaryDirectory(prefix="mystery-anim-") as tmp:
        workdir = Path(tmp)
        scene_files = []
        for i, scene in enumerate(cfg["scenes"], 1):
            fn = SCENE_FNS.get(scene.get("anim", ""))
            if fn is None:
                sys.exit(f"Unknown anim scene: {scene.get('anim')}")
            audio, sr = load_scene_audio([str(Path(f)) for f in scene["audio"]])
            hold = float(scene.get("hold", 0.5))
            audio = np.concatenate([audio, np.zeros(int(hold * sr), dtype=np.float32)])
            scene_wav = workdir / f"scene-{i:02d}.wav"
            sf.write(str(scene_wav), audio, sr)
            dur = len(audio) / sr
            frames = max(1, int(round(dur * fps)))

            frame_dir = workdir / f"frames-{i:02d}"
            frame_dir.mkdir()
            for f_idx in range(frames):
                t = f_idx / fps
                p = min(1.0, t / dur) if dur > 0 else 1.0
                img = base_frame()
                d = ImageDraw.Draw(img, "RGBA")
                fn(img, d, p)
                img.convert("RGB").save(frame_dir / f"f-{f_idx:05d}.jpg", quality=90)
            silent = workdir / f"silent-{i:02d}.mp4"
            run([FFMPEG, "-y", "-framerate", str(fps), "-i", str(frame_dir / "f-%05d.jpg"),
                 "-vf", f"scale={width}:{height}:flags=lanczos",
                 "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                 str(silent)])

            overlay_path = workdir / f"overlay-{i:02d}.png"
            make_caption_overlay(width, height).save(overlay_path)
            caption_path = workdir / f"caption-{i:02d}.txt"
            caption_text = scene.get("text", "").replace("·", "—")
            caption_path.write_text(caption_text, encoding="utf-8")
            vertical = height > width
            bar_h = int(height * (0.14 if vertical else 0.17))
            bar_top = height - bar_h
            fontsize = int(height * (0.036 if vertical else 0.046))
            _est = max(1, len(caption_text))
            _max_fs = int((width * 0.88) / (_est * 0.60))
            fontsize = min(fontsize, max(28, _max_fs))
            cap_y = bar_top + (bar_h - fontsize) // 2
            has_deva = any("\u0900" <= ch <= "\u097f" for ch in caption_text)
            font_arg = str(noto_bold) if (has_deva and noto_bold.exists()) else FONT_CANDIDATES[0]
            fade_out_start = max(0.0, dur - 0.45)
            out = workdir / f"scene-{i:02d}.mp4"
            run([FFMPEG, "-y", "-i", str(silent), "-i", str(scene_wav),
                 "-loop", "1", "-framerate", str(fps), "-i", str(overlay_path),
                 "-filter_complex",
                 f"[0:v]fade=t=in:st=0:d=0.3,fade=t=out:st={fade_out_start:.3f}:d=0.45,format=yuv420p[bg];"
                 f"[bg][2:v]overlay=0:0[ov];"
                 f"[ov]drawtext=fontfile={font_arg}:textfile={caption_path}:"
                 f"fontcolor=0xF5E29E:fontsize={fontsize}:x=(w-text_w)/2:y={cap_y}[v];"
                 f"[1:a]afade=t=in:st=0:d=0.1,afade=t=out:st={max(0.0, dur - 0.4):.3f}:d=0.4[a]",
                 "-map", "[v]", "-map", "[a]",
                 "-c:v", "libx264", "-crf", "19", "-preset", "fast",
                 "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
                 "-shortest", str(out)])
            scene_files.append(out)
            total += dur
            print(f"scene {i:02d}: {dur:.1f}s -> {out.name}")
            for fpng in frame_dir.glob("*.jpg"):
                fpng.unlink()
            frame_dir.rmdir()
        concat = workdir / "concat.txt"
        concat.write_text("".join(f"file '{p}'\n" for p in scene_files))
        run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
             "-c", "copy", str(args.out)])
    music = cfg.get("music")
    if music:
        from make_video import mix_music_bed
        mix_music_bed(args.out, Path(music), float(cfg.get("music_volume", 0.16)))
    print(f"\nWrote {args.out}  ({total:.1f}s, {width}x{height}@{fps})")


if __name__ == "__main__":
    main()
