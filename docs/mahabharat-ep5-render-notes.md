# Mahabharat Episode 5 — production and QA notes

This episode follows `playlist/mahabharat/CREATIVE-GUIDELINES.md`, including the requested new duration targets: 40–50 seconds for Shorts and 2:00–2:30 for Full episodes. The extra time adds an ending in the Short and a chronology/forest transition in the Full, rather than padding with silence.

## Story and creative choices

- Hindi narration continues with the user's selected narrator (`voice-10`); Vyasa uses the selected dialogue voice (`voice-11`). `audio/preview/mahabharat-ep5-voices.wav` previews both voices. Vyasa's line is **invented for this dramatization**, not a verbatim scriptural quotation.
- These are concise retellings of an epic; versions differ. Gandhari has a hundred sons and a daughter, Dushala. Dhritarashtra's son Yuyutsu has another mother and is not counted among Gandhari's hundred sons. Kunti's earlier son Karna is not called a Pandava here; his story is planned separately. The five Pandavas are recognized as Pandu's sons; the epic also describes their divine parentage through the invoked deities.
- In Ganguli's *Adi Parva*, Section CXV, Yudhishthira is the eldest of these princes and Bhima and Duryodhana share a birthday [1](https://www.swaveda.com/texts/mahabharata/1115/). Dushala's birth is described in Section CXVI [2](https://sacred-texts.com/hin/m01/m01117.htm). For Pandu's curse, the mantra and the five sons, see the Ganguli synopsis [3](https://en.wikisource.org/wiki/The_Mahabharata/Book_1:_Adi_Parva/Section_95) and [Britannica's account](https://www.britannica.com/topic/Pandavas).
- The images are AI-generated dramatic interpretations, not historical photographs or full character animation. Covered vessels, and the children shown playing at the palace, are symbolic rather than a literal count of the entire family. Some shots reuse or reframe Episode 1, Episode 4 and Episode 5 artwork. The Short's arrival shot was corrected to show Kunti with five sons.
- Both versions have Hindi captions generated proportionally to each clip's duration, **not forced alignment**. The saved Short configuration uses a slightly different caption width for its final scene; do not regenerate captions blindly if reproducing this exact edit.

## Final checks

| Version | Duration | Dimensions | Moving shots | Integrated loudness | True peak |
|---|---:|---:|---:|---:|---:|
| Short | 47.22 s | 1080×1920 | 10 | −16.4 LUFS | −1.3 dBTP |
| Full | 136.99 s | 1920×1080 | 26 | −16.7 LUFS | −1.3 dBTP |

- Both final MP4s decoded completely under FFmpeg's strict error mode. A black-frame check found no intervals of at least 0.06 seconds. The nine and 25 interior shot changes were detected in the Short and Full, respectively; their transitions are cuts, not repeated fades to black.
- Every shot is configured for smooth oscillating zoom with gentle drift. Frame registration on each first shot measured zoom-in followed by zoom-out: approximately 1.105× then 0.905× in the Short, and 1.108× then 0.908× in the Full. Shot and caption contact sheets were visually reviewed, including the final Short captions and the Vyasa dialogue.
- An initial audio check revealed accumulated timing drift from overlapping AAC timestamps at scene joins. `tools/master_render_audio.py` now reconciles the timestamps when extracting the scene-timed master. After remastering, each speech clip, including Vyasa's dialogue and the added lines, matched the final mix at approximately **5 ms after its picture/caption timeline**. A new regression test covers the concatenation issue. The raw-render and mastered video stream hashes match.
- No decoded 48 kHz sample reached full scale. Loudness, correlation and peak checks are technical checks; they do not replace subjective listening for unwanted noise or pronunciation problems. Captions remain estimated rather than word-aligned.
- All **10** caption, motion and audio-timing tests passed with `.venv/bin/python -m unittest discover -s tests -v`.

## Rebuild

The scene files contain the final captions and audio order. These commands reuse the saved configs instead of overwriting their caption cues:

```bash
mkdir -p .arena
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep5/short-cinematic/scenes.json \
  --out .arena/mahabharat-ep5-short-raw.mp4
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep5/full-cinematic/scenes.json \
  --out .arena/mahabharat-ep5-full-raw.mp4
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep5-short-raw.mp4 \
  audio/mahabharat-ep5-short/master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep5/kauravas-pandavas-short.mp4 --music 0.14
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep5-full-raw.mp4 \
  audio/mahabharat-ep5-full/master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep5/kauravas-pandavas-full.mp4 --music 0.14 --loudness -16
```

The repository uses a headless Brag-inspired workflow, not the original Brag CLI. Speech was generated with Arena voices, not OmniVoice or VoiceStudio. English upload copy and measured chapters are in `docs/mahabharat-ep5-upload-pack.md`.
