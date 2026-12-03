#!/usr/bin/env python3
"""
Procedural 2D animation renderer for the Facts series — a Blender/GPU-free
fallback for anim-studio stories. Draws every frame with PIL+numpy
(gradient skies, parallax terrain, particle systems, glow), encodes with
ffmpeg, burns Devanagari captions via ffmpeg drawtext (HarfBuzz), muxes
voice wavs, concatenates — same output contract as tools/make_video.py.

Usage:
    python tools/make_anim.py --scenes playlist/facts-002/anim/scenes.json \
        --out video/facts/002-panipat-animated.mp4
"""

import argparse
import json
import math
import random
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from make_video import (FFMPEG, FONT_CANDIDATES, get_font, load_scene_audio,
                        make_caption_overlay, run)

W, H = 1080, 1920

# ---------- helpers ----------

def _h(i: int, salt: float = 0.0) -> float:
    """Deterministic pseudo-random in [0,1)."""
    x = math.sin(i * 12.9898 + salt * 78.233) * 43758.5453
    return x - math.floor(x)


def vgrad(arr: np.ndarray, y0: int, y1: int, top: tuple, bottom: tuple):
    t = np.linspace(0, 1, y1 - y0, dtype=np.float32)[:, None, None]
    top = np.array(top, dtype=np.float32)[None, None, :]
    bot = np.array(bottom, dtype=np.float32)[None, None, :]
    arr[y0:y1] = (top * (1 - t) + bot * t)


def base_frame() -> Image.Image:
    return Image.new("RGB", (W, H), (12, 10, 26))


def glow_disc(img: Image.Image, cx: int, cy: int, r: int, color: tuple, peak_alpha: int = 170):
    """Radial glow via numpy falloff, alpha-composited over a cropped patch."""
    r = max(2, int(r))
    x0, y0 = max(0, cx - r), max(0, cy - r)
    x1, y1 = min(img.width, cx + r + 1), min(img.height, cy + r + 1)
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
    fall = np.clip(1.0 - dist, 0.0, 1.0) ** 2.2
    alpha = (fall * peak_alpha).astype(np.uint8)
    patch = np.zeros((y1 - y0, x1 - x0, 4), dtype=np.uint8)
    patch[..., 0], patch[..., 1], patch[..., 2] = color
    patch[..., 3] = alpha
    g = Image.fromarray(patch, "RGBA")
    img.paste(g, (x0, y0), g)


def stars(d: ImageDraw.Draw, p: float, y_max: int, n: int = 90, salt: float = 1.0):
    for i in range(n):
        x = _h(i, salt) * W
        y = _h(i, salt + 1) * y_max * 0.55
        tw = 0.55 + 0.45 * math.sin(p * 6.283 + i * 2.39)
        r = max(1, int((_h(i, salt + 2) * 2.2 + 0.8) * tw))
        a = int(120 + 135 * tw)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 235, a))


def poly(d, pts, fill):
    d.polygon([(int(x), int(y)) for x, y in pts], fill=fill)


def embers(d: ImageDraw.Draw, p: float, n: int, x0: int, x1: int, y_top: int, y_bot: int, salt: float):
    for i in range(n):
        cyc = (p * 1.6 + _h(i, salt)) % 1.0
        x = x0 + _h(i, salt + 1) * (x1 - x0) + math.sin(cyc * 9 + i) * 14
        y = y_bot - cyc * (y_bot - y_top)
        s = 1 + _h(i, salt + 2) * 2.4
        a = int(200 * (1 - cyc))
        d.ellipse([x - s, y - s, x + s, y + s], fill=(255, 190, 80, a))


def hill_layer(d, p: float, speed: float, base_y: int, amp: int, color, salt: float, parallax: float = 1.0):
    pts = [(-40, H)]
    step = 26
    off = p * 240 * speed * parallax
    for x in range(-40, W + 41, step):
        y = base_y - (math.sin((x + off) * 0.012 + salt) * amp +
                      math.sin((x + off) * 0.033 + salt * 2) * amp * 0.45)
        pts.append((x, y))
    pts.append((W + 40, H))
    poly(d, pts, color)


def birds(d, p: float, y: float, n: int = 4, salt: float = 3.0):
    for i in range(n):
        bx = (_h(i, salt) * W + p * 260 * (1 + 0.4 * _h(i, salt + 1))) % (W + 240) - 120
        by = y + math.sin(p * 12 + i * 1.7) * 16 + _h(i, salt + 2) * 60
        s = 10 + _h(i, salt + 3) * 7
        d.line([(bx - s, by), (bx, by - s * 0.6), (bx + s, by)], fill=(40, 34, 30), width=3)


# ---------- scenes ----------

def scene_hook(img: Image.Image, d: ImageDraw.Draw, p: float):
    arr = np.asarray(img).astype(np.float32)
    vgrad(arr, 0, int(H * 0.80), (13, 16, 48), (84, 26, 46))
    vgrad(arr, int(H * 0.80), H, (60, 20, 32), (22, 10, 18))
    img.paste(Image.fromarray(arr.astype(np.uint8)), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    stars(d, p, int(H * 0.62), n=110, salt=5)
    # moon
    glow_disc(img, int(W * 0.82), int(H * 0.14), 90, (230, 225, 205), 110)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([W * 0.82 - 46, H * 0.14 - 46, W * 0.82 + 46, H * 0.14 + 46], fill=(240, 238, 224, 255))
    # rising pillars with years
    years = ["1526", "1556", "1761"]
    font = get_font(150)
    for i, yr in enumerate(years):
        t0 = 0.15 + i * 0.24
        local = min(1.0, max(0.0, (p - t0) / 0.16))
        ease = 1 - (1 - local) ** 3
        cx = int(W * (0.22 + i * 0.28))
        top_y = int(H * 0.78 - ease * H * 0.34)
        w_pil = int(W * 0.155)
        if local > 0:
            glow_disc(img, cx, top_y + 130, 150, (255, 190, 70), int(60 + 90 * ease))
            d = ImageDraw.Draw(img, "RGBA")
            d.rounded_rectangle([cx - w_pil // 2, top_y, cx + w_pil // 2, int(H * 0.86)],
                                radius=18, fill=(46, 34, 60, 255), outline=(214, 178, 80, 220), width=4)
            tw = d.textlength(yr, font=font)
            d.text((cx - tw / 2, top_y + 46), yr, font=font, fill=(244, 208, 106, int(255 * ease)))
    # ground glow line
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, int(H * 0.865), W, int(H * 0.872)], fill=(214, 168, 80, 210))
    embers(d, p, 46, 0, W, int(H * 0.45), int(H * 0.9), salt=9)


def scene_1526(img: Image.Image, d: ImageDraw.Draw, p: float):
    arr = np.asarray(img).astype(np.float32)
    vgrad(arr, 0, int(H * 0.62), (64, 30, 38), (168, 82, 44))
    vgrad(arr, int(H * 0.62), H, (122, 58, 38), (38, 20, 20))
    img.paste(Image.fromarray(arr.astype(np.uint8)), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    hill_layer(d, p, 0.10, int(H * 0.60), 60, (66, 32, 40), salt=11)
    glow_disc(img, int(W * 0.5), int(H * 0.60), 260, (255, 150, 60), 90)
    d = ImageDraw.Draw(img, "RGBA")
    # armies: rows of dots with perspective
    for side, xbase in [(0, int(W * 0.06)), (1, int(W * 0.66))]:
        color = (72, 108, 78) if side == 0 else (146, 58, 58)
        for row in range(6):
            ry = int(H * 0.70 + row * H * 0.038)
            scale = 0.55 + row * 0.16
            for k in range(6):
                x = xbase + k * int(W * 0.048 * scale) + (row * 13)
                s = int(7 * scale) + 2
                d.ellipse([x - s, ry - s * 2, x + s, ry + s], fill=color + (255,))
                d.ellipse([x - s * 0.6, ry - s * 2.9, x + s * 0.6, ry - s * 1.8], fill=color + (255,))
    # cannon cores at bottom corners
    d.ellipse([W * 0.30, H * 0.945, W * 0.42, H * 1.02], fill=(20, 14, 12, 255))
    d.ellipse([W * 0.60, H * 0.945, W * 0.72, H * 1.02], fill=(20, 14, 12, 255))
    # muzzle flashes + smoke beats
    beats = [0.22, 0.36, 0.52, 0.68, 0.85]
    for bi, b in enumerate(beats):
        x = W * (0.33 if bi % 2 == 0 else 0.64)
        age = (p - b) / 0.14
        if 0 <= age <= 1:
            r = int(60 + 120 * (1 - age))
            glow_disc(img, int(x), int(H * 0.94), r, (255, 210, 120), int(200 * (1 - age)))
            d = ImageDraw.Draw(img, "RGBA")
        smoke_age = (p - b - 0.05) / 0.5
        if 0 <= smoke_age <= 1:
            d = ImageDraw.Draw(img, "RGBA")
            for s in range(4):
                sx = x + (_h(bi * 10 + s, 21) - 0.5) * 140
                sy = H * 0.92 - smoke_age * H * 0.26 - s * 18
                sr = int(16 + smoke_age * 46 + s * 6)
                a = int(150 * (1 - smoke_age))
                d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(120, 110, 108, a))


def scene_1556(img: Image.Image, d: ImageDraw.Draw, p: float):
    arr = np.asarray(img).astype(np.float32)
    vgrad(arr, 0, int(H * 0.58), (52, 66, 92), (128, 146, 168))
    vgrad(arr, int(H * 0.58), H, (112, 128, 146), (34, 38, 50))
    img.paste(Image.fromarray(arr.astype(np.uint8)), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    hill_layer(d, p, 0.15, int(H * 0.60), 80, (58, 70, 88), salt=17)
    hill_layer(d, p, 0.30, int(H * 0.70), 50, (44, 52, 68), salt=19)
    # mist band
    d.rectangle([0, int(H * 0.585), W, int(H * 0.625)], fill=(210, 218, 228, 70))
    # arrow arc L->R
    ax = -150 + p * (W + 300)
    ay = H * 0.40 - math.sin(p * math.pi) * H * 0.13
    ang = math.atan2(-(math.cos(p * math.pi)) * H * 0.13 * math.pi, W + 300)
    size = 52
    tip = (ax + math.cos(ang) * size, ay + math.sin(ang) * size)
    tail = (ax - math.cos(ang) * size, ay - math.sin(ang) * size)
    perp = ang + math.pi / 2
    w1 = 11
    d.polygon([tip,
               (tail[0] + math.cos(perp) * w1, tail[1] + math.sin(perp) * w1),
               (tail[0] - math.cos(perp) * w1, tail[1] - math.sin(perp) * w1)],
              fill=(232, 196, 92, 255))
    # trail
    for k in range(8):
        back = p - k * 0.012
        if back < 0:
            break
        tx = -150 + back * (W + 300)
        ty = H * 0.40 - math.sin(back * math.pi) * H * 0.13
        a = int(170 * (1 - k / 8))
        d.ellipse([tx - 6, ty - 6, tx + 6, ty + 6], fill=(255, 220, 120, a))
    # falcon above
    fx = (0.15 + p * 0.75) * W
    fy = H * 0.22 + math.sin(p * 10) * 10
    d.line([(fx - 22, fy), (fx, fy - 12), (fx + 22, fy)], fill=(24, 24, 30, 255), width=4)
    birds(d, p, H * 0.30, n=3, salt=23)


def scene_1761(img: Image.Image, d: ImageDraw.Draw, p: float):
    arr = np.asarray(img).astype(np.float32)
    vgrad(arr, 0, int(H * 0.56), (26, 28, 36), (64, 66, 76))
    vgrad(arr, int(H * 0.56), H, (54, 54, 62), (16, 15, 20))
    img.paste(Image.fromarray(arr.astype(np.uint8)), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    hill_layer(d, p, 0.05, int(H * 0.60), 55, (38, 38, 46), salt=29)
    # battlefield silhouettes (falling ranks suggestion)
    for i in range(26):
        x = _h(i, 31) * W
        y = int(H * 0.72 + _h(i, 32) * H * 0.22)
        s = int(6 + _h(i, 33) * 8)
        tilt = (_h(i, 34) - 0.5) * 0.9
        d.polygon([(x - s, y), (x + s, y), (x + math.sin(tilt) * 4, y - s * 3.2)],
                  fill=(18, 17, 22, 255))
    # lightning flashes
    for (f0, f1) in [(0.30, 0.325), (0.62, 0.65), (0.88, 0.895)]:
        if f0 <= p <= f1:
            d.rectangle([0, 0, W, int(H * 0.55)], fill=(226, 230, 245, 150))
            lx, ly = int(W * (0.3 + _h(int(f0 * 100), 41) * 0.4)), 0
            pts = [(lx, ly)]
            for s in range(7):
                lx += int((_h(s, 43 + int(f0 * 100)) - 0.5) * 150)
                ly += int(H * 0.55 / 7)
                pts.append((lx, ly))
            d.line(pts, fill=(255, 255, 255, 235), width=6)
    # rain
    for i in range(130):
        x = _h(i, 47) * W
        vy = 0.55 + _h(i, 48) * 0.45
        y = ((p * H * 1.7 * vy + _h(i, 49) * (H + 300)) % (H + 240)) - 120
        ln = 26 + _h(i, 50) * 30
        d.line([(x, y), (x - 4, y + ln)], fill=(170, 180, 200, 120), width=2)
    embers(d, p, 24, 0, W, int(H * 0.35), int(H * 0.75), salt=51)


def scene_s_map(img: Image.Image, d: ImageDraw.Draw, p: float):
    arr = np.asarray(img).astype(np.float32)
    vgrad(arr, 0, int(H * 0.55), (88, 54, 38), (212, 150, 74))
    vgrad(arr, int(H * 0.55), H, (196, 138, 78), (94, 62, 40))
    img.paste(Image.fromarray(arr.astype(np.uint8)), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    hill_layer(d, p, 0.20, int(H * 0.55), 90, (104, 66, 52), salt=57)
    # river/route: sine path across the plain
    pts = []
    for x in range(0, W + 1, 14):
        y = H * 0.66 + math.sin(x * 0.010 + 0.6) * 34 + math.sin(x * 0.026) * 12
        pts.append((x, y))
    d.line(pts, fill=(228, 205, 160, 220), width=26, joint="curve")
    d.line(pts, fill=(120, 84, 58, 120), width=4, joint="curve")
    # walled destination (Delhi gate silhouette) on the right
    gx, gy = int(W * 0.80), int(H * 0.615)
    glow_disc(img, gx, gy - 60, 130, (255, 205, 120), 70)
    d = ImageDraw.Draw(img, "RGBA")
    poly(d, [(gx - 120, H * 0.70), (gx - 120, gy), (gx + 120, gy), (gx + 120, H * 0.70)], (52, 36, 32))
    d.arc([gx - 46, gy - 4, gx + 46, gy + 74], start=180, end=360, fill=(12, 9, 9), width=26)
    d.rectangle([gx - 150, gy - 26, gx - 120, gy + 8], fill=(52, 36, 32))
    d.rectangle([gx + 120, gy - 26, gx + 150, gy + 8], fill=(52, 36, 32))
    birds(d, p, H * 0.28, n=5, salt=59)
    # drifting clouds
    for i in range(3):
        cx = ((_h(i, 61) * W + p * 150) % (W + 420)) - 210
        cy = H * (0.13 + _h(i, 62) * 0.16)
        for k in range(4):
            d.ellipse([cx + k * 46 - 60, cy + (_h(i + k, 63) * 14) - 22, cx + k * 46 + 40, cy + 20],
                      fill=(238, 220, 200, 150))


def scene_outro(img: Image.Image, d: ImageDraw.Draw, p: float):
    arr = np.asarray(img).astype(np.float32)
    rise = max(0.0, min(1.0, p / 0.7))
    ease = rise * rise * (3 - 2 * rise)
    top = (30, 18, 40)
    mid = (150 + int(70 * ease), 62 + int(58 * ease), 52 + int(30 * ease))
    vgrad(arr, 0, int(H * 0.62), top, mid)
    vgrad(arr, int(H * 0.62), H, (88, 52, 44), (18, 13, 16))
    img.paste(Image.fromarray(arr.astype(np.uint8)), (0, 0))
    sun_y = H * 0.66 - ease * H * 0.24
    glow_disc(img, W // 2, int(sun_y), 340, (255, 196, 90), 160)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([W // 2 - 88, sun_y - 88, W // 2 + 88, sun_y + 88], fill=(255, 214, 120, 255))
    # expanding pulse rings from the gate
    for k in range(3):
        frac = (p * 1.35 + k * 0.36) % 1.0
        r = frac * W * 0.46
        a = int(150 * (1 - frac))
        if r > 4:
            d.ellipse([W // 2 - r, H * 0.665 - r * 0.42, W // 2 + r, H * 0.665 + r * 0.42],
                      outline=(255, 205, 110, a), width=5)
    # Delhi-gate silhouette
    gy = int(H * 0.735)
    poly(d, [(W * 0.28, H), (W * 0.28, gy), (W * 0.72, gy), (W * 0.72, H)], (14, 10, 14))
    d.arc([W * 0.28 + 60, gy - 2, W * 0.72 - 60, gy + 150], start=180, end=360,
          fill=(4, 3, 4), width=34)
    d.rectangle([W * 0.225, gy - 44, W * 0.315, gy + 20], fill=(14, 10, 14))
    d.rectangle([W * 0.685, gy - 44, W * 0.775, gy + 20], fill=(14, 10, 14))
    d.polygon([(W * 0.225, gy - 44), (W * 0.27, gy - 88), (W * 0.315, gy - 44)], fill=(14, 10, 14))
    d.polygon([(W * 0.685, gy - 44), (W * 0.73, gy - 88), (W * 0.775, gy - 44)], fill=(14, 10, 14))
    birds(d, p, H * 0.34, n=6, salt=67)


SCENE_FNS = {
    "hook": scene_hook,
    "s1526": scene_1526,
    "s1556": scene_1556,
    "s1761": scene_1761,
    "s_map": scene_s_map,
    "outro": scene_outro,
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenes", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    cfg = json.loads(args.scenes.read_text())
    fps = int(cfg.get("fps", 30))
    width, height = cfg.get("resolution", [W, H])
    args.out.parent.mkdir(parents=True, exist_ok=True)

    noto_bold = Path(__file__).parent / "fonts" / "NotoSansDevanagari-Bold.ttf"
    total = 0.0
    with tempfile.TemporaryDirectory(prefix="facts-anim-") as tmp:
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

            # frames
            frame_dir = workdir / f"frames-{i:02d}"
            frame_dir.mkdir()
            for f_idx in range(frames):
                t = f_idx / fps
                p = min(1.0, t / dur) if dur > 0 else 1.0
                img = base_frame()
                d = ImageDraw.Draw(img, "RGBA")
                fn(img, d, p)
                img.save(frame_dir / f"f-{f_idx:05d}.png")
            silent = workdir / f"silent-{i:02d}.mp4"
            run([FFMPEG, "-y", "-framerate", str(fps), "-i", str(frame_dir / "f-%05d.png"),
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
            has_deva = any("\u0900" <= ch <= "\u097f" for ch in scene.get("text", ""))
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
            # free frame dir early
            for fpng in frame_dir.glob("*.png"):
                fpng.unlink()
            frame_dir.rmdir()
        concat = workdir / "concat.txt"
        concat.write_text("".join(f"file '{p}'\n" for p in scene_files))
        run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
             "-c", "copy", str(args.out)])
    print(f"\nWrote {args.out}  ({total:.1f}s, {width}x{height}@{fps})")


if __name__ == "__main__":
    main()
