# Mahabharat Episode 7 — production and QA notes

Episode 7 follows the [playlist-wide creative standard](../playlist/mahabharat/CREATIVE-GUIDELINES.md): a Hindi Short and Full with a story, moving shots, Devanagari captions, and the user's selected voices. The audio preview is `audio/preview/mahabharat-ep7-voices.wav`.

## Story and sources

- In Kisari Mohan Ganguli's *Adi Parva*, [Section CXXXIV](https://www.swaveda.com/texts/mahabharata/1134/) describes Arjuna's night practice, Ekalavya's story, and the setup of Drona's artificial-bird test. [Section CXXXV](https://www.swaveda.com/texts/mahabharata/1135/) describes Arjuna seeing the bird's **head**, shooting on command, Drona's embrace, the river rescue, and the warning about Brahmashira. This is a concise retelling, and versions differ. The target is artificial; this version does **not** claim Arjuna said he saw the bird's eye.
- Ekalavya's story comes before the bird test in this account. Both endings therefore introduce Episode 8 as an **earlier** story from the same training period, not an event that followed the test. The forest and bow in the teaser are symbolic; they do not depict Ekalavya himself.
- Drona's Hindi question is an **invented dramatic line**, not a verbatim quotation. Yudhishthira's reply is summarized rather than quoted. The AI-generated stills, their simple carved-bird design, and the non-graphic river image are dramatic interpretations, not historical photographs or literal reconstructions of every action.

## Audio and captions

- The user's selected Arena narrator (`voice-10`) is used for both videos and the selected dialogue voice (`voice-11`) for Drona. The Full uses a short, complete night-practice passage reused from Episode 6 to connect the stories: `group-02-recap.wav` is 7.85–17.50 seconds of `audio/mahabharat-ep6-full/group-05.wav`. The original and the 0.94× paced version are both saved.
- For fidelity to the selected translation's list of what Yudhishthira saw, a word was removed from Full `group-03.wav` at a quiet boundary using a 40 ms crossfade. The original, edited and 0.94× paced edited clips are preserved. The saved voice script and captions match the edited clip.
- Full narration and dialogue are gently slowed with FFmpeg `atempo=0.94`. Drona's generated line was unusually quiet, so `drona-dialogue-paced-gain.wav` was gain-matched by 5.5× before the final render; its peak remained below full scale. The original line and ungained paced copy are retained. The Short uses its original-speed narration. The clean tanpura bed is mixed at 0.14.
- Captions are **proportional estimates, not word-level forced alignment**. The saved scene configs include the final cues, transcripts, image paths and audio order. They use 22 Short and 42 Full cues; exact word timing and pronunciation can still merit human review.

## Final checks

| Version | Duration | Dimensions | Moving shots | Integrated loudness | True peak |
|---|---:|---:|---:|---:|---:|
| Short | 47.36 s | 1080×1920 | 11 | −16.4 LUFS | −1.4 dBTP |
| Full | 123.64 s | 1920×1080 | 25 | −16.5 LUFS | −1.3 dBTP |

- Both final MP4s decoded completely with FFmpeg's strict error mode. No black interval of at least 0.06 seconds was detected; all 10 Short and 24 Full interior picture changes were detected. Interior transitions are cuts.
- Every shot is configured for smooth oscillating zoom and gentle drift. Frame registration in the first shot measured zoom-in then zoom-out: approximately 1.102× then 0.899× in the Short, and 1.107× then 0.899× in the Full. Shot and caption contact sheets were visually reviewed, including the extinguished lamp and the Drona dialogue.
- Every source speech clip, including the adjusted Drona line, matched the final mix approximately **5 ms after its picture/caption timeline**. Raw and mastered video-stream hashes matched. No decoded 48 kHz sample reached full scale.
- Full scene starts were measured at approximately 0.02, 20.45, 31.40, 49.62, 73.00 and 92.87 seconds; the forest-teaser shot starts at 113.40 seconds. The English upload pack rounds these down for chapters.
- These checks do not replace subjective listening for pronunciation or unwanted noise. All **10** caption, motion and audio-timing tests passed with `.venv/bin/python -m unittest discover -s tests -v`.

## Rebuild

The scene files already contain estimated captions and reference the edited, paced and gain-matched Full clips. They also reference earlier-episode artwork for continuity. Reuse the saved cues rather than overwriting them:

```bash
mkdir -p .arena
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep7/short-cinematic/scenes.json \
  --out .arena/mahabharat-ep7-short-raw.mp4
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep7/full-cinematic/scenes.json \
  --out .arena/mahabharat-ep7-full-raw.mp4
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep7-short-raw.mp4 \
  audio/mahabharat-ep7-short/master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep7/arjuna-short.mp4 --music 0.14
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep7-full-raw.mp4 \
  audio/mahabharat-ep7-full/master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep7/arjuna-full.mp4 --music 0.14 --loudness -16
```

This is a headless Brag-inspired composition workflow, not the original Brag CLI. Arena voices are not OmniVoice or VoiceStudio. English upload copy and measured chapters are in `docs/mahabharat-ep7-upload-pack.md`.
