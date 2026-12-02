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
"""

import argparse
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 44100


def karplus_string(freq, dur, sr=SR, decay=0.996, brightness=0.5, seed=0):
    """Cheap plucked-string (Karplus-Strong) for tanpura jivari shimmer."""
    rng = np.random.default_rng(seed)
    n = int(dur * sr)
    period = max(2, int(round(sr / freq)))
    buf = rng.uniform(-1, 1, period).astype(np.float64)
    # lowpass the excitation a touch for warmth
    buf = np.convolve(buf, np.ones(3) / 3, mode="same")
    out = np.zeros(n, dtype=np.float64)
    idx = 0
    for i in range(n):
        out[i] = buf[idx]
        nxt = (idx + 1) % period
        buf[idx] = decay * ((1 - brightness) * buf[idx] + brightness * buf[nxt])
        idx = nxt
    # normalize
    m = np.max(np.abs(out)) or 1.0
    return (out / m).astype(np.float32)


def drone(seconds, root=110.0, variant="tanpura"):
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
