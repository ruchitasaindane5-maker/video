#!/usr/bin/env python3
"""
Time Travel Adventures — 10-second animated preview renderer (Episode 1).
Moving-character puppet animation (no GPU/Blender needed):
- Chola village background: sunset sky, gopuram silhouette, dusty road, palms
- Bullock cart crossing, villagers walking (background movement)
- Aarav: walks in (0-3s), then speaks (3-10s) with mouth synced to audio
  amplitude envelope, hand gestures, blinking, head turn
- Tiko floats/bobs beside Aarav
- Hindi caption burned via ffmpeg drawtext (Noto Sans Devanagari)

Usage:
    python3 tools/make_timetravel_preview.py \
        --audio audio/timetravel/preview/aarav.mp3 \
        --out video/timetravel/ep01-preview-10s.mp4
"""
import argparse
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from make_video import FFMPEG, make_caption_overlay, run

W, H = 1080, 1920
FPS = 30
DUR = 10.0
NFRAMES = int(DUR * FPS)


def vgrad(arr, y0, y1, top, bottom):
    t = np.linspace(0, 1, y1 - y0, dtype=np.float32)[:, None, None]
    top = np.array(top, dtype=np.float32)[None, None, :]
    bot = np.array(bottom, dtype=np.float32)[None, None, :]
    arr[y0:y1] = (top * (1 - t) + bot * t)


def audio_envelope(mp3_path, nframes):
    """RMS amplitude per video frame, normalized 0..1 (lip-sync signal)."""
    with tempfile.TemporaryDirectory() as td:
        wav = Path(td) / "a.wav"
        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(mp3_path),
                        "-t", str(DUR), "-ar", "44100", str(wav)], check=True)
        data, sr = sf.read(str(wav), dtype="float32", always_2d=True)
        mono = data.mean(axis=1)
    win = max(1, len(mono) // nframes)
    env = np.zeros(nframes, dtype=np.float32)
    for i in range(nframes):
        seg = mono[i * win:(i + 1) * win]
        env[i] = float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0
    peak = env.max() or 1.0
    env = np.clip(env / peak, 0, 1)
    # smooth
    k = np.ones(5, dtype=np.float32) / 5
    env = np.convolve(env, k, mode="same")
    return env


def draw_gopuram(d, cx, base_y, w, h, color):
    """Tiered temple tower silhouette."""
    tiers = 6
    tw = w
    y = base_y
    for i in range(tiers):
        th = h / tiers
        d.rectangle([cx - tw / 2, y - th, cx + tw / 2, y], fill=color)
        y -= th
        tw *= 0.82
    d.rectangle([cx - tw / 2 - 10, y - 26, cx + tw / 2 + 10, y], fill=color)


def draw_palm(d, x, y, s, color):
    d.line([(x, y), (x + 8 * s, y - 120 * s)], fill=color, width=int(10 * s))
    for a in (-0.9, -0.4, 0.1, 0.6, 1.0):
        ex = x + 8 * s + math.cos(a) * 70 * s
        ey = y - 120 * s + math.sin(a) * 30 * s + 18 * s
        d.line([(x + 8 * s, y - 120 * s), (ex, ey)], fill=color, width=int(7 * s))


def draw_cart(d, x, y, s, p):
    """Bullock cart: wheels rotate, bullock walks."""
    wood = (110, 74, 44, 255)
    # wheels
    for wx in (x - 60 * s, x + 60 * s):
        d.ellipse([wx - 26 * s, y - 52 * s, wx + 26 * s, y], outline=wood, width=int(6 * s))
        ang = p * 6.28
        d.line([(wx, y - 26 * s), (wx + math.cos(ang) * 22 * s, y - 26 * s + math.sin(ang) * 22 * s)],
               fill=wood, width=int(4 * s))
    # bed + load
    d.rectangle([x - 85 * s, y - 95 * s, x + 85 * s, y - 52 * s], fill=wood)
    d.ellipse([x - 70 * s, y - 125 * s, x + 70 * s, y - 85 * s], fill=(150, 110, 60, 255))
    # bullock (front, right)
    bx = x + 130 * s
    d.ellipse([bx - 45 * s, y - 110 * s, bx + 45 * s, y - 60 * s], fill=(90, 70, 55, 255))
    d.ellipse([bx + 35 * s, y - 125 * s, bx + 65 * s, y - 100 * s], fill=(90, 70, 55, 255))
    for lx in (bx - 30 * s, bx + 30 * s):
        ph = p * 6.28 + (0 if lx < bx else math.pi)
        fx = lx + math.sin(ph) * 14 * s
        d.line([(lx, y - 62 * s), (fx, y)], fill=(90, 70, 55, 255), width=int(8 * s))


def draw_person(d, x, ground_y, s, jacket, pants, skin, p, walk=True,
                mouth=0.0, gesture=0.0, blink=0.0, face=1, head_turn=0.0):
    """Colored puppet figure with face, walk cycle, mouth + gesture."""
    hip_y = ground_y - 0.50 * s + (abs(math.sin(p * 6.28)) * 0.006 * s if walk else 0)
    hip = (x, hip_y)
    sh = (x + face * 0.004 * s, hip_y - 0.33 * s)
    # legs
    for side in (0, 1):
        ph = p * 6.28 + side * math.pi
        swing = (math.sin(ph) * 0.30 * s) if walk else 0
        foot = (x + swing, ground_y)
        knee = ((hip[0] + foot[0]) / 2 + 0.004 * s, (hip[1] + foot[1]) / 2 - 0.006 * s)
        d.line([hip, knee, foot], fill=pants, width=int(0.055 * s), joint="curve")
    # torso (jacket)
    d.line([hip, sh], fill=jacket, width=int(0.11 * s), joint="curve")
    # arms: gesture raises front arm
    for side, base in ((1, 0.0), (0, math.pi)):
        ph = p * 6.28 + base
        swing = (math.sin(ph) * 0.22 * s) if walk else 0
        elbow = (sh[0] + face * 0.14 * s, sh[1] + 0.13 * s)
        hand = (sh[0] + face * 0.20 * s + swing, sh[1] + 0.27 * s)
        if side == 1 and gesture > 0:
            hand = (sh[0] + face * (0.20 - 0.16 * gesture) * s,
                    sh[1] + (0.27 - 0.45 * gesture) * s)
        d.line([sh, elbow, hand], fill=jacket, width=int(0.045 * s), joint="curve")
        d.ellipse([hand[0] - 0.01 * s, hand[1] - 0.01 * s, hand[0] + 0.01 * s, hand[1] + 0.01 * s],
                  fill=skin)
    # head
    hx = sh[0] + head_turn * 0.01 * s
    hy = sh[1] - 0.085 * s
    hr = 0.082 * s
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=skin)
    # hair
    d.pieslice([hx - hr, hy - hr * 1.15, hx + hr, hy + hr * 0.35], 180, 360, fill=(30, 24, 20, 255))
    # eyes (blink = closed)
    for ex in (-0.032, 0.032):
        exx = hx + ex * s + head_turn * 0.003 * s
        if blink > 0.5:
            d.line([(exx - 0.008 * s, hy), (exx + 0.008 * s, hy)], fill=(20, 16, 14, 255), width=max(1, int(0.004 * s)))
        else:
            d.ellipse([exx - 0.007 * s, hy - 0.008 * s, exx + 0.007 * s, hy + 0.008 * s], fill=(20, 16, 14, 255))
    # mouth (opens with audio envelope)
    mw = 0.030 * s
    mh = (0.004 + mouth * 0.02) * s
    d.ellipse([hx - mw, hy + 0.035 * s, hx + mw, hy + 0.035 * s + mh], fill=(120, 50, 45, 255))


def draw_tiko(d, x, y, s, p):
    bob = math.sin(p * 6.28) * 10 * s
    cy = y + bob
    d.ellipse([x - 30 * s, cy - 30 * s, x + 30 * s, cy + 30 * s], fill=(240, 244, 248, 255))
    d.ellipse([x - 30 * s, cy - 30 * s, x + 30 * s, cy + 30 * s], outline=(120, 200, 220, 255), width=int(4 * s))
    for ex in (-11, 11):
        d.ellipse([x + ex * s - 6 * s, cy - 6 * s, x + ex * s + 6 * s, cy + 6 * s], fill=(40, 160, 200, 255))
    d.arc([x - 10 * s, cy + 4 * s, x + 10 * s, cy + 16 * s], 10, 170, fill=(40, 160, 200, 255), width=int(3 * s))
    # glow
    for r, a in ((44, 40), (56, 22)):
        d.ellipse([x - r * s, cy - r * s, x + r * s, cy + r * s], outline=(120, 220, 240, a), width=int(3 * s))


def render_frame(idx, env, tmpdir):
    p = idx / max(1, NFRAMES - 1)
    t = idx / FPS
    img = Image.new("RGB", (W, H), (20, 14, 30))
    arr = np.asarray(img).astype(np.float32)
    vgrad(arr, 0, int(H * 0.62), (255, 150, 70), (255, 205, 130))
    vgrad(arr, int(H * 0.62), H, (150, 95, 55), (90, 55, 35))
    img.paste(Image.fromarray(arr.astype(np.uint8)), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    # sun
    sx, sy = int(W * 0.78), int(H * 0.30)
    for r, a in ((150, 60), (110, 90), (70, 130)):
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 230, 160, a))
    d.ellipse([sx - 48, sy - 48, sx + 48, sy + 48], fill=(255, 244, 200, 255))
    # gopuram (left background)
    draw_gopuram(d, int(W * 0.20), int(H * 0.62), 300, 520, (120, 70, 50, 235))
    # palms
    draw_palm(d, int(W * 0.88), int(H * 0.62), 1.1, (90, 60, 40, 255))
    draw_palm(d, int(W * 0.55), int(H * 0.62), 0.8, (100, 66, 44, 255))
    # dusty road
    d.rectangle([0, int(H * 0.62), W, H], fill=(170, 120, 70, 255))
    d.rectangle([0, int(H * 0.62), W, int(H * 0.635)], fill=(200, 150, 95, 255))
    # bullock cart crossing (mid-ground, loops)
    cart_x = int(W * 1.15 - ((p * 1.35) % 1.35) * W)
    draw_cart(d, cart_x, int(H * 0.66), 0.9, p * 2)
    # background villagers walking
    for i, (lane, speed, phase, tint) in enumerate([
            (0.70, 0.35, 0.0, (235, 225, 200, 255)),
            (0.74, 0.30, 0.4, (200, 170, 140, 255)),
            (0.68, 0.40, 0.7, (220, 190, 160, 255))]):
        vx = int(((phase + p * speed) % 1.0) * (W + 200) - 100)
        draw_person(d, vx, int(H * lane), 0.055 * H, tint, (120, 90, 60, 255),
                    (170, 120, 85, 255), p * speed * 3 + phase, walk=True, face=1)
    # Aarav: walks in 0-3s, speaks 3-10s
    if t < 3.0:
        ax = int(W * (0.08 + 0.42 * (t / 3.0)))
        walk = True
        mouth = 0.0
        gesture = 0.0
    else:
        ax = int(W * 0.50)
        walk = False
        mouth = float(env[idx])
        gesture = 0.5 + 0.5 * math.sin(t * 2.2)
    blink = 1.0 if (idx % 97) < 4 else 0.0
    head_turn = 0.4 * math.sin(t * 1.1) if t >= 3.0 else 0.0
    draw_person(d, ax, int(H * 0.84), 0.30 * H, (40, 90, 180, 255), (30, 30, 35, 255),
                (190, 140, 100, 255), t * 1.6, walk=walk, mouth=mouth,
                gesture=gesture, blink=blink, face=1, head_turn=head_turn)
    # Anaya standing beside (listening, slight sway)
    draw_person(d, int(W * 0.72), int(H * 0.84), 0.28 * H, (200, 60, 60, 255),
                (50, 50, 90, 255), (195, 145, 105, 255), t * 0.4, walk=False,
                mouth=0.0, gesture=0.0, blink=blink, face=-1, head_turn=-0.3)
    # Tiko floating
    draw_tiko(d, int(W * 0.63), int(H * 0.52), 1.0, t * 0.8)
    # dust particles
    for i in range(24):
        dx = ((i * 137 + idx * 3) % W)
        dy = int(H * 0.65 + ((i * 89 + idx * 2) % int(H * 0.25)))
        d.ellipse([dx - 3, dy - 3, dx + 3, dy + 3], fill=(230, 200, 150, 90))
    img.save(Path(tmpdir) / f"f{idx:04d}.png")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    env = audio_envelope(args.audio, NFRAMES)
    with tempfile.TemporaryDirectory(prefix="tt-preview-") as td:
        workdir = Path(td)
        print(f"rendering {NFRAMES} frames...")
        for i in range(NFRAMES):
            render_frame(i, env, workdir)
        overlay_path = workdir / "overlay.png"
        make_caption_overlay(W, H).save(overlay_path)
        caption_path = workdir / "caption.txt"
        caption_path.write_text("अरे… ये कहाँ हूँ मैं? ये 1026 है!", encoding="utf-8")
        noto = Path(__file__).parent / "fonts" / "NotoSansDevanagari-Bold.ttf"
        font_arg = str(noto) if noto.exists() else "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        bar_h = int(H * 0.14)
        cap_y = H - bar_h + (bar_h - 60) // 2
        run([FFMPEG, "-y", "-framerate", str(FPS), "-i", str(workdir / "f%04d.png"),
             "-i", str(args.audio), "-loop", "1", "-framerate", str(FPS), "-i", str(overlay_path),
             "-filter_complex",
             f"[0:v]format=yuv420p[v];[v][2:v]overlay=0:0[ov];"
             f"[ov]drawtext=fontfile={font_arg}:textfile={caption_path}:"
             f"fontcolor=0xF5E29E:fontsize=64:x=(w-text_w)/2:y={cap_y}[vv];"
             f"[1:a]atrim=0:{DUR},asetpts=PTS-STARTPTS[a]",
             "-map", "[vv]", "-map", "[a]",
             "-c:v", "libx264", "-crf", "20", "-preset", "fast",
             "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
             "-t", str(DUR), str(args.out)])
    print(f"\nWrote {args.out}  ({DUR}s, {W}x{H}@{FPS})")


if __name__ == "__main__":
    main()
