# Mahabharat Episode 8 — production and QA notes

Episode 8, **Ekalavya: The Forgotten Archer**, follows the [playlist-wide creative standard](../playlist/mahabharat/CREATIVE-GUIDELINES.md): a Hindi Short and Full with moving cinematic shots, Devanagari captions and the user's selected voices. The voice preview is `audio/preview/mahabharat-ep8-voices.wav`.

## Story and sources

- This retelling follows Kisari Mohan Ganguli's translation of [Adi Parva, Section CXXXIV](https://www.swaveda.com/texts/mahabharata/1134/). In that account, Drona refuses the Nishada prince Ekalavya, who makes a clay image of Drona and practises before it. The translation connects the refusal to his being Nishada and the possibility that he might surpass Drona's high-born pupils; it describes the later demand as cruel. After Arjuna recalls Drona's promise, Drona asks for Ekalavya's **right thumb**. Ekalavya gives it and subsequently shoots with his remaining fingers, but less swiftly. The account places these events before the bird test.
- Other versions and interpretations differ. For comparison, an [independent researcher's discussion](https://www.amrita.edu/dronas-disciple/) cites the Kumbakonam edition and offers a different reading of Drona's decision; its interpretation is not presented here as an established motive. The episode invites reflection on devotion and unequal access to knowledge without claiming a single interpretation is universal.
- Drona's spoken Hindi line in the Full is **invented dramatic dialogue**, not a verbatim scripture quotation. AI-generated images are dramatic interpretations. The dog is shown only before the arrow incident; the incident is narrated without showing injury. The thumb episode is non-graphic, and later shots avoid showing an intact right hand. The river at the end is symbolic: Episode 9's teaser returns **further back** to Karna's birth.

## Audio and captions

- The selected Arena narrator (`voice-10`) reads both videos; the selected dialogue voice (`voice-11`) plays Drona in the Full. Original generated clips and paced clips are preserved. FFmpeg `atempo=0.97` was used for the Short narration and `atempo=0.94` for the Full narration and dialogue. The tanpura bed `audio/music/tanpura-drone.wav` is mixed at 0.14.
- Captions are **proportional estimates, not word-level forced alignment**. The scene configs contain 19 Short and 43 Full cues, the matching script transcripts, audio order and image paths. An offline Hindi speech recognizer was used as an approximate audit, but it misrecognizes some names and common words; it does not establish exact timing or pronunciation. Human review remains advisable.
- Episode 8 artwork includes original AI-generated stills and reframes, with selected Episode 5–7 imagery reused for continuity. Shot changes are cuts; motion is produced from still images rather than full character animation.

## Final checks

| Version | Duration | Dimensions | Moving shots | Integrated loudness | True peak |
|---|---:|---:|---:|---:|---:|
| Short | 43.06 s | 1080×1920 | 10 | −16.2 LUFS | −1.3 dBTP |
| Full | 129.67 s | 1920×1080 | 28 | −16.3 LUFS | −1.4 dBTP |

- Both final MP4s passed strict complete FFmpeg video/audio decoding. Their display aspect ratios are 9:16 and 16:9 with square pixels. No black interval of at least 0.06 seconds was detected; all 9 Short and 27 Full interior shot changes were detected.
- All shots are configured for continuous oscillating zoom and gentle drift. Frame registration in the first shot measured zoom-in then zoom-out: approximately 1.104× then 0.920× for the Short and 1.102× then 0.891× for the Full. Shot contact sheets and representative full-resolution caption frames were reviewed.
- Two-second windows near the start, middle and end of every source narration and dialogue clip matched the final mix approximately **4.7–5.0 ms after the picture/caption timeline**. Across the nine Short and 18 Full windows, correlation ranged from 0.882–0.932 and 0.760–0.928 respectively. The raw and mastered video-stream hashes matched. No decoded 48 kHz sample reached full scale. At the six scene joins, maximum adjacent-sample steps within 100 ms on either side were 0.0024–0.0032 of full scale.
- Measured Full scene starts are approximately 0.02, 18.91, 47.29, 70.86 and 98.65 seconds. The final reflective shot starts at 119.35 seconds, the next-episode spoken lead-in begins approximately 123.8 seconds in, and the symbolic river shot starts at 124.52 seconds. The English upload pack combines the question and teaser into a final chapter starting at 1:59, so that even the last chapter is at least 10 seconds.
- These automated and visual checks do **not** replace subjective listening for pronunciation, mix and unwanted noise. All **10** caption, motion and audio-timing tests passed with `.venv/bin/python -m unittest discover -s tests -v`.

## Rebuild

The saved scene files already contain the estimated captions and reference the paced clips and some prior-episode artwork. Reuse the saved cues rather than overwriting them:

```bash
mkdir -p .arena
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep8/short-cinematic/scenes.json \
  --out .arena/mahabharat-ep8-short-raw.mp4
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep8/full-cinematic/scenes.json \
  --out .arena/mahabharat-ep8-full-raw.mp4
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep8-short-raw.mp4 \
  audio/mahabharat-ep8-short/master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep8/ekalavya-short.mp4 --music 0.14
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep8-full-raw.mp4 \
  audio/mahabharat-ep8-full/master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep8/ekalavya-full.mp4 --music 0.14 --loudness -16
```

This is a headless Brag-inspired composition workflow, not the original Brag CLI. Arena voices are not OmniVoice or VoiceStudio. English upload copy and chapters are in `docs/mahabharat-ep8-upload-pack.md`.
