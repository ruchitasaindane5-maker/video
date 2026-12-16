#!/usr/bin/env python3
"""
Render a scenes.json to an MP4 with the repository's headless,
Brag-inspired composition workflow (this does not invoke the Brag CLI).

A narration scene can contain one image or several timed shots; each shot
supports continuous pan and optional zoom-in/zoom-out motion. FFmpeg draws
the caption text using HarfBuzz, then the narrated scenes are concatenated.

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
    """Concat wav files with 400ms gaps; returns (waveform float32 mono, sr)."""
    pause = np.zeros(int(0.4 * sr_target), dtype=np.float32)
    parts = []
    for f in files:
        data, sr = sf.read(f, dtype="float32", always_2d=True)
        mono = data.mean(axis=1)
        if sr != sr_target:
            mono = resample(mono, sr, sr_target)
        parts.append(mono)
        parts.append(pause)
    return np.concatenate(parts), sr_target


import os

def make_caption_overlay(W: int, H: int) -> Image.Image:
    """Dark bottom bar + gold accent line + brand tag.
    Hindi/Unicode caption text is drawn by ffmpeg drawtext (HarfBuzz) —
    PIL without raqm cannot shape Devanagari.
    Brand tag comes from FACTS_BRAND env var; defaults to the history-facts series."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    vertical = H > W
    bar_h = int(H * (0.14 if vertical else 0.17))
    y0 = H - bar_h
    accent = max(4, H // 240)
    d.rectangle([0, y0, W, H], fill=(8, 6, 4, 165))
    d.rectangle([0, y0, W, y0 + accent], fill=(212, 175, 55, 255))
    tag_font = get_font(int(H * 0.020))
    brand = os.environ.get("FACTS_BRAND", "BHARAT KE ANKAHE FACTS")
    # soft shadow behind the brand tag so it stays legible over bright skies
    bx, by = int(W * 0.045), int(H * 0.028)
    d.text((bx + 2, by + 2), brand, font=tag_font, fill=(0, 0, 0, 130))
    d.text((bx, by), brand, font=tag_font, fill=(212, 175, 55, 235))
    return img


def run(cmd):
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        sys.exit(f"ffmpeg failed:\n{res.stderr[-3000:]}")
    return res


def probe_duration(path: Path) -> float:
    """Seconds, parsed from ffmpeg's banner (no ffprobe needed)."""
    res = subprocess.run([FFMPEG, "-i", str(path)], capture_output=True, text=True)
    import re
    m = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", res.stderr)
    if not m:
        return 0.0
    h, mnt, s = int(m.group(1)), int(m.group(2)), float(m.group(3))
    return h * 3600 + mnt * 60 + s


def mix_music_bed(video: Path, music: Path, volume: float = 0.16) -> Path:
    """Loop `music` under the finished video, ducked, faded, same duration."""
    dur = probe_duration(video)
    fade_out = max(0.0, dur - 2.0)
    out = video.with_suffix(".mixed.mp4")
    run([
        FFMPEG, "-y",
        "-i", str(video),
        "-stream_loop", "-1", "-i", str(music),
        "-filter_complex",
        f"[1:a]volume={volume},afade=t=in:st=0:d=1.5,"
        f"afade=t=out:st={fade_out:.2f}:d=2.0[m];"
        f"[0:a][m]amix=inputs=2:duration=first:dropout_transition=2[a]",
        "-map", "0:v", "-map", "[a]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
        "-shortest", str(out),
    ])
    out.replace(video)
    return video


def caption_filter(scene, idx, W, H, workdir: Path, dur: float) -> str:
    """Draw either one scene caption or optional timed Hindi caption cues.

    Cues are local to the scene and are shaped by FFmpeg/HarfBuzz. Keeping
    text in UTF-8 files avoids filter-expression escaping and preserves matras.
    """
    cues = scene.get("captions")
    if cues is None:
        cues = [{"text": scene.get("text", "")}]
    if not isinstance(cues, list):
        raise ValueError(f"scene {idx}: captions must be a list")
    if not cues:
        return "[ov]null[v]"

    vertical = H > W
    bar_h = int(H * (0.14 if vertical else 0.17))
    bar_top = H - bar_h
    filters = []
    last_end = 0.0
    for j, cue in enumerate(cues):
        text = cue["text"].replace("·", "—")
        caption_path = workdir / f"caption-{idx:02d}-{j:02d}.txt"
        caption_path.write_text(text, encoding="utf-8")
        fontsize = int(H * (0.036 if vertical else 0.046))
        fontsize = min(fontsize, max(28, int((W * 0.88) / (max(1, len(text)) * 0.60))))
        cap_y = bar_top + (bar_h - fontsize) // 2
        has_deva = any("\u0900" <= ch <= "\u097f" for ch in text)
        noto_bold = Path(__file__).parent / "fonts" / "NotoSansDevanagari-Bold.ttf"
        font_arg = str(noto_bold) if has_deva and noto_bold.exists() else FONT_CANDIDATES[0]

        enable = ""
        if "start" in cue or "end" in cue:
            start, end = float(cue["start"]), float(cue["end"])
            if start < last_end - 1e-6 or end <= start or end > dur + 0.05:
                raise ValueError(f"scene {idx}: invalid caption interval {start}–{end}")
            last_end = end
            enable = f":enable='gte(t,{start:.4f})*lt(t,{end:.4f})'"
        input_label = "ov" if j == 0 else f"cap{j-1}"
        output_label = "v" if j == len(cues) - 1 else f"cap{j}"
        filters.append(
            f"[{input_label}]drawtext=fontfile={font_arg}:textfile={caption_path}:"
            f"fontcolor=0xF5E29E:fontsize={fontsize}:x=(w-text_w)/2:y={cap_y}"
            f"{enable}[{output_label}]"
        )
    return ";".join(filters)


def partition_frames(frames: int, count: int) -> list[int]:
    """Split a scene into near-equal shots without losing a single frame."""
    if count < 1 or count > frames:
        raise ValueError("there must be at least one frame per shot")
    base, remainder = divmod(frames, count)
    return [base + (1 if i < remainder else 0) for i in range(count)]


def motion_expressions(fx: dict, frames: int) -> tuple[str, str, str]:
    """Return FFmpeg zoom/pan expressions, optionally oscillating both ways."""
    if frames < 1:
        raise ValueError("frames must be positive")
    if not fx.get("continuous"):
        return "min(zoom+0.0011,1.12)", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    zoom = max(0.01, min(0.20, float(fx.get("zoom", 0.10))))
    drift = max(0.0, min(0.015, float(fx.get("drift", 0.008))))
    mode = fx.get("mode", "linear")
    if mode == "oscillate":
        cycles = max(1.0, min(3.0, float(fx.get("cycles", 1.0))))
        phase = float(fx.get("phase", 0.0)) % (2 * np.pi)
        z = f"1.04+{zoom}*(0.5-0.5*cos(2*PI*{cycles}*on/{frames}+{phase:.6f}))"
    elif mode == "linear":
        z = f"1.04+{zoom}*on/{frames}"
    else:
        raise ValueError(f"unknown continuous motion mode {mode!r}")
    x = f"iw/2-(iw/zoom/2)+iw*{drift}*sin(2*PI*on/{frames})"
    y = f"ih/2-(ih/zoom/2)+ih*{drift/2}*cos(2*PI*on/{frames})"
    return z, x, y


def render_scene(idx, scene, W, H, fps, workdir: Path, crf=20, preset="fast"):
    # Optional multiple moving shots allow image changes while one continuous
    # narration clip plays, rather than freezing one picture for the clip.
    shots = scene.get("shots")
    if shots is None:
        shots = [{"image": scene["image"]}]
    if not isinstance(shots, list) or not shots:
        raise ValueError(f"scene {idx}: shots must be a nonempty list")
    for shot in shots:
        if not Path(shot["image"]).is_file():
            sys.exit(f"Missing image: {shot['image']}")
    audio_files = [Path(f) for f in scene["audio"]]
    for f in audio_files:
        if not f.exists():
            sys.exit(f"Missing audio file: {f}")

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

    captions = caption_filter(scene, idx, W, H, workdir, dur)

    # Each image is a finite moving shot. A narration scene can contain many
    # shots, so spoken audio and captions flow across cuts without restarting.
    frame_counts = partition_frames(frames, len(shots))
    oversample = max(1.0, min(2.0, float(scene.get("oversample", 2.0))))
    work_w, work_h = int(round(W * oversample / 2) * 2), int(round(H * oversample / 2) * 2)
    inputs, filters = [], []
    for j, (shot, count) in enumerate(zip(shots, frame_counts)):
        inputs += ["-loop", "1", "-framerate", str(fps), "-i", shot["image"]]
        fx = {**scene.get("fx", {}), **shot.get("fx", {})}
        z, x, y = motion_expressions(fx, count)
        filters.append(
            f"[{j}:v]scale={W}:{H}:force_original_aspect_ratio=increase,"
            f"crop={W}:{H},scale={work_w}:{work_h},"
            f"zoompan=z='{z}':d={count}:x='{x}':y='{y}':s={W}x{H}:fps={fps},"
            f"trim=end_frame={count},setpts=PTS-STARTPTS,setsar=1[shot{j}]"
        )
    joined = "".join(f"[shot{j}]" for j in range(len(shots)))
    if len(shots) > 1:
        filters.append(f"{joined}concat=n={len(shots)}:v=1:a=0[joined]")
    else:
        filters.append("[shot0]null[joined]")

    transition = scene.get("transition", "fade")
    if transition == "fade":
        fade_in, fade_out = 0.35, 0.45
    elif transition == "cut":
        fade_in = max(0.0, float(scene.get("fade_in", 0)))
        fade_out = max(0.0, float(scene.get("fade_out", 0)))
    else:
        raise ValueError(f"scene {idx}: unknown transition {transition!r}")
    post = []
    if fade_in:
        post.append(f"fade=t=in:st=0:d={fade_in:.3f}")
    if fade_out:
        post.append(f"fade=t=out:st={max(0.0, dur-fade_out):.3f}:d={fade_out:.3f}")
    post.append("format=yuv420p")
    filters.append(f"[joined]{','.join(post)}[bg]")
    audio_index, overlay_index = len(shots), len(shots) + 1
    inputs += ["-i", str(scene_wav), "-loop", "1", "-framerate", str(fps), "-i", str(overlay_path)]
    # The main picture is finite but the still overlay loops forever. End the
    # overlay when the picture ends, independently of the audio duration.
    filters.append(f"[bg][{overlay_index}:v]overlay=0:0:shortest=1[ov]")
    filters.append(captions)
    filters.append(f"[{audio_index}:a]afade=t=in:st=0:d=0.1,"
                   f"afade=t=out:st={max(0.0, dur-0.4):.3f}:d=0.4[a]")
    out = workdir / f"scene-{idx:02d}.mp4"
    run([
        FFMPEG, "-y", "-filter_complex_threads", "1", *inputs,
        "-filter_complex", ";".join(filters),
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-crf", str(crf), "-preset", preset,
        "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
        # Do not use output-level -shortest: the rounded video frame count can
        # extend slightly beyond the audio, and -shortest drops that last frame.
        str(out),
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
    crf = int(cfg.get("video_crf", 20))
    preset = cfg.get("video_preset", "fast")
    if not 0 <= crf <= 51 or preset not in {
        "ultrafast", "superfast", "veryfast", "faster", "fast", "medium", "slow", "slower", "veryslow"
    }:
        sys.exit("Invalid video_crf or video_preset")
    args.out.parent.mkdir(parents=True, exist_ok=True)

    total = 0.0
    with tempfile.TemporaryDirectory(prefix="brag-render-") as tmp:
        workdir = Path(tmp)
        scene_files = []
        for i, scene in enumerate(cfg["scenes"], 1):
            path, dur = render_scene(i, scene, W, H, fps, workdir, crf, preset)
            scene_files.append(path)
            total += dur
            print(f"scene {i:02d}: {dur:.1f}s -> {path.name}")
        concat = workdir / "concat.txt"
        concat.write_text("".join(f"file '{p}'\n" for p in scene_files))
        run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
             "-c", "copy", str(args.out)])
    music = cfg.get("music")
    if music:
        if not Path(music).exists():
            sys.exit(f"Missing music bed: {music}")
        print(f"Mixing music bed: {music} (volume {cfg.get('music_volume', 0.16)})")
        mix_music_bed(args.out, Path(music), float(cfg.get("music_volume", 0.16)))
    print(f"\nWrote {args.out}  ({total:.1f}s, {W}x{H}@{fps})")


if __name__ == "__main__":
    main()
