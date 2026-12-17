# Mahabharat Episode 13 — production and QA notes

**Draupadi's Question in the Royal Court** continues Episode 12 through the aftermath of the first dice game. The deliverables are a Hindi Short and Full, Devanagari captions, AI-generated moving stills and English upload copy. The selected-voice preview is `audio/preview/mahabharat-ep13-voices.wav`.

## Story, sources and sensitivity

This is a condensed retelling based primarily on Kisari Mohan Ganguli's translation of the *Sabha Parva*. Details and attributions vary across versions.

- [LXVI](https://www.swaveda.com/texts/mahabharata/2066/) records Draupadi's challenge, Duryodhana's command, Dushasana bringing her forcibly, and Bhishma's inability to decide the difficult question. The film does not present the claim that she was 'won' as valid.
- [LXVII](https://sacred-texts.com/hin/m02/m02067.htm) records Vikarna's argument that the stake did not make Draupadi a prize, support from some in the assembly, Karna's opposition and his direction to Dushasana, and the attempted disrobing. Draupadi's question is narrated as a paraphrase; Vikarna's voiced line is invented dramatic dialogue, not a verbatim quotation. It also summarizes Bhima's vow and Vidura's renewed appeal for the assembly to answer.
- In that translation Draupadi calls on Krishna; the passage credits unseen Dharma with clothing her as garments repeatedly appear. Some popular devotional retellings attribute the miracle directly to Krishna, while other editions describe it differently. The episode mentions the prayer and recurring garments without asserting that Krishna physically entered the hall or that all versions share one attribution.
- [LXX](https://www.swaveda.com/texts/mahabharata/2070/) has Draupadi request Yudhishthira's freedom, then the other four brothers' freedom with their arms; she declines a third boon. [LXXII](https://www.swaveda.com/texts/mahabharata/2072/) has Dhritarashtra separately return the kingdom and wealth and send the family home.
- [LXXIII](https://www.swaveda.com/texts/mahabharata/2073/)–[LXXV](https://www.swaveda.com/texts/mahabharata/2075/) describe the later second invitation and game, whose outcome leads to exile. The episode teases that later game; it does not confuse it with the first game's losses.

The narration directly but non-graphically names the attempted assault. No image depicts physical assault, clothing being removed or partial nudity. Draupadi remains fully draped throughout; the prayer and light are symbolic. The generated family image is representative rather than a literal reconstruction. Character likeness, location and period details are approximate. AI-generated images are not photographs, and earlier assets are reused as identified in the scene configs.

## Audio and captions

The user-selected Arena narrator `voice-10` reads both films; `voice-11` voices Vikarna's dramatized line in the Full. Original and paced clips are retained. FFmpeg `atempo=0.96` was used for the Short and `atempo=0.90` for the Full; the existing `audio/music/tanpura-drone.wav` bed is mixed at 0.14. Timestamp-aware mastering preserves narration across scene edits.

Captions are **proportional estimates, not word-level forced alignment**, with text matching the saved scripts. FFmpeg/HarfBuzz shapes Devanagari. Every shot uses gentle oscillating zoom and drift on still images; this is not full character animation. This headless Brag-inspired workflow does not invoke the original Brag CLI; Arena voices are not OmniVoice or VoiceStudio.

## Final checks

| Version | Duration | Dimensions | Moving shots | Caption cues | Integrated loudness | True peak |
|---|---:|---:|---:|---:|---:|---:|
| Short | 42.56 s | 1080×1920 | 11 | 20 | −17.1 LUFS | −1.4 dBTP |
| Full | 123.02 s | 1920×1080 | 28 | 38 | −16.6 LUFS | −1.4 dBTP |

- Both final MP4s passed strict complete FFmpeg audio/video decode, have square pixels, and had no detected black interval of at least 0.06 seconds. All 1,276 Short and 3,689 Full frames were retained, matching the scene frame counts.
- Picture changes occur approximately every 3.53–4.77 seconds; every shot is configured for oscillating zoom and gentle drift. Image registration measured approximately **1.115× in, then 0.906× out** in the Short's first shot and **1.116× in, then 0.905× out** in the Full. Shot contact sheets and full-resolution caption frames for the question, Vikarna, prayer and boons were visually reviewed.
- Cut times were checked against decoded-frame presentation timestamps. Three active speech windows from each paced clip were cross-correlated with the final mix: correlations were 0.876–0.945 in the Short and 0.760–0.959 in the Full. Narration was approximately **4.25–5.43 ms** behind picture starts, with no meaningful cumulative scene drift. No decoded audio sample reached full scale; raw and mastered video-stream hashes match.
- Full predicted scene starts are 00:00, 00:13, 00:36, 00:46, 01:07, 01:25 and 01:46; upload chapters are rounded down. Individual cut scores, timestamps, motion, speech correlations, loudness, stream hashes and metadata are in `docs/mahabharat-ep13-qa.json`. All 11 tests passed with `.venv/bin/python -m unittest discover -s tests -v`.
- Automated checks and visual review do **not** replace subjective listening for Hindi pronunciation, balance or unwanted noise; that listening remains unverified.

## Rebuild

Use the saved scene configs and caption cues:

```bash
mkdir -p .arena
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep13/short-cinematic/scenes.json \
  --out .arena/mahabharat-ep13-short-raw.mp4
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep13/full-cinematic/scenes.json \
  --out .arena/mahabharat-ep13-full-raw.mp4
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep13-short-raw.mp4 \
  audio/mahabharat-ep13-short/master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep13/draupadi-court-short.mp4 --music 0.14 --loudness -17
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep13-full-raw.mp4 \
  audio/mahabharat-ep13-full/master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep13/draupadi-court-full.mp4 --music 0.14 --loudness -16
```
