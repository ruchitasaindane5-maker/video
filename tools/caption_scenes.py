#!/usr/bin/env python3
"""Generate approximate, scene-local Hindi caption cues from clip transcripts.

This does not perform forced alignment: each clip is split at word/sentence
boundaries and cue times are estimated proportionally to the amount of text.
The audio clips and their 0.4 second gaps use the same timing convention as
make_video.load_scene_audio. Review the cues when timing must be exact.

    python tools/caption_scenes.py playlist/mahabharat/ep1/full-cinematic/scenes.json
"""
import argparse
import json
import math
from pathlib import Path

import soundfile as sf


def chunks(text: str, limit: int) -> list[str]:
    """Wrap on words, also ending a reasonably long cue at a sentence break."""
    if limit < 8:
        raise ValueError("caption width is too small")
    result, current = [], []
    for word in text.split():
        proposed = " ".join([*current, word])
        if current and len(proposed) > limit:
            result.append(" ".join(current))
            current = []
        current.append(word)
        candidate = " ".join(current)
        if word.endswith(("।", "!", "?")) and len(candidate) >= limit * 0.55:
            result.append(candidate)
            current = []
    if current:
        result.append(" ".join(current))
    # Avoid flashing a single short word at the end of a clip. First allow a
    # slightly wider preceding cue; otherwise move a few whole words across.
    if len(result) > 1 and len(result[-1]) < limit * 0.35:
        if len(result[-2]) + 1 + len(result[-1]) <= limit + 8:
            result[-2:] = [result[-2] + " " + result[-1]]
        else:
            previous = result[-2].split()
            last = result[-1].split()
            while len(" ".join(last)) < limit * 0.4 and len(previous) > 1:
                last.insert(0, previous.pop())
            result[-2:] = [" ".join(previous), " ".join(last)]
    return result


def cue_weight(text: str) -> int:
    # Combining marks in Devanagari are intentionally counted: this is only an
    # approximation of time, not a phoneme/word alignment model.
    return max(1, sum(not c.isspace() and c not in "।!?.,…—\"“”" for c in text))


def scene_cues(scene: dict, limit: int, sample_rate: int = 44100) -> list[dict]:
    audio = scene["audio"]
    transcripts = scene["transcript"]
    speakers = scene.get("speakers", [""] * len(audio))
    if not (len(audio) == len(transcripts) == len(speakers)):
        raise ValueError("audio, transcript, and speakers must have equal lengths")
    cues = []
    offset = 0.0
    for filename, text, speaker in zip(audio, transcripts, speakers):
        info = sf.info(filename)
        # scipy.resample_poly, used by load_scene_audio, returns ceil(n * up/down).
        duration = math.ceil(info.frames * sample_rate / info.samplerate) / sample_rate
        parts = chunks(text, limit)
        if not parts:
            raise ValueError(f"empty transcript for {filename}")
        weights = [cue_weight(p) for p in parts]
        consumed = 0
        total = sum(weights)
        for index, (part, weight) in enumerate(zip(parts, weights)):
            start = offset + duration * consumed / total
            consumed += weight
            end = offset + duration * consumed / total
            label = f"{speaker}: " if speaker and index == 0 else ""
            cues.append({"start": round(start, 3), "end": round(end, 3), "text": label + part})
        offset += duration + 0.4
    return cues


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("scenes", type=Path)
    ap.add_argument("--max-chars", type=int)
    args = ap.parse_args()
    config = json.loads(args.scenes.read_text(encoding="utf-8"))
    vertical = config["resolution"][1] > config["resolution"][0]
    limit = args.max_chars or (30 if vertical else 42)
    for scene in config["scenes"]:
        scene["captions"] = scene_cues(scene, limit)
    args.scenes.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Updated {len(config['scenes'])} scenes in {args.scenes}; cues are approximate.")


if __name__ == "__main__":
    main()
