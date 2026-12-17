# Mahabharat Episode 14 — production and QA notes

**The Pandavas' 12 Years in Exile** continues the playlist after Episode 13. The user's revised standing targets are **3:00–3:30 for Full videos** and **0:45–0:55 for Shorts** from the revised Episode 14 onward. This revised Full condenses and replaces the earlier 5:01.63 version; the previously delivered 0:52.93 Short is unchanged. Both retain Hindi narration and Devanagari captions. English upload copy is in `docs/mahabharat-ep14-upload-pack.md`; the selected-voice preview is `audio/preview/mahabharat-ep14-voices.mp3`.

## Story and sources

This is a condensed retelling, primarily following Kisari Mohan Ganguli's translation. Traditions and editions differ; the Yaksha's dialogue and Yudhishthira's answers are paraphrases, not verbatim translations.

- [Sabha Parva LXXV](https://www.swaveda.com/texts/mahabharata/2075/) has a **second** dice game, separate from Episode 12's first game. Its terms are twelve forest years and a thirteenth unrecognised in an inhabited place; if discovered, another twelve-year exile follows. [LXXVI](https://www.swaveda.com/texts/mahabharata/2076/) recounts the departure. This [retelling of the second game](https://www.vyasaonline.com/2018/04/03/the-second-game-of-dice/mahabharata/) says Kunti remains with Vidura.
- [Vana Parva III](https://www.swaveda.com/texts/mahabharata/3003/) has Dhaumya advise Yudhishthira to worship Surya, who grants him a copper vessel that feeds their followers until Draupadi has eaten. [Vana Parva XXIX](https://sacred-texts.com/hin/m03/m03029.htm) records discussion of anger and forgiveness. The film condenses longer exchanges and does not present invented dialogue as direct quotation.
- [Vana Parva XXXIX–XL](https://sacred-texts.com/hin/m03/m03039.htm) describes Arjuna's struggle with Shiva in the form of a Kirata and the gift of Pashupata, with a warning against misuse. The [flower quest](https://sacred-texts.com/hin/m03/m03145.htm) and [Hanuman encounter](https://sacred-texts.com/hin/m03/m03146.htm) happen while Arjuna is away; the film maintains that order before his return.
- [Vana Parva CCLXVI](https://sacred-texts.com/hin/m03/m03266.htm) recounts Draupadi's resistance to Jayadratha and his taking her away by force. [CCLXX](https://sacred-texts.com/hin/m03/m03270.htm) includes her agreement that he should be released. The film describes the abduction non-graphically; the historical painting illustrates Bhima's subsequent confrontation with Jayadratha rather than the abduction itself.
- [Vana Parva CCCX–CCCXII](https://sacred-texts.com/hin/m03/m03310.htm) recounts the deer's carrying away a Brahmin's fire-kindling sticks, the lake and questions, the choice of Nakula so that both Kunti and Madri have a surviving son, the brothers' revival and Dharma's blessing for the incognito year.

## Image provenance

The revised film reuses Episode 14's landscape illustrations, selected earlier series assets and four framed historical artworks. The historic inserts are visibly labelled as art, not footage; generated images are dramatic interpretations rather than historical photographs. Image continuity and period costume are approximate. The departure image shows the family symbolically in a forest setting; earlier images of Kunti and Madri with infants serve as memory imagery. Camera movement is applied to still images, not full character animation.

Sources, exact preview sizes, credits, source limitations and licenses are recorded in `assets/mahabharat-ep14-full/README.md`. In particular, the supplied files are **search-result previews** of public-domain/CC0 works, not the full-resolution originals when larger originals are available. The Yaksha source has sparse provenance, and Commons notes missing US-specific public-domain tags on some records; these records are retained for a publisher's independent rights review. No conflicting Geeta Press/crane image was used.

## Audio and captions

The user-selected Arena narrator `voice-10` reads both films; `voice-11` voices the Yaksha's paraphrased question in the Full. The Full was newly written and voiced as seven clips; original and paced clips are retained as lossless FLAC. FFmpeg `atempo=1.04` was applied to the new Full clips; the unchanged Short used `atempo=0.97`. The selected-voice preview combines excerpts of the revised narrator and Yaksha clips. The new Full script and captions do not contain the repeated transition that existed in one raw clip of the earlier version.

The existing `audio/music/tanpura-drone.wav` bed is mixed at 0.14; timestamp-aware mastering preserves narration across scene edits. Saved `master.flac` files are lossless compressed versions of the extracted, scene-timed PCM masters. Captions are **proportional estimates, not word-level forced alignment**; Hindi text is shaped with FFmpeg/HarfBuzz. The headless Brag-inspired workflow does not invoke the original Brag CLI; Arena voices are not OmniVoice or VoiceStudio.

## Final checks

| Version | Duration | Dimensions | Moving shots | Caption cues | Integrated loudness | True peak |
|---|---:|---:|---:|---:|---:|---:|
| Short (unchanged) | 52.93 s | 1080×1920 | 12 | 24 | −17.4 LUFS | −1.4 dBTP |
| Full (revised) | 199.52 s | 1920×1080 | 41 | 73 | −16.9 LUFS | −1.3 dBTP |

- Both final MP4s passed strict complete FFmpeg audio/video decode, have square pixels, and had no detected black interval of at least 0.06 seconds. All 1,587 Short and 5,984 Full picture frames were retained, matching the rounded scene frame counts.
- Every shot is configured for oscillating zoom and drift. Image registration measured **1.115× in then 0.906× out** in the Short's first shot and **1.124× in then 0.890× out** in the revised Full. Shot durations are 4.17–4.73 seconds and 4.47–5.27 seconds respectively. Contact sheets and representative full-resolution caption frames, including historical-art inserts, were visually reviewed.
- All 40 revised Full cuts were checked against decoded presentation timestamps and a luminance change in the picture area excluding captions and brand. Three active speech windows per paced clip were cross-correlated against the final mix: correlations were 0.866–0.949 in the Short and 0.749–0.937 in the Full. Using the decoded picture timestamp at each actual scene start, narration was approximately **4.51–4.99 ms** behind picture in the revised Full; there was no meaningful cumulative scene drift. No decoded audio sample reached full scale; raw and mastered Full video-stream hashes match, and its retained FLAC master decodes exactly to the timed PCM master.
- All referenced Full images were verified, and Full caption cues were regenerated and checked against the saved scripts. The longest below-threshold interval in any revised Full voice clip was 0.9 seconds using 0.1-second windows at −45 dBFS. Full predicted scene starts are 00:00, 00:31.533, 00:58.467, 01:26.700, 01:55.633, 02:29.467 and 02:39.400; chapter markers are rounded down and the final chapter is an estimated intra-scene position. Individual cut timestamps, motion, correlations, loudness and stream hashes are in `docs/mahabharat-ep14-qa.json`. All 11 repository tests passed with `.venv/bin/python -m unittest discover -s tests -v`.
- Automated checks and visual review do **not** replace subjective listening for Hindi pronunciation, balance or unwanted noise; that listening remains unverified. Captions have not been manually forced-aligned.

## Rebuild

Install `requirements.txt` into a Python virtual environment, then run from the repository root. The Short command reproduces the unchanged version; the Full uses the new seven-clip scene configuration.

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

Convert each scene-timed PCM master to lossless FLAC to reproduce the committed audio master. The seven Full source clips and scripts are saved under `audio/mahabharat-ep14-full/` and `playlist/mahabharat/ep14/full/`; pacing can be reproduced with FFmpeg `-af 'atempo=1.04,aresample=44100' -ac 1 -c:a flac -compression_level 8`. The scene config records captions, image order, motion and timings. Speech synthesis itself uses the selected Arena voices and is not a local offline step.
