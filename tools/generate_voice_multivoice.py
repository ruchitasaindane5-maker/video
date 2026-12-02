#!/usr/bin/env python3
"""
TRUE multi-voice storytelling TTS for the "Unsolved Mysteries of India" pack.

Unlike `generate_voice_local.py` (one espeak voice with pitch/rate presets),
this uses FOUR genuinely different neural speaker models — different people,
not tone variants:

    NARRATOR  -> Rohan      (male, warm storyteller)
    HISTORIAN -> Priyamvada (female, clear researcher)
    SAGE      -> Amit       (male, deep ancient sage)
    PRATHAM   -> Pratham    (male, neutral assistant voice — optional 4th)

Models are Piper VITS voices (hi_IN, 22.05 kHz) from
https://github.com/anmol-shrivastav/tts-hindi (MIT), which mirrors the
rhasspy/piper-voices Hindi speakers. The tool downloads them once into
~/.cache/unsolved-voices/ (outside the repo — keeps ~250 MB of weights out
of Git).

Offline, no API keys. Output contract matches generate_voice_omnivoice.py:
one WAV per [SPEAKER] line plus a concatenated master.wav.

Usage:
    python tools/generate_voice_multivoice.py \
        --script playlist/unsolved-ep1/short/voice-script.txt \
        --out audio/unsolved-ep1-short
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

SR_TARGET = 44100
CACHE = Path.home() / ".cache" / "unsolved-voices" / "tts-hindi"
REPO = "https://github.com/anmol-shrivastav/tts-hindi.git"

# Speaker tag -> (model filename, display name, description)
VOICES = {
    "NARRATOR":  ("hi_IN-rohan-medium.onnx", "Rohan", "male, warm storyteller"),
    "HISTORIAN": ("hi_IN-priyamvada-medium.onnx", "Priyamvada", "female, clear researcher"),
    "SAGE":      ("hi_IN-amit-medium.onnx", "Amit", "male, deep ancient sage"),
    "PRATHAM":   ("hi_IN-pratham-medium.onnx", "Pratham", "male, neutral assistant"),
}
DEFAULT = "NARRATOR"


def ensure_models():
    models = CACHE / "models" / "hi"
    needed = [v[0] for v in VOICES.values()]
    if all((models / n).exists() for n in needed):
        return models
    print(f"Downloading Hindi voice models into {CACHE} (one-time, ~250 MB)...")
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    if not (CACHE / ".git").exists():
        subprocess.run(["git", "clone", "--depth", "1", "--filter=blob:none",
                        "--sparse", REPO, str(CACHE)], check=True)
        subprocess.run(["git", "-C", str(CACHE), "sparse-checkout", "set", "models/hi"],
                       check=True)
    missing = [n for n in needed if not (models / n).exists()]
    if missing:
        sys.exit(f"Models missing after download: {missing}")
    return models


def parse_script(path: Path):
    pattern = re.compile(r"^\[([A-Z_]+)\]\s*(.+)$")
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        m = pattern.match(line)
        if m:
            yield m.group(1), m.group(2).strip()
        else:
            yield DEFAULT, line


def resample(mono, sr_in, sr_out):
    if sr_in == sr_out:
        return mono.astype(np.float32)
    from math import gcd
    from scipy.signal import resample_poly
    g = gcd(sr_in, sr_out)
    return resample_poly(mono, sr_out // g, sr_in // g).astype(np.float32)


def post(audio, sr):
    audio = audio - np.mean(audio)
    peak = float(np.max(np.abs(audio))) or 1.0
    audio = audio * (0.80 / peak)
    fade = min(int(0.03 * sr), len(audio) // 2)
    if fade > 0:
        audio[:fade] *= np.linspace(0, 1, fade)
        audio[-fade:] *= np.linspace(1, 0, fade)
    return audio.astype(np.float32)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--script", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    if not args.script.exists():
        sys.exit(f"Script not found: {args.script}")
    try:
        from piper import PiperVoice
    except ImportError:
        sys.exit("Missing dependency: pip install piper-tts soundfile numpy scipy")

    models_dir = ensure_models()
    loaded = {}
    for tag, (fname, display, desc) in VOICES.items():
        print(f"  {tag:9s} -> {display:11s} ({desc})")
        loaded[tag] = PiperVoice.load(str(models_dir / fname))

    lines = list(parse_script(args.script))
    args.out.mkdir(parents=True, exist_ok=True)
    print(f"Parsed {len(lines)} lines from {args.script}")

    wavs, manifest = [], []
    for i, (speaker, text) in enumerate(lines, 1):
        tag = speaker if speaker in loaded else DEFAULT
        voice = loaded[tag]
        chunks = []
        for chunk in voice.synthesize(text):
            chunks.append(chunk.audio_float_array)
        audio = np.concatenate(chunks) if chunks else np.zeros(int(0.4 * 22050), dtype=np.float32)
        sr = voice.config.sample_rate
        audio = post(audio, sr)
        audio44 = resample(audio, sr, SR_TARGET)
        name = f"{i:02d}-{tag.lower()}.wav"
        sf.write(str(args.out / name), audio44, SR_TARGET)
        wavs.append(audio44)
        manifest.append((name, tag, len(audio44) / SR_TARGET))
        print(f"  [{i:02d}] {tag:9s} {len(audio44)/SR_TARGET:5.1f}s  {text[:44]}")

    pause = np.zeros(int(0.45 * SR_TARGET), dtype=np.float32)
    master = np.concatenate([x for w in wavs for x in (w, pause)])
    sf.write(str(args.out / "master.wav"), master, SR_TARGET)
    print(f"\nWrote {len(wavs)} clips + master.wav ({len(master)/SR_TARGET:.1f}s) to {args.out}")


if __name__ == "__main__":
    main()
