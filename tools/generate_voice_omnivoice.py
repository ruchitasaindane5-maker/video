#!/usr/bin/env python3
"""
Multi-voice Hinglish storytelling generator powered by OmniVoice
(https://github.com/k2-fsa/OmniVoice).

Reads a plain-text voice script with [SPEAKER] tags, synthesises each
line with that speaker's voice-design `instruct` or (with --ref-audio)
one consistent cloned reference voice, and writes one WAV per line plus
one concatenated full-track WAV.

Usage:
    python tools/generate_voice_omnivoice.py \
        --script playlist/short/voice-script.txt \
        --out audio/short

VoiceStudio alternative (GUI):
    1. Install VoiceStudio (https://github.com/debpalash/voicestudio)
    2. Open it, import playlist/<ep>/voice-script.txt
    3. Assign each [SPEAKER] tag to a voice-design preset (table below)
    4. Narrate → Export → save to audio/<ep>/

Speaker -> OmniVoice instruct (voice design):
    NARRATOR  : male, middle-aged, low pitch, warm, Indian accent
    HARISENA  : male, elderly, low pitch, deep, regal, Indian accent
    HISTORIAN : female, middle-aged, clear, articulate, Indian accent

    --- Mahabharat storytelling cast (multi-voice) ---
    SHANTANU  : male, elderly, deep, calm, regal, slow, Indian accent, king
    GANGA     : female, young, soft, melodic, gentle, Indian accent, goddess
    BHISHMA   : male, elderly, deep, solemn, slow, Indian accent, sage-like
    KRISHNA   : male, young, calm, divine, warm, measured, Indian accent
    DRAUPADI  : female, young, strong, emotional, clear, Indian accent
    ARJUNA    : male, young, brave, energetic, Indian accent, warrior
    KARNA     : male, middle-aged, deep, tragic, slow, Indian accent
    YUDHISTHIRA: male, middle-aged, calm, righteous, slow, Indian accent
    BHIMA     : male, middle-aged, loud, powerful, energetic, Indian accent
    VIDURA    : male, elderly, wise, measured, slow, Indian accent
    GANDHARI  : female, elderly, sorrowful, soft, Indian accent

NOTE: First run downloads the k2-fsa/OmniVoice weights from the
Hugging Face Hub (~several GB). If your network blocks huggingface.co,
run this on a machine with Hub access, or use VoiceStudio (which also
uses OmniVoice under the hood).
"""

import argparse
import re
import sys
from pathlib import Path

SPEAKER_INSTRUCTS = {
    "NARRATOR":  "male, middle-aged, low pitch, warm, gentle, Indian accent, storytelling",
    "HARISENA":  "male, elderly, low pitch, deep, regal, slow, Indian accent, ancient orator",
    "HISTORIAN": "female, middle-aged, clear, articulate, measured, Indian accent, historian",
    # --- Mahabharat multi-voice storytelling cast ---
    "SHANTANU":  "male, elderly, deep, calm, regal, slow, Indian accent, king",
    "GANGA":     "female, young, soft, melodic, gentle, Indian accent, goddess",
    "BHISHMA":   "male, elderly, deep, solemn, slow, Indian accent, sage-like",
    "KRISHNA":   "male, young, calm, divine, warm, measured, Indian accent",
    "DRAUPADI":  "female, young, strong, emotional, clear, Indian accent",
    "ARJUNA":    "male, young, brave, energetic, Indian accent, warrior",
    "KARNA":     "male, middle-aged, deep, tragic, slow, Indian accent",
    "YUDHISTHIRA": "male, middle-aged, calm, righteous, slow, Indian accent",
    "BHIMA":     "male, middle-aged, loud, powerful, energetic, Indian accent",
    "VIDURA":    "male, elderly, wise, measured, slow, Indian accent",
    "GANDHARI":  "female, elderly, sorrowful, soft, Indian accent",
}
DEFAULT_INSTRUCT = "male, middle-aged, warm, Indian accent"
SR_FALLBACK = 24000


def parse_script(path: Path):
    """Yield (speaker, text) for each [TAG] line."""
    pattern = re.compile(r"^\[([A-Z_]+)\]\s*(.+)$")
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        m = pattern.match(line)
        if m:
            yield m.group(1), m.group(2).strip()
        else:  # un-tagged line -> narrator
            yield "NARRATOR", line


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--script", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--language", default="Hindi", help="OmniVoice language name/code (default: Hindi)")
    ap.add_argument("--model", default="k2-fsa/OmniVoice")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--ref-audio", type=Path, help="Optional reference WAV for zero-shot voice cloning")
    ap.add_argument("--ref-text", help="Exact transcript of --ref-audio; omit only to use OmniVoice ASR")
    args = ap.parse_args()

    if not args.script.exists():
        sys.exit(f"Script not found: {args.script}")
    if args.ref_audio and not args.ref_audio.exists():
        sys.exit(f"Reference audio not found: {args.ref_audio}")
    if args.ref_text and not args.ref_audio:
        sys.exit("--ref-text requires --ref-audio")

    try:
        import soundfile as sf
        from omnivoice import OmniVoice
    except ImportError as e:
        sys.exit(f"Missing dependency: {e}\nRun: pip install omnivoice torch torchaudio soundfile")

    lines = list(parse_script(args.script))
    print(f"Parsed {len(lines)} lines from {args.script}")

    args.out.mkdir(parents=True, exist_ok=True)

    print(f"Loading {args.model} (first run downloads weights from Hugging Face Hub)...")
    model = OmniVoice.from_pretrained(args.model)
    sr = getattr(model, "sampling_rate", SR_FALLBACK)
    print(f"Model ready. Sampling rate: {sr} Hz")

    wavs = []
    manifest = []
    for i, (speaker, text) in enumerate(lines, 1):
        print(f"[{i:02d}] {speaker}: {text[:60]}{'...' if len(text) > 60 else ''}")
        generation_args = {
            "text": text,
            "language": args.language,
            "speed": args.speed,
        }
        if args.ref_audio:
            # Clone a reference voice identically across all script lines.
            generation_args["ref_audio"] = str(args.ref_audio)
            if args.ref_text:
                generation_args["ref_text"] = args.ref_text
        else:
            generation_args["instruct"] = SPEAKER_INSTRUCTS.get(speaker, DEFAULT_INSTRUCT)
        audio = model.generate(**generation_args)[0]
        out_path = args.out / f"{i:02d}-{speaker.lower()}.wav"
        sf.write(str(out_path), audio, sr)
        wavs.append(audio)
        manifest.append((i, speaker, out_path.name, len(audio) / sr))

    # Concatenated master track with 400ms pauses between lines
    import numpy as np
    pause = np.zeros(int(0.4 * sr), dtype=np.float32)
    master = np.concatenate([x for w in wavs for x in (w.astype(np.float32), pause)])
    master_path = args.out / "master.wav"
    sf.write(str(master_path), master, sr)

    print("\nWrote:")
    for i, speaker, name, dur in manifest:
        print(f"  {name:32s} {speaker:10s} {dur:6.1f}s")
    print(f"  {'master.wav':32s} {'ALL':10s} {len(master)/sr:6.1f}s")


if __name__ == "__main__":
    main()
