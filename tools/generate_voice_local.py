#!/usr/bin/env python3
"""
Offline multi-voice fallback TTS for the "Unsolved Mysteries of India" pack.

Uses the bundled espeak-ng library from `espeakng-loader` (no network, no API
keys). Three storytelling presets are created by voice/pitch/rate/formant
settings — NARRATOR (low, warm, slow), HISTORIAN (clear, measured), SAGE
(elderly, deep, slower). Output contract matches
`tools/generate_voice_omnivoice.py`: one WAV per [SPEAKER] line + master.wav.

This is a FALLBACK for headless environments. Production masters should be
re-generated with OmniVoice (see tools/README.md) or VoiceStudio, which sound
far more natural. The Arena TTS previews in audio/unsolved-ep1-*/ were made
with generate_speech; this tool fills gaps when that is unavailable.

Usage:
    python tools/generate_voice_local.py \
        --script playlist/unsolved-ep1/full/voice-script.txt \
        --out audio/unsolved-ep1-full
"""

import argparse
import ctypes
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

SR_TARGET = 44100

PRESETS = {
    "NARRATOR":  dict(voice="hi", pitch=38, rate=150, word_gap=6),
    "HISTORIAN": dict(voice="hi", pitch=55, rate=158, word_gap=5),
    "SAGE":      dict(voice="hi", pitch=26, rate=128, word_gap=10),
}
DEFAULT = PRESETS["NARRATOR"]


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
            yield "NARRATOR", line


class EspeakNG:
    def __init__(self, data_dir=None):
        import espeakng_loader
        self.lib = ctypes.CDLL(espeakng_loader.get_library_path())
        self.lib.espeak_Initialize.restype = ctypes.c_int
        self.lib.espeak_Initialize.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_char_p, ctypes.c_int]
        data = (data_dir or espeakng_loader.get_data_path()).encode()
        self.sr = self.lib.espeak_Initialize(2, 0, data, 0)  # AUDIO_OUTPUT_SYNCHRONOUS
        if self.sr <= 0:
            raise RuntimeError("espeak_Initialize failed")
        self.lib.espeak_SetVoiceByName.argtypes = [ctypes.c_char_p]
        self._chunks = []
        CB = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.POINTER(ctypes.c_short), ctypes.c_int, ctypes.c_void_p)
        self._cb = CB(self._on_audio)
        self.lib.espeak_SetSynthCallback(self._cb)
        self.lib.espeak_Synth.argtypes = [
            ctypes.c_char_p, ctypes.c_size_t, ctypes.c_uint, ctypes.c_int,
            ctypes.c_uint, ctypes.c_uint, ctypes.POINTER(ctypes.c_uint), ctypes.c_void_p,
        ]
        self.lib.espeak_SetParameter.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int]

    def _on_audio(self, wav, n, _user):
        if n > 0 and wav:
            self._chunks.append(np.ctypeslib.as_array(wav, shape=(n,)).copy())
        return 0

    def synth(self, text, voice="hi", pitch=40, rate=150, word_gap=6):
        ESPEAK_PARAM_RATE, ESPEAK_PARAM_PITCH, ESPEAK_PARAM_GAP = 1, 2, 4
        self.lib.espeak_SetVoiceByName(voice.encode())
        self.lib.espeak_SetParameter(ESPEAK_PARAM_RATE, rate, 0)
        self.lib.espeak_SetParameter(ESPEAK_PARAM_PITCH, pitch, 0)
        self.lib.espeak_SetParameter(ESPEAK_PARAM_GAP, word_gap, 0)
        self._chunks = []
        payload = text.encode("utf-8")
        self.lib.espeak_Synth(payload, len(payload) + 1, 0, 0, 0, 0, None, None)
        self.lib.espeak_Synchronize()
        if not self._chunks:
            return np.zeros(int(0.4 * self.sr), dtype=np.float32), self.sr
        audio = np.concatenate(self._chunks).astype(np.float32) / 32768.0
        return audio, self.sr


def resample(mono, sr_in, sr_out):
    if sr_in == sr_out:
        return mono.astype(np.float32)
    from math import gcd
    from scipy.signal import resample_poly
    g = gcd(sr_in, sr_out)
    return resample_poly(mono, sr_out // g, sr_in // g).astype(np.float32)


def post(audio, sr, gain=1.0):
    """Gentle cleanup: remove DC, normalize to ~-3 dBFS peak, tiny fades."""
    audio = audio - np.mean(audio)
    peak = float(np.max(np.abs(audio))) or 1.0
    audio = audio * (0.72 / peak) * gain
    fade = min(int(0.03 * sr), len(audio) // 2)
    if fade > 0:
        audio[:fade] *= np.linspace(0, 1, fade)
        audio[-fade:] *= np.linspace(1, 0, fade)
    return audio.astype(np.float32)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--script", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--master-name", default="master.wav")
    args = ap.parse_args()

    if not args.script.exists():
        sys.exit(f"Script not found: {args.script}")
    try:
        engine = EspeakNG()
    except ImportError:
        sys.exit("Missing dependency: pip install espeakng-loader soundfile numpy scipy")

    lines = list(parse_script(args.script))
    args.out.mkdir(parents=True, exist_ok=True)
    print(f"Parsed {len(lines)} lines; espeak-ng sr={engine.sr}")

    wavs, manifest = [], []
    for i, (speaker, text) in enumerate(lines, 1):
        preset = PRESETS.get(speaker, DEFAULT)
        audio, sr = engine.synth(text, **preset)
        audio = post(audio, sr)
        audio44 = resample(audio, sr, SR_TARGET)
        name = f"{i:02d}-{speaker.lower()}.wav"
        sf.write(str(args.out / name), audio44, SR_TARGET)
        wavs.append(audio44)
        manifest.append((name, speaker, len(audio44) / SR_TARGET))
        print(f"  [{i:02d}] {speaker:9s} {len(audio44)/SR_TARGET:5.1f}s  {text[:48]}")

    pause = np.zeros(int(0.45 * SR_TARGET), dtype=np.float32)
    master = np.concatenate([x for w in wavs for x in (w, pause)])
    sf.write(str(args.out / args.master_name), master, SR_TARGET)
    print(f"Wrote {args.out / args.master_name} ({len(master)/SR_TARGET:.1f}s)")
    print("NOTE: fallback TTS — re-generate with OmniVoice/VoiceStudio for production.")


if __name__ == "__main__":
    main()
