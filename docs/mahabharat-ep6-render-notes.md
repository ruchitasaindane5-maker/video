# Mahabharat Episode 6 — production and QA notes

This episode follows `playlist/mahabharat/CREATIVE-GUIDELINES.md`: Hindi Short and Full versions, meaningful storytelling within the 40–50 second and 2:00–2:30 duration targets, and continuous camera motion with frequent shot changes.

## Story and creative choices

- The user's selected Arena narrator (`voice-10`) continues in both versions; Drona uses the selected dialogue voice (`voice-11`). The presented preview is `audio/preview/mahabharat-ep6-voices.wav`. Drona's spoken line is **invented for this dramatization**, not a verbatim quotation. Drupada's explanation is a narrative paraphrase.
- In Ganguli's *Adi Parva*, Section CXXXIII, Drona and Drupada's friendship and rupture, the family hardship, the well episode and Bhishma's recognition are recounted [1](https://www.swaveda.com/texts/mahabharata/1133/). Section CXXXIV describes Drona's instruction and the incident that prompts Arjuna's night practice [2](https://www.swaveda.com/texts/mahabharata/1134/). This is a concise retelling, and versions differ. Kripa had taught the princes before Drona; the episode does not call Drona their first or only teacher. The later bird-target test and Ekalavya's story are not depicted here.
- AI-generated stills are dramatic interpretations, not historical photographs or fully animated characters. A few children symbolically represent the larger group of princes; the reed-and-well scene illustrates the epic rather than attempting literal physical reconstruction. Some shots are reframings or reuse Episode 4 and 5 artwork. An oil-lamp detail was retouched to show it extinguished for the corresponding story beat.
- The Full narration and dialogue were gently slowed to 0.94× using FFmpeg's `atempo` for more natural pacing; both original and paced clips are preserved. The preview combines the Short narrator with the paced Drona dialogue. No extra speech or long empty padding was added.
- Devanagari captions were estimated proportionally from the clip transcripts, **not word-level forced alignment**. Saved scene configs include the final caption cues and audio order; different width limits were used on some scenes for legibility.

## Final checks

| Version | Duration | Dimensions | Moving shots | Integrated loudness | True peak |
|---|---:|---:|---:|---:|---:|
| Short | 45.82 s | 1080×1920 | 10 | −16.0 LUFS | −1.3 dBTP |
| Full | 129.05 s | 1920×1080 | 25 | −16.6 LUFS | −1.3 dBTP |

- Both final MP4s decoded completely under FFmpeg's strict error mode. A black-frame check found no intervals of at least 0.06 seconds. The nine and 24 interior picture changes were detected in the Short and Full, respectively; interior transitions are clean cuts.
- Every shot is configured for smooth in/out zoom with gentle drift. Frame registration on the first shot measured zoom-in then zoom-out: approximately 1.107× then 0.903× in the Short, and 1.105× then 0.906× in the Full. Shot and caption contact sheets were visually reviewed, including the final Drona dialogue and the extinguished lamp.
- Each source speech clip, including Drona's dialogue, matched the final mix approximately **5 ms after its picture/caption timeline**. The existing timestamp-aware master helper corrects AAC overlaps at scene joins; raw and mastered video-stream hashes match. No decoded 48 kHz sample reached full scale.
- These are technical checks, not a substitute for subjective listening for pronunciation or unwanted noise. Caption timing remains approximate. All **10** caption, motion and audio-timing tests passed with `.venv/bin/python -m unittest discover -s tests -v`.

## Rebuild

The saved scene files already contain captions and reference the paced Full clips. Reuse them rather than overwriting their cues:

```bash
mkdir -p .arena
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep6/short-cinematic/scenes.json \
  --out .arena/mahabharat-ep6-short-raw.mp4
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep6/full-cinematic/scenes.json \
  --out .arena/mahabharat-ep6-full-raw.mp4
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep6-short-raw.mp4 \
  audio/mahabharat-ep6-short/master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep6/dronacharya-short.mp4 --music 0.14
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep6-full-raw.mp4 \
  audio/mahabharat-ep6-full/master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep6/dronacharya-full.mp4 --music 0.14 --loudness -16
```

The repository uses a headless Brag-inspired composition workflow, not the original Brag CLI. Speech was generated with Arena voices, not OmniVoice or VoiceStudio. English upload copy and measured chapters are in `docs/mahabharat-ep6-upload-pack.md`.
