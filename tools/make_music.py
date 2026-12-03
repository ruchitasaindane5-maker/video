#!/usr/bin/env python3
"""
Procedural ambient music bed for Unsolved Mysteries of India.

Synthesizes a warm tanpura-like drone (sa-pa-sa with slow jawari shimmer),
soft sub pulse, airy water-like noise swells, and a sparse high bell motif —
deterministic, royalty-free, no downloads. Writes a seamless-ish stereo loop
at 44.1 kHz.

Usage:
    python tools/make_music.py --out audio/music/tanpura-drone.wav --seconds 45
    python tools/make_music.py --out audio/music/water-ambience.wav --seconds 45 --variant water
    python tools/make_music.py --out audio/music/cavern-bed.wav --seconds 45 --variant cavern
"""

import argparse
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 44100


def _smooth_lowpass(x, cutoff, sr=SR, roll=0.6):
    """Zero-phase FFT lowpass with a raised-cosine rolloff (offline bed only)."""
    n = len(x)
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / sr)
    lo, hi = cutoff * (1 - roll), cutoff
    g = np.ones_like(f)
    g[f >= hi] = 0.0
    sel = (f > lo) & (f < hi)
    g[sel] = 0.5 * (1 + np.cos(np.pi * (f[sel] - lo) / (hi - lo)))
    return np.fft.irfft(spec * g, n)


def karplus_string(freq, dur, sr=SR, decay=0.996, brightness=0.5, seed=0):
    """Plucked-string (Karplus-Strong) for tanpura jivari shimmer.

    Vectorised PER PERIOD: the old per-sample Python loop re-filtered the delay
    line every sample and produced a broadband click storm (~800 jumps/sec),
    which is the harsh "kirrrrr" heard under the narration.
    """
    n = int(dur * sr)
    period = max(2, int(round(sr / freq)))
    rng = np.random.default_rng(seed)
    buf = rng.uniform(-1, 1, period).astype(np.float64)
    buf = np.convolve(buf, np.ones(3) / 3, mode="same")
    cycles = (n + period - 1) // period + 1
    out = np.empty(cycles * period, dtype=np.float64)
    b = buf
    for c in range(cycles):
        out[c * period:(c + 1) * period] = b
        # one-pole averaging filter over the delay line, per period
        nb = decay * ((1 - brightness) * b + brightness * np.roll(b, -1))
        b = np.clip(nb, -1.5, 1.5)
    out = out[:n]
    out = _smooth_lowpass(out, 1200.0, sr)   # no fizzy harmonics
    m = np.max(np.abs(out)) or 1.0
    return (out / m).astype(np.float32)


def cavern(seconds, root=82.0):
    """Dark stone-temple bed: minor drone, deep sub pulse, distant stone booms."""
    n = int(seconds * SR)
    t = np.arange(n, dtype=np.float64) / SR
    out = np.zeros(n, dtype=np.float64)
    # low minor cluster (root, minor third, fifth, minor seventh, octave)
    for k, r in enumerate([1.0, 1.189, 1.498, 1.782, 2.0, 3.0]):
        f = root * r
        amp = 0.26 / (1 + k * 0.55)
        vib = 1.0 + 0.0022 * np.sin(2 * np.pi * (0.045 + 0.02 * k) * t + k * 1.7)
        ph = 2 * np.pi * f * np.cumsum(vib) / SR
        out += amp * np.sin(ph) + amp * 0.18 * np.sin(ph * 2.004 + 0.5)
    # heartbeat sub pulse (slow, ominous)
    pulse = np.clip(np.sin(2 * np.pi * 0.42 * t), 0, 1) ** 6
    out += 0.16 * np.sin(2 * np.pi * root * 0.5 * t) * pulse
    # distant stone booms with long tails, every ~7.5s
    pos, step = 3.0, 0
    while pos < seconds - 1:
        dur = min(6.0, seconds - pos)
        tt = np.arange(int(dur * SR)) / SR
        boom = (np.sin(2 * np.pi * (root * 0.62) * tt) * np.exp(-tt * 0.9)
                + 0.4 * np.sin(2 * np.pi * (root * 1.1) * tt) * np.exp(-tt * 2.2))
        boom *= 0.22 if step % 2 == 0 else 0.13
        i0 = int(pos * SR); i1 = min(n, i0 + len(boom))
        out[i0:i1] += boom[: i1 - i0]
        pos += 7.5 if step % 2 == 0 else 4.0
        step += 1
    # airy cave noise, slow swells
    rng = np.random.default_rng(11)
    noise = rng.standard_normal(n)
    lp = np.zeros(n); a = 0.006; acc = 0.0
    for i in range(n):
        acc += a * (noise[i] - acc); lp[i] = acc
    out += lp * 26.0 * (0.45 + 0.55 * np.sin(2 * np.pi * 0.031 * t + 0.8) ** 2)
    fade = int(2.0 * SR)
    out[:fade] *= np.linspace(0, 1, fade)
    out[-fade:] *= np.linspace(1, 0, fade)
    out = _smooth_lowpass(out, 1200.0, SR)   # deep cave only — no hiss, no whistle
    out = np.tanh(out * 1.15) * 0.8
    delay = int(0.017 * SR)
    right = np.roll(out, delay); right[:delay] = 0
    return np.stack([out, right * 0.97], axis=1).astype(np.float32)


def drone(seconds, root=110.0, variant="tanpura"):
    if variant == "cavern":
        return cavern(seconds, root if root != 110.0 else 82.0)
    n = int(seconds * SR)
    t = np.arange(n, dtype=np.float64) / SR
    out = np.zeros(n, dtype=np.float64)

    # Sa-Pa-Sa tanpura bed: root, fifth, octave with slow beating
    ratios = [1.0, 1.5, 2.0, 3.0]
    for k, r in enumerate(ratios):
        f = root * r
        amp = 0.30 / (1 + k * 0.7)
        vibr = 1.0 + 0.0016 * np.sin(2 * np.pi * (0.07 + 0.03 * k) * t + k)
        phase = 2 * np.pi * f * np.cumsum(vibr) / SR
        out += amp * np.sin(phase)
        out += amp * 0.22 * np.sin(phase * 2.01 + 0.4)

    # slow jivari: retrigger soft pluck every ~2.4s, alternating strings
    pluck_every = 2.4
    pos = 0.0
    step = 0
    while pos < seconds:
        f = root * [1.0, 1.5, 2.0, 1.5][step % 4]
        dur = min(pluck_every * 1.1, seconds - pos)
        if dur > 0.2:
            s = karplus_string(f, dur, decay=0.9965, brightness=0.42, seed=step + 7)
            # gentle envelope, long release
            env = np.minimum(1.0, np.arange(len(s)) / (0.06 * SR))
            rel = np.minimum(1.0, (len(s) - np.arange(len(s))) / (0.8 * SR))
            s = s * env * rel * 0.20
            i0 = int(pos * SR)
            i1 = min(n, i0 + len(s))
            out[i0:i1] += s[: i1 - i0]
        pos += pluck_every
        step += 1

    # airy breath / water swell (filtered noise, slow LFO)
    rng = np.random.default_rng(3)
    noise = rng.standard_normal(n).astype(np.float64)
    # one-pole lowpass then highpass-ish difference for "air"
    lp = np.zeros(n)
    a = 0.015
    acc = 0.0
    for i in range(n):
        acc += a * (noise[i] - acc)
        lp[i] = acc
    air = np.diff(lp, prepend=lp[0]) * 18.0
    lfo = 0.5 + 0.5 * np.sin(2 * np.pi * 0.05 * t + 1.2)
    out += air * (0.30 + 0.70 * lfo) * 0.6

    # sparse high bell motif (D5-ish over root), every ~9.6s, long tail
    bell_every = 9.6
    pos = 4.0
    bstep = 0
    while pos < seconds - 2:
        f = root * 4 * [1.0, 1.125, 1.333, 1.5][bstep % 4]  # gentle raga-flavoured intervals
        dur = min(4.5, seconds - pos)
        tt = np.arange(int(dur * SR)) / SR
        bell = (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.01 * tt)) * np.exp(-tt * 1.25)
        bell *= 0.05
        i0 = int(pos * SR)
        i1 = min(n, i0 + len(bell))
        out[i0:i1] += bell[: i1 - i0]
        pos += bell_every
        bstep += 1

    # gentle fade in/out, soft clip, stereo width
    fade = int(1.6 * SR)
    out[:fade] *= np.linspace(0, 1, fade)
    out[-fade:] *= np.linspace(1, 0, fade)
    out = _smooth_lowpass(out, 1500.0, SR)   # keep the bed under the voice
    out = np.tanh(out * 1.1) * 0.72
    # slight stereo spread from delayed right channel (Haas)
    delay = int(0.013 * SR)
    right = np.roll(out, delay)
    right[:delay] = 0
    stereo = np.stack([out, right * 0.98], axis=1).astype(np.float32)
    return stereo


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--seconds", type=float, default=45.0)
    ap.add_argument("--root", type=float, default=110.0, help="Sa frequency (Hz). 110=A2")
    ap.add_argument("--variant", default="tanpura")
    args = ap.parse_args()

    audio = drone(args.seconds, root=args.root, variant=args.variant)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(args.out), audio, SR)
    print(f"Wrote {args.out}  ({args.seconds:.1f}s stereo @ {SR} Hz)")


if __name__ == "__main__":
    main()
