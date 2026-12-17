# Mahabharat Episode 14 — production and QA notes

**The Pandavas' 12 Years in Exile** continues the playlist after Episode 13. The user's request for more minutes overrides the usual Episode 5 onward length targets for this episode. The Short and Full contain Hindi narration and Devanagari captions, with English upload copy in `docs/mahabharat-ep14-upload-pack.md`. The selected-voice preview is `audio/preview/mahabharat-ep14-voices.mp3`.

## Story and sources

This is a condensed retelling, primarily following Kisari Mohan Ganguli's translation. Traditions and editions differ; the Yaksha's dialogue and Yudhishthira's answers are paraphrases, not verbatim translations.

- [Sabha Parva LXXV](https://www.swaveda.com/texts/mahabharata/2075/) has a **second** dice game, separate from Episode 12's first game. Its terms are twelve forest years and a thirteenth unrecognised in an inhabited place; if discovered, another twelve-year exile follows. [LXXVI](https://www.swaveda.com/texts/mahabharata/2076/) recounts the departure. This [retelling of the second game](https://www.vyasaonline.com/2018/04/03/the-second-game-of-dice/mahabharata/) says Kunti remains with Vidura.
- [Vana Parva III](https://www.swaveda.com/texts/mahabharata/3003/) has Dhaumya advise Yudhishthira to worship Surya, who grants him a copper vessel that feeds their followers until Draupadi has eaten. [Vana Parva XXIX](https://sacred-texts.com/hin/m03/m03029.htm) records discussion of anger and forgiveness. The film condenses a longer exchange and does not present invented dialogue as direct quotation.
- [Vana Parva XXXIX–XL](https://sacred-texts.com/hin/m03/m03039.htm) describes Arjuna's struggle with Shiva in the form of a Kirata and the gift of Pashupata, with a warning against misuse. The [flower quest](https://sacred-texts.com/hin/m03/m03145.htm) and [Hanuman encounter](https://sacred-texts.com/hin/m03/m03146.htm) happen while Arjuna is away; the film maintains that order before his return.
- [Vana Parva CCLXVI](https://sacred-texts.com/hin/m03/m03266.htm) recounts Draupadi's resistance to Jayadratha and his taking her away by force. [CCLXX](https://sacred-texts.com/hin/m03/m03270.htm) includes her agreement that he should be released. The film describes the abduction non-graphically; the historical painting shows Bhima's subsequent confrontation with Jayadratha rather than the abduction itself.
- [Vana Parva CCCX–CCCXII](https://sacred-texts.com/hin/m03/m03310.htm) recounts the deer's carrying away a Brahmin's fire-kindling sticks, the lake and questions, the choice of Nakula so that both Kunti and Madri have a surviving son, the brothers' revival and Dharma's blessing for the incognito year.

## Image provenance

Ten new landscape illustrations are supplemented by selected earlier series assets and four framed historical artworks. The historic inserts are visibly labelled as art, not footage; the generated images are dramatic interpretations rather than historical photographs. Image continuity and period costume are approximate. The departure image shows the family symbolically in a forest setting; earlier images of Kunti and Madri with infants are used as memory imagery. Camera movement is applied to still images, not full character animation.

Sources, exact preview sizes, credits, source limitations and licenses are recorded in `assets/mahabharat-ep14-full/README.md`. In particular, the supplied files are **search-result previews** of public-domain/CC0 works, not the full-resolution originals when larger originals are available. The Yaksha source has sparse provenance, and Commons notes missing US-specific public-domain tags on some records; these records are retained for a publisher's independent rights review. No conflicting Geeta Press/crane image was used.

## Audio and captions

The user-selected Arena narrator `voice-10` reads both films; `voice-11` voices the Yaksha's paraphrased question in the Full. Original and paced clips are retained as lossless FLAC. FFmpeg `atempo=0.97` was used for the Short and `atempo=0.985` for the Full. The raw Full group 05 begins with a transition repeating the end of group 04: its first 4.15 seconds were removed at a silent interval before pacing, so the paced clip and final transcript begin with “एक दिन…”. The untrimmed raw clip is kept for provenance. The selected-voice preview combines excerpts of the narrator and Yaksha.

The existing `audio/music/tanpura-drone.wav` bed is mixed at 0.14; timestamp-aware mastering preserves narration across scene edits. Saved `master.flac` files are lossless compressed versions of the extracted, scene-timed PCM masters. Captions are **proportional estimates, not word-level forced alignment**; Hindi text is shaped with FFmpeg/HarfBuzz. The headless Brag-inspired workflow does not invoke the original Brag CLI; Arena voices are not OmniVoice or VoiceStudio.

## Final checks

| Version | Duration | Dimensions | Moving shots | Caption cues | Integrated loudness | True peak |
|---|---:|---:|---:|---:|---:|---:|
| Short | 52.93 s | 1080×1920 | 12 | 24 | −17.4 LUFS | −1.4 dBTP |
| Full | 301.63 s | 1920×1080 | 57 | 104 | −16.6 LUFS | −1.2 dBTP |

- Both final MP4s passed strict complete FFmpeg audio/video decode, have square pixels, and had no detected black interval of at least 0.06 seconds. All 1,587 Short and 9,047 Full picture frames were retained, matching the rounded scene frame counts. The repeated lake image found at a scene join in the first Full render was replaced before the final re-render and QA.
- Every shot is configured for oscillating zoom and drift; image registration measured **1.115× in then 0.906× out** in the Short's first shot and **1.116× in then 0.906× out** in the Full. Shot durations are 4.17–4.73 seconds and 4.90–5.70 seconds respectively. Colour contact sheets and full-resolution caption frames, including the historic-art inserts and the revised lake transition, were visually reviewed.
- Cut times were checked against decoded presentation timestamps and changes in frame luminance. Three active speech windows from each paced clip were cross-correlated with the final mix: correlations were 0.866–0.949 in the Short and 0.756–0.953 in the Full. Narration was approximately **4.57–5.47 ms** behind picture starts, with no meaningful cumulative scene drift. No decoded audio sample reached full scale; raw and mastered video-stream hashes match. The retained FLAC masters decode exactly to the timed PCM masters.
- All referenced images were verified, and caption text was checked against the saved scripts. No 2.5-second interior silence was detected in any paced clip. Full predicted scene starts are 00:00, 00:37, 01:15, 01:54, 02:33, 03:12, 04:00 and 04:11; upload chapters are rounded down and some use estimated intra-scene timings. Individual cut timestamps, motion, correlations, loudness and stream hashes are in `docs/mahabharat-ep14-qa.json`. All 11 tests passed with `.venv/bin/python -m unittest discover -s tests -v`.
- Automated checks and visual review do **not** replace subjective listening for Hindi pronunciation, balance or unwanted noise; that listening remains unverified.

## Rebuild

```bash
mkdir -p .arena video/mahabharat-ep14
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep14/short-cinematic/scenes.json \
  --out .arena/mahabharat-ep14-short-raw.mp4
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep14/full-cinematic/scenes.json \
  --out .arena/mahabharat-ep14-full-raw.mp4
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep14-short-raw.mp4 \
  .arena/mahabharat-ep14-short-master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep14/pandavas-exile-short.mp4 --music 0.14 --loudness -17
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep14-full-raw.mp4 \
  .arena/mahabharat-ep14-full-master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep14/pandavas-exile-full.mp4 --music 0.14 --loudness -16
```
