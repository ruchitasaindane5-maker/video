#!/usr/bin/env python3
"""
Continuous cinematic image animation — the "living image" renderer.

Keeps the AI-generated artwork on screen for the whole scene while adding
NON-STOP visual effects, so the video never feels like a static slideshow:

  • Ken Burns drift — slow continuous zoom + pan (sinusoidal, never settles)
  • Particles      — dust motes / embers floating upward with depth parallax
  • Light sweep    — a soft diagonal ray slowly crossing the frame
  • Fog            — drifting translucent haze bands
  • Water shimmer  — subtle horizontal ripple displacement (river scenes)
  • Vignette pulse — gentle breathing vignette
  • Film grain     — animated fine noise
  • Color grade    — warm gold shadows / teal highlights

Mystery layer (opt-in per scene, used by Episode 2):
  • Light shafts   — volumetric god-rays slowly swinging across the frame
  • Torch flicker  — breathing exposure + warm pulse (firelight/discovery)
  • Ancient letters — faint glyphs swimming through the haze
  • Push-in        — accelerate-in zoom onto one detail (reveal shot)
  • Darkness       — deepened shadows for a buried/secret mood

Scenes are defined in scenes.json; each scene may set:
    { "image": "...", "audio": [...], "text": "...",
      "fx": {"particles":"dust|embers|none", "shimmer":0..1, "fog":0..1,
             "zoom":0.10, "sweep":0.5}, "hold":0.6 }

Frames are rendered in parallel worker processes and encoded per scene,
then concatenated, captioned, faded, and mixed with the music bed —
same output contract as tools/make_video.py.

Usage:
    python tools/make_cinematic.py \
        --scenes playlist/unsolved-ep1/short-cinematic/scenes.json \
        --out video/unsolved-ep1/saraswati-short.mp4
"""

import argparse
import json
import math
import os
import sys
import tempfile
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from make_video import FFMPEG, FONT_CANDIDATES, load_scene_audio, make_caption_overlay, probe_duration, run  # noqa

W, H = 1080, 1920
FPS = 30
_WORK = {}


def _h(i, salt=0.0):
    x = math.sin(i * 12.9898 + salt * 78.233) * 43758.5453
    return x - math.floor(x)


def cover(img: Image.Image, w: int, h: int) -> Image.Image:
    iw, ih = img.size
    scale = max(w / iw, h / ih)
    nw, nh = int(iw * scale + 0.5), int(ih * scale + 0.5)
    img = img.resize((nw, nh), Image.LANCZOS)
    x0, y0 = (nw - w) // 2, (nh - h) // 2
    return img.crop((x0, y0, x0 + w, y0 + h))


def prepare(image_path, w, h, render_scale):
    """Precompute the working-size RGB array, coordinate grids, vignette."""
    rw, rh = int(w * render_scale), int(h * render_scale)
    base = cover(Image.open(image_path).convert("RGB"), rw, rh)
    arr = np.asarray(base).astype(np.float32)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    vy = np.linspace(-1, 1, rh, dtype=np.float32)[:, None]
    vx = np.linspace(-1, 1, rw, dtype=np.float32)[None, :]
    r2 = (vx * vx + vy * vy)[..., None]
    # vignette mask with gentle breathing room; intensity applied per frame
    return arr, xx, yy, rw, rh, np.clip(r2, 0, 1.6)


def grade(arr, w, h):
    """Warm-gold shadows / teal highlights cinematic grade."""
    luma = arr.mean(axis=2, keepdims=True) / 255.0
    shadow = np.clip(1.0 - luma * 1.6, 0, 1)
    highlight = np.clip((luma - 0.45) * 1.8, 0, 1)
    arr = arr + shadow * np.array([10, 6, -4], dtype=np.float32)
    arr = arr + highlight * np.array([-6, 4, 10], dtype=np.float32)
    return arr


def vignette(arr, r2, strength=0.34):
    mask = np.clip(1.0 - strength * r2, 0.55, 1.0)
    return arr * mask


def warp(arr, xx, yy, p, amount=0.10, drift=0.02, shimmer_strength=0.0, push=0.0):
    """FUSED continuous Ken Burns + water shimmer — one resampling pass.

    The zoom/pan field and the ripple displacement are composed analytically
    first, then the image is sampled once with bilinear interpolation.
    """
    h, w = arr.shape[:2]
    if push > 0:
        # accelerate-in: slow start, then a committed push onto the detail
        zoom = 1.0 + amount * (2.6 * p ** 2.2) + 0.012 * math.sin(p * 9.42)
    else:
        zoom = 1.0 + amount * (0.5 - 0.5 * math.cos(p * math.pi)) + 0.015 * math.sin(p * 9.42)
    cx = w * (0.5 + drift * math.sin(p * 3.1) + 0.02 * math.sin(p * 7.3))
    cy = h * (0.5 + drift * math.cos(p * 2.3))
    sx = (xx - cx) / zoom + cx
    sy = (yy - cy) / zoom + cy
    if shimmer_strength > 0:
        band = np.clip((yy / h - 0.42) / 0.58, 0, 1)
        sx = sx + np.sin(yy * 0.045 + p * 9.0) * 4.0 * band * shimmer_strength
        sy = sy + np.cos(xx * 0.020 + p * 6.0) * 1.6 * band * shimmer_strength
    sx = np.clip(sx, 0, w - 1.001)
    sy = np.clip(sy, 0, h - 1.001)
    x0 = sx.astype(np.int32); y0 = sy.astype(np.int32)
    fx = (sx - x0)[..., None]; fy = (sy - y0)[..., None]
    top = arr[y0, x0] * (1 - fx) + arr[y0, x0 + 1] * fx
    bot = arr[y0 + 1, x0] * (1 - fx) + arr[y0 + 1, x0 + 1] * fx
    return top * (1 - fy) + bot * fy


def light_sweep(arr, xx, yy, p, strength):
    """Soft diagonal ray drifting across the frame."""
    if strength <= 0:
        return arr
    h, w = arr.shape[:2]
    pos = (p * 1.3 % 1.25) - 0.12
    diag = (xx / w) * 0.75 + (yy / h) * 0.45
    band = np.exp(-((diag - pos) ** 2) / 0.018)
    flicker = 0.85 + 0.15 * math.sin(p * 17.0)
    gain = 1.0 + band[..., None] * 0.30 * strength * flicker
    return arr * gain


_GLYPH_CACHE = {}


def _glyph(ch, size, rot, warm):
    key = (ch, int(size), int(rot), bool(warm))
    if key not in _GLYPH_CACHE:
        from PIL import ImageFont
        f = ImageFont.truetype(str(Path(__file__).parent / "fonts" / "NotoSansDevanagari-SemiBold.ttf"), max(8, int(size)))
        im = Image.new("L", (size * 3, size * 3), 0)
        d = ImageDraw.Draw(im)
        d.text((size * 0.4, size * 0.4), ch, font=f, fill=255)
        im = im.rotate(rot, expand=False, resample=Image.BICUBIC)
        _GLYPH_CACHE[key] = np.asarray(im, dtype=np.float32) / 255.0
    return _GLYPH_CACHE[key]


GLYPHS = "ॐ शिव नमः कैलाश रहस्य गुप्त ॐ नमः शिवाय रुद्र"


def ancient_letters(arr, p, strength=0.0, count=9):
    """Faint Devanagari glyphs drifting up through the haze — a 'secret text' layer."""
    if strength <= 0:
        return arr
    h, w = arr.shape[:2]
    out = arr
    for i in range(count):
        ch = GLYPHS[i % len(GLYPHS)]
        size = int((h * 0.055) * (0.55 + 0.75 * _h(i, 21)))
        spr = _glyph(ch, size, int(_h(i, 22) * 40 - 20), i % 2 == 0)
        sh, sw = spr.shape
        cyc = (p * (0.14 + 0.10 * _h(i, 23)) + _h(i, 24)) % 1.0
        x = int(_h(i, 25) * (w - sw) + math.sin(cyc * 6.283 + i) * w * 0.01)
        y = int(h * (1.02 - cyc * 1.10))
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(w, x + sw), min(h, y + sh)
        if x1 <= x0 or y1 <= y0:
            continue
        a = spr[y0 - y:y1 - y, x0 - x:x1 - x][..., None] * (0.42 * strength * (0.35 + 0.65 * math.sin(cyc * math.pi)))
        col = np.array([232, 200, 120] if i % 2 == 0 else [190, 210, 235], dtype=np.float32)
        out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - a) + col * a
    return out


def light_shafts(arr, xx, yy, p, strength=0.0, count=3):
    """Volumetric god-rays descending from the top, slowly swinging."""
    if strength <= 0:
        return arr
    h, w = arr.shape[:2]
    acc = np.zeros((h, w), dtype=np.float32)
    for k in range(count):
        sway = math.sin(p * 1.9 + k * 2.4) * 0.16
        width_k = 0.035 + 0.02 * _h(k, 31)
        center = 0.15 + 0.70 * ((k + 0.5) / count) + sway
        x_n = xx / w
        y_n = yy / h
        band = np.exp(-((x_n - (center + 0.35 * y_n)) ** 2) / width_k)
        fall = np.clip(1.15 - y_n * 1.25, 0, 1)
        acc += band * fall
    flicker = 0.82 + 0.18 * math.sin(p * 13.0) * math.sin(p * 5.3 + 1.1)
    gain = 1.0 + np.clip(acc, 0, 1.4)[..., None] * 0.22 * strength * flicker
    warm = np.array([1.04, 1.0, 0.92], dtype=np.float32)
    return arr * gain * warm


def torch_flicker(arr, p, strength=0.0):
    """Breathing exposure + warm pulse — torchlight/discovery mood."""
    if strength <= 0:
        return arr
    f = 1.0 + strength * (0.055 * math.sin(p * 23.0) + 0.035 * math.sin(p * 41.0 + 0.7)
                          + 0.02 * math.sin(p * 9.0))
    warm = np.array([1.0 + 0.05 * strength, 1.0 + 0.01 * strength, 1.0 - 0.06 * strength], dtype=np.float32)
    return arr * f * warm


def deepen(arr, strength=0.0):
    """Crush shadows for a buried/secret mood without losing highlight detail."""
    if strength <= 0:
        return arr
    luma = arr.mean(axis=2, keepdims=True) / 255.0
    mask = np.clip(1.0 - luma * 2.2, 0, 1)
    return arr * (1.0 - 0.35 * strength * mask)


def fog(arr, xx, yy, p, strength):
    if strength <= 0:
        return arr
    h, w = arr.shape[:2]
    # compute the haze field on a quarter-resolution grid and upscale —
    # visually identical once blurred by the gaussian falloff.
    sh, sw = max(2, h // 4), max(2, w // 4)
    sx = xx[::4, ::4][:sh, :sw]
    sy = yy[::4, ::4][:sh, :sw]
    a_total = np.zeros((sh, sw), dtype=np.float32)
    for k in range(2):
        cy = h * (0.58 + 0.22 * k) + math.sin(p * 2.0 + k * 2.1) * h * 0.03
        cx = ((p * (0.10 + 0.05 * k)) % 1.3 - 0.15) * w
        dist = ((sx - cx) / (w * 0.62)) ** 2 + ((sy - cy) / (h * 0.075)) ** 2
        a_total += np.exp(-dist * 1.7) * 0.20 * strength
    a_small = np.clip(a_total, 0, 0.45)
    a = np.asarray(Image.fromarray((a_small * 255).astype(np.uint8))
                   .resize((w, h), Image.BILINEAR), dtype=np.float32)[..., None] / 255.0
    return arr * (1 - a) + np.array([206, 210, 222], dtype=np.float32) * a


_SPRITE_CACHE = {}


def _sprite(radius_key, size):
    """Soft round falloff sprite (precomputed, reused for every particle)."""
    key = (radius_key, int(size * 10))
    if key not in _SPRITE_CACHE:
        r = max(1, int(size))
        gy, gx = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
        d2 = (gx * gx + gy * gy) / (size * size)
        _SPRITE_CACHE[key] = np.clip(1.0 - d2, 0, 1).astype(np.float32)
    return _SPRITE_CACHE[key]


def particles(arr, p, kind, count=46):
    if kind == "none":
        return arr
    h, w = arr.shape[:2]
    out = arr
    for i in range(count):
        depth = 0.35 + 0.65 * _h(i, 7)
        cyc = (p * (0.05 + 0.10 * depth) + _h(i, 1)) % 1.0
        x = (_h(i, 2) * w + math.sin(cyc * 6.283 + i) * 26 * depth) % w
        y = h * (1.06 - cyc * 1.16)
        size = max(1.0, (1.2 + 3.2 * _h(i, 3)) * depth)
        tw = 0.5 + 0.5 * math.sin(p * 30 + i * 2.39)
        if kind == "embers":
            col = np.array([255, 176 + 50 * tw, 80], dtype=np.float32)
            alpha = (0.50 + 0.40 * tw) * (1 - cyc * 0.55)
        else:
            col = np.array([240, 226, 190], dtype=np.float32)
            alpha = (0.22 + 0.30 * tw) * (1 - cyc * 0.45)
        spr = _sprite(i % 8, size)
        sh, sw = spr.shape
        cx, cy = int(x), int(y)
        x0, y0 = cx - sw // 2, cy - sh // 2
        xa0, ya0 = max(0, x0), max(0, y0)
        xa1, ya1 = min(w, x0 + sw), min(h, y0 + sh)
        if xa1 <= xa0 or ya1 <= ya0:
            continue
        sa = spr[ya0 - y0:ya1 - y0, xa0 - x0:xa1 - x0][..., None] * alpha
        out[ya0:ya1, xa0:xa1] = out[ya0:ya1, xa0:xa1] * (1 - sa) + col * sa
    return out


def grain(arr, seed, amount=5.0):
    rng = np.random.default_rng(seed)
    h, w = arr.shape[:2]
    small = rng.standard_normal((max(2, h // 3), max(2, w // 3)), dtype=np.float32)
    noise = np.asarray(Image.fromarray(((small + 1.5) * 60).clip(0, 255).astype(np.uint8))
                       .resize((w, h), Image.BILINEAR), dtype=np.float32)
    noise = (noise / 60.0 - 1.5)[..., None]
    return arr + noise * amount


def render_frame(args):
    idx, scene_idx, p, cfg, image_path, w, h, scale, out_path = args
    arr, xx, yy, rw, rh, r2 = _WORK["scene"]
    fx = cfg.get("fx", {})
    frame = warp(arr, xx, yy, p, amount=float(fx.get("zoom", 0.10)),
                 drift=float(fx.get("drift", 0.02)),
                 shimmer_strength=float(fx.get("shimmer", 0.0)),
                 push=float(fx.get("push", 0.0)))
    frame = fog(frame, xx, yy, p, float(fx.get("fog", 0.0)))
    frame = light_shafts(frame, xx, yy, p, float(fx.get("shafts", 0.0)),
                         int(fx.get("shaft_count", 3)))
    frame = light_sweep(frame, xx, yy, p, float(fx.get("sweep", 0.45)))
    frame = torch_flicker(frame, p, float(fx.get("flicker", 0.0)))
    frame = particles(frame, p, fx.get("particles", "dust"),
                      int(fx.get("particle_count", 46)))
    frame = ancient_letters(frame, p, float(fx.get("letters", 0.0)),
                            int(fx.get("letter_count", 9)))
    frame = grade(frame, rw, rh)
    frame = deepen(frame, float(fx.get("darkness", 0.0)))
    frame = vignette(frame, r2, 0.34 + 0.04 * math.sin(p * 3.1))
    frame = grain(frame, seed=idx * 7 + scene_idx, amount=float(fx.get("grain", 2.2)))
    img = Image.fromarray(np.clip(frame, 0, 255).astype(np.uint8), "RGB")
    if scale != 1.0:
        img = img.resize((w, h), Image.LANCZOS)
    img.save(out_path, quality=90)
    return idx


def init_worker(scene_arr):
    _WORK["scene"] = scene_arr


def build_scene(i, scene, cfg, w, h, fps, workdir, args):
    audio_files = [Path(f) for f in scene["audio"]]
    for f in audio_files:
        if not f.exists():
            sys.exit(f"Missing audio: {f}")
    audio, sr = load_scene_audio([str(f) for f in audio_files])
    hold = float(scene.get("hold", 0.5))
    audio = np.concatenate([audio, np.zeros(int(hold * sr), dtype=np.float32)])
    scene_wav = workdir / f"scene-{i:02d}.wav"
    sf.write(str(scene_wav), audio, sr)
    dur = len(audio) / sr
    frames = max(1, int(round(dur * fps)))

    scale = float(cfg.get("render_scale", 0.6))
    arr, xx, yy, rw, rh, r2 = prepare(scene["image"], w, h, scale)

    frame_dir = workdir / f"frames-{i:02d}"
    frame_dir.mkdir()
    tasks = [(f_idx, i, min(1.0, (f_idx / fps) / dur) if dur > 0 else 1.0,
              scene, scene["image"], w, h, scale,
              str(frame_dir / f"f-{f_idx:05d}.jpg")) for f_idx in range(frames)]

    workers = int(cfg.get("workers", 0))
    if workers > 1:
        with Pool(workers, initializer=init_worker, initargs=((arr, xx, yy, rw, rh, r2),)) as pool:
            for done, _ in enumerate(pool.imap_unordered(render_frame, tasks, chunksize=16), 1):
                if done % 250 == 0:
                    print(f"    scene {i:02d}: {done}/{frames} frames", flush=True)
    else:
        init_worker((arr, xx, yy, rw, rh, r2))
        for done, task in enumerate(tasks, 1):
            render_frame(task)
            if done % 250 == 0:
                print(f"    scene {i:02d}: {done}/{frames} frames", flush=True)

    silent = workdir / f"silent-{i:02d}.mp4"
    run([FFMPEG, "-y", "-framerate", str(fps), "-i", str(frame_dir / "f-%05d.jpg"),
         "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p",
         str(silent)])
    for fjpg in frame_dir.glob("*.jpg"):
        fjpg.unlink()
    frame_dir.rmdir()

    overlay_path = workdir / f"overlay-{i:02d}.png"
    make_caption_overlay(w, h).save(overlay_path)
    caption_path = workdir / f"caption-{i:02d}.txt"
    caption_text = scene.get("text", "")
    caption_path.write_text(caption_text.replace("·", "—"), encoding="utf-8")
    vertical = h > w
    bar_h = int(h * (0.14 if vertical else 0.17))
    bar_top = h - bar_h
    fontsize = int(h * (0.036 if vertical else 0.046))
    est = max(1, len(caption_text))
    fontsize = min(fontsize, max(28, int((w * 0.88) / (est * 0.60))))
    cap_y = bar_top + (bar_h - fontsize) // 2
    has_deva = any("\u0900" <= ch <= "\u097f" for ch in caption_text)
    noto_bold = Path(__file__).parent / "fonts" / "NotoSansDevanagari-Bold.ttf"
    font_arg = str(noto_bold) if (has_deva and noto_bold.exists()) else FONT_CANDIDATES[0]
    fade_out = max(0.0, dur - 0.45)
    out = workdir / f"scene-{i:02d}.mp4"
    run([FFMPEG, "-y", "-i", str(silent), "-i", str(scene_wav),
         "-loop", "1", "-framerate", str(fps), "-i", str(overlay_path),
         "-filter_complex",
         f"[0:v]fade=t=in:st=0:d=0.3,fade=t=out:st={fade_out:.3f}:d=0.45,format=yuv420p[bg];"
         f"[bg][2:v]overlay=0:0[ov];"
         f"[ov]drawtext=fontfile={font_arg}:textfile={caption_path}:"
         f"fontcolor=0xF5E29E:fontsize={fontsize}:x=(w-text_w)/2:y={cap_y}[v];"
         f"[1:a]afade=t=in:st=0:d=0.1,afade=t=out:st={max(0.0, dur-0.4):.3f}:d=0.4[a]",
         "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-crf", "19", "-preset", "fast",
         "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
         "-shortest", str(out)])
    return out, dur


def mix_music(video, music, volume, dur):
    fade_out = max(0.0, dur - 2.0)
    out = video.with_suffix(".mixed.mp4")
    run([FFMPEG, "-y", "-i", str(video), "-stream_loop", "-1", "-i", str(music),
         "-filter_complex",
         f"[1:a]volume={volume},afade=t=in:st=0:d=1.5,afade=t=out:st={fade_out:.2f}:d=2.0[m];"
         f"[0:a][m]amix=inputs=2:duration=first:dropout_transition=2[a]",
         "-map", "0:v", "-map", "[a]",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
         "-shortest", str(out)])
    out.replace(video)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scenes", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    cfg = json.loads(args.scenes.read_text())
    w, h = cfg.get("resolution", [W, H])
    fps = int(cfg.get("fps", FPS))
    args.out.parent.mkdir(parents=True, exist_ok=True)

    total = 0.0
    with tempfile.TemporaryDirectory(prefix="cinematic-") as tmp:
        workdir = Path(tmp)
        scene_files = []
        for i, scene in enumerate(cfg["scenes"], 1):
            print(f"scene {i:02d}: {scene.get('text','')[:40]}", flush=True)
            out, dur = build_scene(i, scene, cfg, w, h, fps, workdir, args)
            scene_files.append(out)
            total += dur
            print(f"scene {i:02d}: {dur:.1f}s -> {out.name}", flush=True)
        concat = workdir / "concat.txt"
        concat.write_text("".join(f"file '{p}'\n" for p in scene_files))
        run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
             "-c", "copy", str(args.out)])

    music = cfg.get("music")
    if music and Path(music).exists():
        print(f"Mixing music bed: {music}")
        mix_music(args.out, Path(music), float(cfg.get("music_volume", 0.14)), total)
    print(f"\nWrote {args.out}  ({total:.1f}s, {w}x{h}@{fps})")


if __name__ == "__main__":
    main()
