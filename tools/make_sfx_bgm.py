#!/usr/bin/env python3
"""
SFX + BGM synthesis for Lost Treasures of the World (headless, no samples needed).

Renders into audio/<series>/:
  sfx/whoosh.wav   — transition sweep (scenes cuts)
  sfx/boom.wav     — deep impact (hooks / twists)
  sfx/shimmer.wav  — diamond sparkle chime
  sfx/rumble.wav   — thunder/curse rumble
  bgm.wav          — cinematic ambient bed (loopable, ~90s)

Usage:
    python tools/make_sfx_bgm.py --out audio/treasures-ep1-full
    python tools/make_sfx_bgm.py --out audio/treasures-ep1-short
"""

import argparse
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 44100


def env(n, attack, decay, curve=2.0):
    """Simple AD envelope."""
    a = max(1, int(attack * SR))
    d = max(1, int(decay * SR))
    e = np.ones(n, dtype=np.float32)
    a = min(a, n)
    e[:a] = np.linspace(0, 1, a, dtype=np.float32)
    d = min(d, n - a) if n > a else 0
    if d > 0:
        e[n - d:] = (np.linspace(1, 0, d, dtype=np.float32)) ** curve
    return e


def whoosh(dur=0.9):
    """Band-swept noise — transition whoosh."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = np.random.default_rng(7).standard_normal(n).astype(np.float32)
    # crude band sweep: modulate noise by rising sine + close with lowpass-ish smoothing
    sweep = np.sin(2 * np.pi * (300 + 1800 * (t / dur)) * t).astype(np.float32)
    x = noise * (0.4 + 0.6 * np.abs(sweep))
    # smooth (moving average = one-pole lowpass)
    k = np.ones(24, dtype=np.float32) / 24
    x = np.convolve(x, k, mode="same").astype(np.float32)
    x *= env(n, 0.08, dur * 0.6, curve=1.5)
    return x / (np.max(np.abs(x)) + 1e-9) * 0.75


def boom(dur=1.6):
    """Deep sub impact."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 68 * np.exp(-t * 1.6) + 32  # pitch drop 100→32 Hz
    phase = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(phase).astype(np.float32)
    x += 0.3 * np.sin(2 * phase).astype(np.float32)
    x *= env(n, 0.005, dur * 0.9, curve=2.2)
    # add a little noise transient
    rng = np.random.default_rng(11)
    click = rng.standard_normal(n).astype(np.float32) * np.exp(-t * 28)
    x = x + 0.25 * click
    return x / (np.max(np.abs(x)) + 1e-9) * 0.9


def shimmer(dur=1.8):
    """Bell/sparkle chime for the diamond."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    partials = [1046.5, 1318.5, 1568.0, 2093.0, 2637.0]
    x = np.zeros(n, dtype=np.float32)
    for i, f in enumerate(partials):
        amp = 0.5 ** i
        det = 1 + 0.002 * ((i % 2) * 2 - 1)
        x += amp * np.sin(2 * np.pi * f * det * t + i).astype(np.float32)
    x *= env(n, 0.01, dur * 0.95, curve=2.5)
    return x / (np.max(np.abs(x)) + 1e-9) * 0.55


def rumble(dur=2.4):
    """Thunder/curse low rumble."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(23)
    noise = rng.standard_normal(n).astype(np.float32)
    # heavy lowpass: repeated moving average
    for _ in range(6):
        k = np.ones(64, dtype=np.float32) / 64
        noise = np.convolve(noise, k, mode="same").astype(np.float32)
    sub = np.sin(2 * np.pi * 44 * t).astype(np.float32) * 0.6
    x = noise * 1.4 + sub
    x *= env(n, 0.15, dur * 0.8, curve=1.8)
    return x / (np.max(np.abs(x)) + 1e-9) * 0.8


def bgm(dur=90.0):
    """
    Cinematic ambient bed: low tanpura-like drone + slow minor pads + soft pulse.
    Loopable-ish; mono 44.1k.
    """
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n, dtype=np.float32)

    # Root drone: A1/A2 (55/110 Hz) with slow amplitude breathing
    for f, a in ((55.0, 0.5), (110.0, 0.32), (164.8, 0.14)):
        lfo = 0.85 + 0.15 * np.sin(2 * np.pi * (1 / 12.0) * t + f)
        x += (a * lfo) * np.sin(2 * np.pi * f * t + 0.3 * f).astype(np.float32)

    # Slow pad chords (A minor → F → C → G), 12s each: soft saw via harmonic sum
    chords = [
        (220.0, 261.6, 329.6),   # Am
        (174.6, 220.0, 261.6),   # F
        (261.6, 329.6, 392.0),   # C
        (196.0, 246.9, 293.7),   # G
    ]
    seg = 12.0
    for ci, chord in enumerate(chords):
        start = int(ci * seg * SR)
        end = min(n, int((ci + 1) * seg * SR))
        if start >= n:
            break
        seg_t = np.arange(end - start) / SR
        pad = np.zeros(end - start, dtype=np.float32)
        for f in chord:
            for h, ha in ((1, 1.0), (2, 0.28), (3, 0.12)):
                pad += ha * np.sin(2 * np.pi * f * h * seg_t).astype(np.float32)
        # fade pad in/out within its segment
        e = env(end - start, 2.5, 3.5, curve=1.6)
        x[start:end] += 0.10 * pad * e

    # Soft heartbeat pulse every 2s (tension)
    pulse_period = 2.0
    ph = np.mod(t, pulse_period)
    pulse = np.exp(-ph * 9.0).astype(np.float32) * np.sin(2 * np.pi * 58 * t).astype(np.float32)
    x += 0.18 * pulse

    # gentle global breathing so it never feels static
    x *= (0.9 + 0.1 * np.sin(2 * np.pi * t / 30.0)).astype(np.float32)

    # fade start/end for clean loop points
    fade = int(1.5 * SR)
    x[:fade] *= np.linspace(0, 1, fade, dtype=np.float32)
    x[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)

    return x / (np.max(np.abs(x)) + 1e-9) * 0.7


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    sfx_dir = args.out / "sfx"
    sfx_dir.mkdir(parents=True, exist_ok=True)

    files = {
        sfx_dir / "whoosh.wav": whoosh(),
        sfx_dir / "boom.wav": boom(),
        sfx_dir / "shimmer.wav": shimmer(),
        sfx_dir / "rumble.wav": rumble(),
        args.out / "bgm.wav": bgm(),
    }
    for path, data in files.items():
        sf.write(str(path), data, SR)
        print(f"wrote {path}  ({len(data) / SR:.1f}s)")


if __name__ == "__main__":
    main()
