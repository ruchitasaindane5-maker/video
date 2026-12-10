#!/usr/bin/env python3
"""
Render a scenes.json (see playlist/<ep>/scenes.json) to an MP4 —
the /brag "composition" step for headless environments.
(brag: https://github.com/latent-spaces/brag — "Turn the project you
just created into a short, shareable launch video with one command."
This script is the headless equivalent: story + visuals + voice + mix.)

Each scene: CONTINUOUS Ken Burns motion on the still image (never a
paused still — every frame moves) + a PIL-rendered caption bar
(Cinzel-style gold-on-dark) + the scene's Hinglish audio
(multi-voice OmniVoice: NARRATOR / SHANTANU / GANGA / BHISHMA /
KRISHNA / ... or VoiceStudio exports), short fades, then concat.

Per-scene "motion" (continuous, no pause):
    zoom_in   (default) — slow push-in, centre
    zoom_out  — slow pull-back from 1.12 to 1.0
    pan_left  — drift left-to-right across the frame
    pan_right — drift right-to-left
    pan_up    — drift bottom-to-top (great for rivers / palaces)
    pan_down  — drift top-to-bottom
    drift     — gentle diagonal drift (zoom + pan combined)
    static    — legacy: tiny zoom only (avoid for Mahabharat series)

Usage:
    python tools/make_video.py --scenes playlist/short/scenes.json \
        --out video/short/samudragupta-short-hinglish.mp4
"""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import resample_poly


def resample(mono: np.ndarray, sr_in: int, sr_out: int) -> np.ndarray:
    if sr_in == sr_out:
        return mono.astype(np.float32)
    from math import gcd
    g = gcd(sr_in, sr_out)
    return resample_poly(mono, sr_out // g, sr_in // g).astype(np.float32)

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf",
]


def get_font(size: int) -> ImageFont.FreeTypeFont:
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def load_scene_audio(files, sr_target=44100):
    """Join dialogue with a brief 180ms turn-taking gap and no trailing dead air."""
    pause = np.zeros(int(0.18 * sr_target), dtype=np.float32)
    parts = []
    for i, f in enumerate(files):
        data, sr = sf.read(f, dtype="float32", always_2d=True)
        mono = data.mean(axis=1)
        if sr != sr_target:
            mono = resample(mono, sr, sr_target)
        parts.append(mono)
        if i + 1 < len(files):
            parts.append(pause)
    return np.concatenate(parts), sr_target


import os

def make_caption_overlay(W: int, H: int) -> Image.Image:
    """Dark lower caption band, gold rule and a subtle top vignette.
    Both the Hindi title tag and scene caption are drawn by ffmpeg drawtext
    (HarfBuzz); PIL without raqm cannot shape Devanagari correctly."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    vertical = H > W
    bar_h = int(H * (0.14 if vertical else 0.17))
    y0 = H - bar_h
    accent = max(4, H // 240)
    d.rectangle([0, y0, W, H], fill=(8, 6, 4, 165))
    d.rectangle([0, y0, W, y0 + accent], fill=(212, 175, 55, 255))
    # Subtle top vignette makes the series title readable over bright skies.
    top_h = int(H * 0.085)
    for yy in range(top_h):
        alpha = int(118 * (1 - yy / max(1, top_h)))
        d.line((0, yy, W, yy), fill=(5, 7, 12, alpha))
    return img


def run(cmd):
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        sys.exit(f"ffmpeg failed:\n{res.stderr[-3000:]}")
    return res


def render_scene(idx, scene, W, H, fps, workdir: Path):
    image = Path(scene["image"])
    audio_files = [Path(f) for f in scene["audio"]]
    for f in audio_files:
        if not f.exists():
            sys.exit(f"Missing audio file: {f}")
    if not image.exists():
        sys.exit(f"Missing image: {image}")

    # build scene audio wav
    audio, sr = load_scene_audio([str(f) for f in audio_files])
    hold = float(scene.get("hold", 0.5))
    audio = np.concatenate([audio, np.zeros(int(hold * sr), dtype=np.float32)])
    scene_wav = workdir / f"scene-{idx:02d}.wav"
    sf.write(str(scene_wav), audio, sr)
    dur = len(audio) / sr
    frames = max(1, int(round(dur * fps)))

    # caption overlay png (bar + tag only)
    overlay_path = workdir / f"overlay-{idx:02d}.png"
    overlay = make_caption_overlay(W, H)
    overlay.save(overlay_path)

    # caption text file for ffmpeg drawtext (HarfBuzz shapes Devanagari)
    caption_text = scene.get("text", "")
    caption_path = workdir / f"caption-{idx:02d}.txt"
    caption_path.write_text(caption_text.replace("·", "—"), encoding="utf-8")
    brand_text = os.environ.get("FACTS_BRAND", "BHARAT KE ANKAHE FACTS")
    brand_path = workdir / f"brand-{idx:02d}.txt"
    brand_path.write_text(brand_text, encoding="utf-8")
    vertical = H > W
    bar_h = int(H * (0.14 if vertical else 0.17))
    bar_top = H - bar_h
    fontsize = int(H * (0.036 if vertical else 0.046))
    _est = max(1, len(caption_text))
    _max_fs = int((W * 0.88) / (_est * 0.60))
    fontsize = min(fontsize, max(28, _max_fs))
    cap_y = bar_top + (bar_h - fontsize) // 2
    has_deva = any("\u0900" <= ch <= "\u097f" for ch in caption_text)
    noto_bold = Path(__file__).parent / "fonts" / "NotoSansDevanagari-Bold.ttf"
    if has_deva and noto_bold.exists():
        font_arg = str(noto_bold)  # drawtext/HarfBuzz shapes Devanagari
    else:
        font_arg = FONT_CANDIDATES[0]
    brand_has_deva = any("\u0900" <= ch <= "\u097f" for ch in brand_text)
    brand_font_arg = str(noto_bold) if brand_has_deva and noto_bold.exists() else FONT_CANDIDATES[0]
    brand_fontsize = int(H * (0.026 if vertical else 0.036))
    brand_x, brand_y = int(W * 0.045), int(H * 0.024)

    out = workdir / f"scene-{idx:02d}.mp4"
    # --- Continuous Ken Burns motion (never a paused still) ---
    # zoompan expressions per motion type. All motions run for the full
    # scene duration (audio + hold), so the image keeps moving.
    motion = str(scene.get("motion", "zoom_in")).lower()
    cx = "iw/2-(iw/zoom/2)"
    cy = "ih/2-(ih/zoom/2)"
    if motion == "zoom_out":
        # Linear pull-back across the ENTIRE clip; never settles into a still.
        zp = f"z='1.12-0.12*on/{frames}':d={frames}:x='{cx}':y='{cy}'"
    elif motion == "reveal":
        # Gentle continuous pull-back: preserve a full-body portrait while
        # revealing a little more of the surrounding scene over its duration.
        # Bottom-anchor the camera so feet stay in frame while it pulls back
        # continuously over the full clip, revealing more of the environment.
        zp = f"z='1.10-0.10*on/{frames}':d={frames}:x='{cx}':y='ih-ih/zoom'"
    elif motion == "pan_left":
        zp = f"z='1.08':d={frames}:x='(iw-iw/zoom)*(1-on/{frames})':y='{cy}'"
    elif motion == "pan_right":
        zp = f"z='1.08':d={frames}:x='(iw-iw/zoom)*(on/{frames})':y='{cy}'"
    elif motion == "pan_up":
        zp = f"z='1.08':d={frames}:x='{cx}':y='(ih-ih/zoom)*(1-on/{frames})'"
    elif motion == "pan_down":
        zp = f"z='1.08':d={frames}:x='{cx}':y='(ih-ih/zoom)*(on/{frames})'"
    elif motion == "drift":
        # Combined diagonal pan + gentle zoom, both animated for full duration.
        zp = (f"z='1.02+0.10*on/{frames}':d={frames}:"
              f"x='(iw-iw/zoom)*(on/{frames})':y='(ih-ih/zoom)*(on/{frames})'")
    elif motion == "static":
        # Legacy label only: even this mode has continuous low-amplitude zoom.
        zp = f"z='1.0+0.06*on/{frames}':d={frames}:x='{cx}':y='{cy}'"
    else:  # zoom_in (default): continuous push-in throughout the entire scene
        zp = f"z='1.0+0.12*on/{frames}':d={frames}:x='{cx}':y='{cy}'"
    vf = (
        f"scale={W}:{H}:force_original_aspect_ratio=increase,"
        f"crop={W}:{H},"
        f"scale={W*2}:{H*2},"
        f"zoompan={zp}:s={W}x{H}:fps={fps},"
        f"fade=t=in:st=0:d=0.25,fade=t=out:st={max(0.0, dur-0.35):.3f}:d=0.35,"
        f"format=yuv420p"
    )
    run([
        FFMPEG, "-y",
        "-loop", "1", "-framerate", str(fps), "-i", str(image),
        "-i", str(scene_wav),
        "-loop", "1", "-framerate", str(fps), "-i", str(overlay_path),
        "-filter_complex",
        f"[0:v]{vf}[bg];[bg][2:v]overlay=0:0[ov];"
        f"[ov]drawtext=fontfile={brand_font_arg}:textfile={brand_path}:"
        f"fontcolor=0xF7D370:fontsize={brand_fontsize}:x={brand_x}:y={brand_y}:"
        f"shadowcolor=black@0.85:shadowx=2:shadowy=2[br];"
        f"[br]drawtext=fontfile={font_arg}:textfile={caption_path}:"
        f"fontcolor=0xF5E29E:fontsize={fontsize}:x=(w-text_w)/2:y={cap_y}[v];"
        f"[1:a]afade=t=in:st=0:d=0.1,afade=t=out:st={max(0.0, dur-0.4):.3f}:d=0.4[a]",
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-crf", "20", "-preset", "fast",
        "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
        "-shortest", str(out),
    ])
    return out, dur


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenes", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    cfg = json.loads(args.scenes.read_text())
    W, H = cfg["resolution"]
    fps = int(cfg.get("fps", 30))
    args.out.parent.mkdir(parents=True, exist_ok=True)

    total = 0.0
    with tempfile.TemporaryDirectory(prefix="brag-render-") as tmp:
        workdir = Path(tmp)
        scene_files = []
        for i, scene in enumerate(cfg["scenes"], 1):
            path, dur = render_scene(i, scene, W, H, fps, workdir)
            scene_files.append(path)
            total += dur
            print(f"scene {i:02d}: {dur:.1f}s -> {path.name}")
        concat = workdir / "concat.txt"
        concat.write_text("".join(f"file '{p}'\n" for p in scene_files))
        run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
             "-c", "copy", str(args.out)])
    print(f"\nWrote {args.out}  ({total:.1f}s, {W}x{H}@{fps})")


if __name__ == "__main__":
    main()
