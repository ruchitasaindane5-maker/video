# Mahabharat Episode 9 — production and QA notes

Episode 9, **Karna: The Warrior Born With Divine Armour**, follows the [playlist-wide creative standard](../playlist/mahabharat/CREATIVE-GUIDELINES.md): Hindi Short and Full videos with moving cinematic shots, Devanagari captions and the user's selected voices. The voice preview is `audio/preview/mahabharat-ep9-voices.wav`.

## Story and sources

- Kisari Mohan Ganguli's translation of [Adi Parva CXI](https://www.swaveda.com/texts/mahabharata/1111/) describes Durvasa's mantra, Kunti summoning Surya, Karna's birth with natural armour and earrings, and his upbringing by Radha and her husband. In [Vana Parva CCCIV–CCCV](https://www.swaveda.com/texts/mahabharata/3304/), Kunti asks Surya to leave and he pressures her; the narration acknowledges her unwillingness without graphic detail or presenting the encounter as a romance. Retellings and translations differ.
- [Vana Parva CCCVI](https://www.swaveda.com/texts/mahabharata/3306/) describes Kunti's fear for her family, her prayer, and the infant in a wicker box. [CCCVII](https://www.swaveda.com/texts/mahabharata/3307/) describes Radha and Adhiratha raising him as their son Vasusena, and his later arms training. The episode honours Radha and Adhiratha as his parents by upbringing; it does not treat them as lesser parents.
- In [Adi Parva CXXXVIII–CXXXIX](https://www.swaveda.com/texts/mahabharata/1138/), Karna challenges Arjuna, Kripa asks his lineage, Duryodhana installs him as king of Anga, and Kunti recognizes her son. Karna's birth is an explicit flashback to before the Pandavas; the later exhibition follows the training stories in Episodes 7–8. The Episode 10 teaser points to Draupadi's swayamvara without implying it happened immediately afterward.
- Adhiratha's Hindi line is **invented dramatic dialogue**, not a verbatim scripture quotation. The stills are AI-generated interpretations; Kunti's sunlight represents Surya symbolically, and the infant's golden ornament visualizes the legendary natural armour. A reused river image suggests the passage of time, and the empty throne is a symbolic teaser, not a literal depiction of Draupadi or her event.

## Audio and captions

- The user's selected Arena narrator (`voice-10`) reads both videos; the selected dialogue voice (`voice-11`) plays Adhiratha in the Full. Original and paced clips are preserved. FFmpeg `atempo=0.97` was applied to Short narration and `atempo=0.94` to Full narration and dialogue. The tanpura bed `audio/music/tanpura-drone.wav` is mixed at 0.14.
- Captions are **proportional estimates, not word-level forced alignment**. The saved scene configs contain 19 Short and 39 Full cues, matching transcripts, audio order and image paths. An offline Hindi recognizer was used for an approximate audit but misrecognized several names and words; it is not proof of pronunciation or exact caption timing.
- Artwork consists of new AI-generated images and reframes, plus selected prior-episode images for visual continuity. Motion is created from still images; it is not full character animation.

## Final checks

| Version | Duration | Dimensions | Moving shots | Integrated loudness | True peak |
|---|---:|---:|---:|---:|---:|
| Short | 43.88 s | 1080×1920 | 10 | −17.4 LUFS | −1.3 dBTP |
| Full | 124.78 s | 1920×1080 | 26 | −16.6 LUFS | −1.4 dBTP |

- Both final MP4s passed strict complete FFmpeg audio/video decoding. Aspect ratios are 9:16 and 16:9 with square pixels. No black interval of at least 0.06 seconds was detected. All 9 Short and 25 Full interior shot changes were detected and checked across their boundary frames.
- Every shot is configured for smooth oscillating zoom and gentle drift. Frame registration in the first shot measured zoom-in then zoom-out: approximately 1.113× then 0.898× in the Short and 1.110× then 0.899× in the Full. Shot contact sheets and representative full-resolution captions were reviewed.
- Two-second windows near the start, middle and end of every narration and dialogue clip matched the final audio mix approximately **4.8–5.0 ms after the picture/caption timeline**. Correlations across nine Short and 18 Full windows ranged from 0.845–0.925 and 0.810–0.930 respectively. Raw and mastered video-stream hashes matched. No decoded 48 kHz sample reached full scale; maximum adjacent-sample steps around the six scene joins were 0.0017–0.0041 of full scale.
- Full scene starts measured approximately 0.02, 16.55, 46.89, 72.42 and 95.25 seconds. The final reflective shot starts at 114.98 seconds, the next-episode spoken lead-in at approximately 118.14 seconds, and the symbolic hall shot at 119.88 seconds. The English upload pack groups the reflection and teaser into a chapter beginning at 1:54 so the final chapter is more than 10 seconds long.
- These automated and visual checks do **not** replace subjective listening for pronunciation, mix or unwanted noise. All **10** caption, motion and audio-timing tests passed with `.venv/bin/python -m unittest discover -s tests -v`.

## Rebuild

The saved scene files contain estimated captions and reference the paced speech and some prior-episode artwork. Reuse the saved cues rather than overwriting them:

```bash
mkdir -p .arena
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep9/short-cinematic/scenes.json \
  --out .arena/mahabharat-ep9-short-raw.mp4
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep9/full-cinematic/scenes.json \
  --out .arena/mahabharat-ep9-full-raw.mp4
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep9-short-raw.mp4 \
  audio/mahabharat-ep9-short/master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep9/karna-short.mp4 --music 0.14 --loudness -17
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep9-full-raw.mp4 \
  audio/mahabharat-ep9-full/master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep9/karna-full.mp4 --music 0.14 --loudness -16
```

This is a headless Brag-inspired composition workflow, not the original Brag CLI. Arena voices are not OmniVoice or VoiceStudio. English upload copy and measured chapters are in `docs/mahabharat-ep9-upload-pack.md`.
