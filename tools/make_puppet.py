#!/usr/bin/env python3
"""
Animated-character Facts Shorts renderer — silhouette 'shadow puppet' cast.
Every character is drawn from a tiny joint-based rig (head/torso/limbs/horse)
and animated per-scene (walk cycles, gestures, arrow hits, retreating armies).
No Blender / no GPU / no external rigs required. Same spec format as make_anim.py
(same output contract) — this is the rebuilt Facts #002 pipeline.

Usage:
    python tools/make_puppet.py --scenes playlist/facts-002/anim/scenes.json \
        --out video/facts/002-panipat-animated.mp4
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
from make_anim import (vgrad, glow_disc, stars, hill_layer, birds, embers,
                       _h, base_frame, scene_outro, poly)
from make_video import (FFMPEG, FONT_CANDIDATES, get_font, load_scene_audio,
                        make_caption_overlay, run)

W, H = 1080, 1920

# ---------- character rig ----------

def limb(d, pts, w, color, alpha=255):
    d.line(pts, fill=color + (alpha,), width=w, joint="curve")


def draw_figure(d, x, ground_y, s, color, leg_phase, arm_front, arm_back,
                lean=0.0, alpha=255, raise_sword=0.0, spear=False, fallen=0.0):
    """Tiny two-segment limbed silhouette. fallen in [0,1] (sink+fade)."""
    if alpha <= 0:
        return
    sink = fallen * 0.34 * s
    alpha = int(alpha * (1 - fallen))
    hip_y = ground_y - 0.50 * s + sink
    hip = (x, hip_y)
    sh_x = x + lean * 0.10 * s
    shoulder = (sh_x, hip_y - 0.335 * s)
    # torso
    limb(d, [hip, shoulder], int(0.105 * s), color, alpha)
    # head
    hx, hy = sh_x + lean * 0.05 * s, shoulder[1] - 0.085 * s
    hr = 0.082 * s
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=color + (alpha,))
    # legs (two-segment, flat ground)
    for side in (0, 1):
        ph = leg_phase + side * math.pi
        swing = math.sin(ph) * 0.34 * s
        foot = (x + swing, ground_y + sink * 0.35)
        knee = ((hip[0] + foot[0]) / 2 + 0.045 * s, (hip[1] + foot[1]) / 2 - 0.075 * s)
        limb(d, [hip, knee, foot], int(0.058 * s), color, alpha)
    # sword arm (front) — from side to overhead by raise_sword
    elbow = (shoulder[0] + 0.16 * s, shoulder[1] + 0.14 * s)
    hand_def = (shoulder[0] + 0.20 * s + arm_front * 0.10 * s, shoulder[1] + 0.30 * s - arm_front * 0.06 * s)
    hand_up = (shoulder[0] + 0.05 * s, shoulder[1] - 0.30 * s)
    t = max(0.0, min(1.0, raise_sword))
    hand = (hand_def[0] * (1 - t) + hand_up[0] * t, hand_def[1] * (1 - t) + hand_up[1] * t)
    limb(d, [shoulder, elbow, hand], int(0.048 * s), color, alpha)
    if t > 0.15:  # sword blade
        dx, dy = hand[0] - elbow[0], hand[1] - elbow[1]
        n = math.hypot(dx, dy) or 1
        tx, ty = hand[0] + dx / n * 0.34 * s, hand[1] + dy / n * 0.34 * s
        limb(d, [hand, (tx, ty)], int(0.022 * s), (216, 214, 224), alpha)
    # off arm (back) — swings opposite
    elbow2 = (shoulder[0] - 0.15 * s, shoulder[1] + 0.15 * s)
    hand2 = (shoulder[0] - 0.22 * s - arm_back * 0.08 * s, shoulder[1] + 0.28 * s + arm_back * 0.05 * s)
    limb(d, [shoulder, elbow2, hand2], int(0.048 * s), color, alpha)
    if spear:
        sx = hand2[0] + 0.42 * s
        d.line([(hand2[0] - 0.15 * s, hand2[1] - 0.28 * s), (sx, hand2[1] + 0.36 * s)],
               fill=(150, 118, 78, alpha), width=int(0.026 * s))


def draw_horse(d, x, ground_y, s, color, gallop, rider_slump=0.0, alpha=255):
    """Horse + rider silhouette; gallop cycle in [0,2π)."""
    if alpha <= 0:
        return
    body_cy = ground_y - 0.46 * s
    d.ellipse([x - 0.30 * s, body_cy - 0.115 * s, x + 0.30 * s, body_cy + 0.115 * s],
              fill=color + (alpha,))
    # neck + head (front to the right)
    neck_top = (x + 0.40 * s, body_cy - 0.34 * s)
    limb(d, [(x + 0.22 * s, body_cy - 0.06 * s), neck_top], int(0.09 * s), color, alpha)
    d.ellipse([neck_top[0] - 0.02 * s, neck_top[1] - 0.09 * s,
               neck_top[0] + 0.17 * s, neck_top[1] + 0.045 * s], fill=color + (alpha,))
    # legs — two-phase gallop
    for side in (0, 1):
        ph = gallop + side * math.pi
        fx = x + (0.16 if side == 0 else -0.16) * s + math.sin(ph) * 0.13 * s
        limb(d, [(x + (0.16 if side == 0 else -0.16) * s, body_cy + 0.07 * s), (fx, ground_y)],
             int(0.045 * s), color, alpha)
    # tail
    d.arc([x - 0.42 * s, body_cy - 0.02 * s, x - 0.10 * s, body_cy + 0.22 * s],
          start=100, end=290, fill=color + (alpha,), width=int(0.035 * s))
    # rider (small figure, arms vary with slump)
    draw_figure(d, x + 0.02 * s, body_cy - 0.10 * s, 0.62 * s, color,
                leg_phase=0.4, arm_front=0.8, arm_back=0.5,
                lean=1.2 + rider_slump * 2.4, alpha=alpha,
                raise_sword=0.55 + rider_slump * 0.2)


def army(d, x0, x1, rows, y0, y1, color, p, leg_freq, advance_px, scatter=0.0,
         face=1, fall_after=None, seed=7):
    """Ranked silhouettes advancing; optional scatter outward with p."""
    n_rows = rows
    for r in range(n_rows):
        row_p = r / max(1, n_rows - 1)
        gy = y0 + row_p * (y1 - y0)
        s = 0.052 * H * (0.72 + 0.55 * row_p)
        cols = max(3, int((x1 - x0) / (s * 1.05)))
        for c in range(cols):
            i = r * 13 + c + seed
            frac = c / max(1, cols - 1)
            base_x = x0 + frac * (x1 - x0) + face * p * advance_px + math.sin(i * 3.1) * 8
            if scatter > 0:
                sgn = 1 if frac >= 0.5 else -1
                base_x += sgn * scatter * (140 + _h(i, 5) * 220)
            alpha = 255
            fallen = 0.0
            if fall_after is not None and p > fall_after:
                fk = (p - fall_after) / (1 - fall_after)
                if _h(i, 9) < fk * 0.9:
                    fk2 = min(1.0, (fk - _h(i, 9)) * 2.2)
                    fallen = fk2
                    alpha = int(255 * (1 - fk2))
            if alpha <= 8:
                continue
            ph = p * leg_freq + _h(i, 3) * 6.28
            draw_figure(d, base_x, gy, s, color, leg_phase=ph,
                        arm_front=math.sin(ph) * 0.5 + 0.5,
                        arm_back=math.cos(ph) * 0.5 + 0.5,
                        lean=0.4 * face, alpha=alpha, fallen=fallen,
                        spear=_h(i, 4) > 0.62)


# ---------- scenes ----------

def scene_hook(img, d, p):
    arr = np.asarray(img).astype(np.float32)
    vgrad(arr, 0, int(H * 0.80), (13, 16, 48), (84, 26, 46))
    vgrad(arr, int(H * 0.80), H, (60, 20, 32), (22, 10, 18))
    img.paste(Image.fromarray(arr.astype(np.uint8)), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    stars(d, p, int(H * 0.60), n=100, salt=5)
    # torch posts
    for tx in (int(W * 0.16), int(W * 0.84)):
        d.rectangle([tx - 7, H * 0.52, tx + 7, H * 0.80], fill=(56, 34, 22, 255))
        fl = 1 + 0.18 * math.sin(p * 22 + tx)
        glow_disc(img, tx, int(H * 0.505), int(60 * fl), (255, 176, 70), 150)
        d = ImageDraw.Draw(img, "RGBA")
        d.polygon([(tx, H * 0.46), (tx - 12 * fl, H * 0.515), (tx + 12 * fl, H * 0.515)],
                  fill=(255, 205, 96, 255))
    # spotlight cone on narrator
    d.polygon([(W * 0.34, 0), (W * 0.66, 0), (W * 0.76, H * 0.78), (W * 0.24, H * 0.78)],
              fill=(255, 236, 180, 26))
    # years rising (small, above narrator)
    font = get_font(96)
    years = ["1526", "1556", "1761"]
    for i, yr in enumerate(years):
        t0 = 0.14 + i * 0.18
        local = min(1.0, max(0.0, (p - t0) / 0.14))
        ease = 1 - (1 - local) ** 3
        ty = int(H * (0.115 + i * 0.085))
        tw = d.textlength(yr, font=font)
        d.text((W * 0.5 - tw / 2, ty), yr, font=font, fill=(244, 208, 106, int(255 * ease)))
    # narrator on dais, gesturing
    dais_y = int(H * 0.80)
    d.rectangle([W * 0.30, dais_y, W * 0.70, H], fill=(36, 24, 30, 255))
    d.rectangle([W * 0.28, dais_y - 8, W * 0.72, dais_y + 6], fill=(214, 168, 80, 255))
    g = math.sin(p * 3.1) * 0.5 + 0.5
    draw_figure(d, W * 0.5, dais_y, 0.30 * H, (26, 20, 34),
                leg_phase=0.0, arm_front=g, arm_back=1 - g,
                lean=0.5, raise_sword=0.0)
    embers(d, p, 40, int(W * 0.2), int(W * 0.8), int(H * 0.30), int(H * 0.78), salt=9)


def scene_1526(img, d, p):
    arr = np.asarray(img).astype(np.float32)
    vgrad(arr, 0, int(H * 0.62), (64, 30, 38), (168, 82, 44))
    vgrad(arr, int(H * 0.62), H, (122, 58, 38), (38, 20, 20))
    img.paste(Image.fromarray(arr.astype(np.uint8)), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    hill_layer(d, p, 0.08, int(H * 0.60), 60, (66, 32, 40), salt=11)
    glow_disc(img, int(W * 0.5), int(H * 0.60), 240, (255, 150, 60), 70)
    d = ImageDraw.Draw(img, "RGBA")
    loodhi_dead = max(0.0, min(1.0, (p - 0.74) / 0.22))
    army(d, int(W * 0.05), int(W * 0.34), 4, int(H * 0.70), int(H * 0.845),
         (74, 106, 80), p, leg_freq=5.5, advance_px=int(W * 0.13), face=1, seed=11)
    army(d, int(W * 0.70), int(W * 0.97), 4, int(H * 0.70), int(H * 0.845),
         (148, 60, 60), p, leg_freq=5.5, advance_px=int(W * 0.10), face=-1,
         fall_after=0.74 if p > 0.74 else None, seed=23)
    # banner poles
    for bx, vs in ((W * 0.16, 1), (W * 0.86, -1)):
        d.line([(bx, H * 0.60), (bx, H * 0.74)], fill=(40, 28, 22, 255), width=5)
        d.polygon([(bx, H * 0.60), (bx + 46 * vs, H * 0.625), (bx, H * 0.65)],
                  fill=(214, 178, 80, 255) if vs == 1 else (190, 70, 60, 255))
    # Ibrahim Lodi general falls with the volley beat
    if loodhi_dead > 0:
        draw_figure(d, W * 0.83, H * 0.88, 0.115 * H, (150, 54, 54),
                    leg_phase=0.4, arm_front=0.9, arm_back=0.3,
                    lean=-0.6, raise_sword=0.3, fallen=loodhi_dead)
    # cannon flashes
    beats = [0.18, 0.34, 0.50, 0.66, 0.82]
    for bi, b in enumerate(beats):
        x = W * (0.33 if bi % 2 == 0 else 0.67)
        age = (p - b) / 0.13
        if 0 <= age <= 1:
            r = int(50 + 110 * (1 - age))
            glow_disc(img, int(x), int(H * 0.90), r, (255, 210, 120), int(190 * (1 - age)))
            d = ImageDraw.Draw(img, "RGBA")


def scene_1556(img, d, p):
    arr = np.asarray(img).astype(np.float32)
    vgrad(arr, 0, int(H * 0.58), (52, 66, 92), (128, 146, 168))
    vgrad(arr, int(H * 0.58), H, (112, 128, 146), (34, 38, 50))
    img.paste(Image.fromarray(arr.astype(np.uint8)), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    hill_layer(d, p, 0.15, int(H * 0.60), 80, (58, 70, 88), salt=17)
    hill_layer(d, p, 0.30, int(H * 0.70), 50, (44, 52, 68), salt=19)
    d.rectangle([0, int(H * 0.585), W, int(H * 0.625)], fill=(210, 218, 228, 70))
    # advancing line: Hemu's army breaking after the arrow (p>0.55)
    scatter = max(0.0, (p - 0.55) / 0.45)
    scatter = 1 - (1 - scatter) ** 2
    army(d, int(W * 0.08), int(W * 0.40), 4, int(H * 0.72), int(H * 0.845),
         (84, 96, 128), p, leg_freq=6.0, advance_px=int(W * 0.05), face=-1,
         scatter=scatter, seed=31)
    army(d, int(W * 0.72), int(W * 0.95), 4, int(H * 0.72), int(H * 0.845),
         (110, 84, 60), p, leg_freq=6.0, advance_px=int(W * 0.05), face=1, seed=41)
    # Hemu on horseback
    slump = max(0.0, (p - 0.60) / 0.35)
    hx = W * (0.52 + 0.06 * math.sin(p * 1.4))
    draw_horse(d, hx, int(H * 0.78), 0.135 * H, (30, 26, 36),
               gallop=p * 7.0, rider_slump=min(1.0, slump))
    # the fatal arrow
    if p < 0.66:
        ax = W * 0.96 - p / 0.62 * (W * 0.44)
        ay = H * (0.30 + 0.10 * math.sin(p * 3))
        ang = math.pi * 1.02 + 0.12 * math.sin(p * 5)
        size = 46
        tip = (ax + math.cos(ang) * size, ay + math.sin(ang) * size)
        tail = (ax - math.cos(ang) * size, ay - math.sin(ang) * size)
        limb(d, [tip, tail], 8, (232, 196, 92), 255)
        for k in range(6):
            back = p - k * 0.015
            if back < 0:
                break
            tx = W * 0.96 - back / 0.62 * (W * 0.44)
            a = int(160 * (1 - k / 6))
            d.ellipse([tx - 5, H * (0.30 + 0.10 * math.sin(back * 3)) - 5,
                       tx + 5, H * (0.30 + 0.10 * math.sin(back * 3)) + 5],
                      fill=(255, 220, 120, a))


def scene_1761(img, d, p):
    arr = np.asarray(img).astype(np.float32)
    vgrad(arr, 0, int(H * 0.56), (26, 28, 36), (64, 66, 76))
    vgrad(arr, int(H * 0.56), H, (54, 54, 62), (16, 15, 20))
    img.paste(Image.fromarray(arr.astype(np.uint8)), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    hill_layer(d, p, 0.05, int(H * 0.60), 55, (38, 38, 46), salt=29)
    # Maratha ranks draining away (retreat), Abdali advancing
    retreat = max(0.0, (p - 0.18) / 0.8)
    army(d, int(W * 0.05), int(W * 0.40), 4, int(H * 0.73), int(H * 0.85),
         (128, 96, 52), 0.0, leg_freq=3.0, advance_px=-int(W * 0.24 * retreat),
         face=-1, fall_after=0.30, seed=53)
    army(d, int(W * 0.70), int(W * 0.96), 4, int(H * 0.73), int(H * 0.85),
         (70, 74, 96), p, leg_freq=3.4, advance_px=int(W * 0.06), face=-1, seed=61)
    # standard bearer (Maratha saffron cloth) slumping
    d.line([(W * 0.30, H * 0.665), (W * 0.30, H * 0.775)], fill=(40, 30, 26, 255), width=5)
    sag = 0.5 + 0.5 * min(1.0, max(0.0, (p - 0.4) / 0.5))
    d.polygon([(W * 0.30, H * 0.665),
               (W * 0.30 + 52 * (1 - sag * 0.55), H * (0.665 + 0.055 * sag)),
               (W * 0.30, H * 0.70)], fill=(226, 152, 60, 255))
    # lightning
    for (f0, f1) in [(0.28, 0.31), (0.55, 0.585), (0.83, 0.855)]:
        if f0 <= p <= f1:
            d.rectangle([0, 0, W, int(H * 0.55)], fill=(226, 230, 245, 145))
            lx, ly = int(W * (0.28 + _h(int(f0 * 100), 41) * 0.44)), 0
            pts = [(lx, ly)]
            for s in range(7):
                lx += int((_h(s, 43 + int(f0 * 100)) - 0.5) * 150)
                ly += int(H * 0.55 / 7)
                pts.append((lx, ly))
            d.line(pts, fill=(255, 255, 255, 235), width=6)
    # rain
    for i in range(140):
        x = _h(i, 47) * W
        vy = 0.55 + _h(i, 48) * 0.45
        y = ((p * H * 1.7 * vy + _h(i, 49) * (H + 300)) % (H + 240)) - 120
        ln = 26 + _h(i, 50) * 30
        d.line([(x, y), (x - 4, y + ln)], fill=(170, 180, 200, 120), width=2)


def scene_s_map(img, d, p):
    arr = np.asarray(img).astype(np.float32)
    vgrad(arr, 0, int(H * 0.55), (88, 54, 38), (212, 150, 74))
    vgrad(arr, int(H * 0.55), H, (196, 138, 78), (94, 62, 40))
    img.paste(Image.fromarray(arr.astype(np.uint8)), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    hill_layer(d, p, 0.2, int(H * 0.55), 90, (104, 66, 52), salt=57)
    pts = []
    for x in range(0, W + 1, 14):
        y = H * 0.66 + math.sin(x * 0.010 + 0.6) * 34 + math.sin(x * 0.026) * 12
        pts.append((x, y))
    d.line(pts, fill=(228, 205, 160, 220), width=26, joint="curve")
    d.line(pts, fill=(120, 84, 58, 120), width=4, joint="curve")
    # Delhi gate (right) + route star (left)
    gx, gy = int(W * 0.82), int(H * 0.625)
    poly(d, [(gx - 105, H * 0.71), (gx - 105, gy), (gx + 105, gy), (gx + 105, H * 0.71)], (52, 36, 32))
    d.arc([gx - 40, gy - 4, gx + 40, gy + 66], start=180, end=360, fill=(12, 9, 9), width=22)
    # moving supply cart along the route (Delhi -> Panipat)
    cx = (1 - p) * (gx - 40) + 30
    cy = H * 0.66 + math.sin(cx * 0.010 + 0.6) * 34 + math.sin(cx * 0.026) * 12 - 14
    d.ellipse([cx - 20, cy - 12, cx + 22, cy + 6], fill=(84, 60, 38, 255))
    d.ellipse([cx - 12, cy + 4, cx - 4, cy + 12], outline=(30, 22, 16, 255), width=3)
    d.ellipse([cx + 6, cy + 4, cx + 14, cy + 12], outline=(30, 22, 16, 255), width=3)
    # Panipat star at left end
    star_x, star_y = 46, int(H * 0.655)
    for k in range(2):
        a = int(220 * (0.6 + 0.4 * math.sin(p * 9 + k * 1.7)))
        r = 26 + k * 14
        d.polygon([(star_x, star_y - r), (star_x + r * 0.32, star_y - r * 0.32),
                   (star_x + r, star_y), (star_x + r * 0.32, star_y + r * 0.32),
                   (star_x, star_y + r), (star_x - r * 0.32, star_y + r * 0.32),
                   (star_x - r, star_y), (star_x - r * 0.32, star_y - r * 0.32)],
                  outline=(255, 214, 110, a), width=3)
    birds(d, p, H * 0.28, n=5, salt=59)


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
    with tempfile.TemporaryDirectory(prefix="facts-puppet-") as tmp:
        workdir = Path(tmp)
        scene_files = []
        total = 0.0
        for i, scene in enumerate(cfg["scenes"], 1):
            fn = SCENE_FNS.get(scene.get("anim", ""))
            if fn is None:
                sys.exit(f"Unknown puppet scene: {scene.get('anim')}")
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
