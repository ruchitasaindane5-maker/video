# Mahabharat Episode 12 — production and QA notes

**The Game of Dice That Changed Everything** is a dramatic Hindi retelling with a vertical Short and horizontal Full, Devanagari captions, music, continuously moving stills, and English upload copy. The selected-voice preview is `audio/preview/mahabharat-ep12-voices.wav`.

## Story, sources and scope

The account is compressed from Kisari Mohan Ganguli's translation of *Sabha Parva*. Other recensions and retellings differ.

- [XLVII](https://www.swaveda.com/texts/mahabharata/2047/): Shakuni proposes exploiting Yudhishthira's interest in dice and playing for Duryodhana.
- [LV](https://www.swaveda.com/texts/mahabharata/2055/)–[LVI](https://www.swaveda.com/texts/mahabharata/2056/): Dhritarashtra has a **new hall in Hastinapura** made and sends Vidura to summon Yudhishthira despite Vidura's warning. This is not Maya's earlier assembly hall in Indraprastha. The reused palace imagery with a pool is limited to the Indraprastha flashback, not the dice game.
- [LVII](https://www.swaveda.com/texts/mahabharata/2057/)–[LVIII](https://www.swaveda.com/texts/mahabharata/2058/): Vidura brings the invitation and voices his concerns; Yudhishthira anticipates danger but accepts a challenge. Duryodhana supplies the stake and Shakuni casts for him.
- [LIX](https://www.swaveda.com/texts/mahabharata/2059/), [LX](https://www.swaveda.com/texts/mahabharata/2060/) and [LXI](https://www.swaveda.com/texts/mahabharata/2061/): Shakuni wins the first pearl stake and further riches by unfair means; Vidura warns the assembly again. The episode does not assert that the dice are made from bones.
- [LXIV](https://www.swaveda.com/texts/mahabharata/2064/): the sequence is realm, Nakula, Sahadeva, Arjuna, Bhima, Yudhishthira himself, then Draupadi at Shakuni's prompting. In [LXV](https://www.swaveda.com/texts/mahabharata/2065/), Vidura disputes the claim that the stake makes her a slave. The film describes Shakuni's claim, not a valid transfer of Draupadi's autonomy.
- [LXVI](https://www.swaveda.com/texts/mahabharata/2066/): Draupadi sends the messenger back to ask whether Yudhishthira lost himself first. Her question challenges his authority to stake her. This episode stops before she is forcibly brought to the assembly; the following events are reserved for Episode 13.

Vidura's spoken line is invented dramatic dialogue inspired by his warning, not a verbatim quotation. Draupadi's question is paraphrased in narration. The picture of three brothers is representative rather than a literal depiction of all four, and the messenger meets a fully clothed Draupadi respectfully in a private chamber. All new images are AI-generated interpretations; faces, architecture, costumes and props are approximate. Earlier images are reused where the scene config identifies them. Two original character references with anachronistic board-game pieces were cropped to portraits; the original board-game views are not in the final videos or retained asset pack. The headless workflow animates still pictures, not full characters.

## Audio and captions

Both episodes use the user's selected Arena narrator `voice-10`; the Full also uses `voice-11` for Vidura's invented line. Original and paced clips are saved; FFmpeg `atempo=0.96` (Short) and `atempo=0.94` (Full) gently slow the narration. The existing `audio/music/tanpura-drone.wav` bed is mixed at 0.14. Timestamp-aware mastering preserves the edit.

Captions are **proportional estimates, not word-level forced alignment**; their text and speech come from the saved scripts. FFmpeg/HarfBuzz shapes Devanagari. Motion is a gentle oscillating zoom and pan on every shot, rather than full character animation. This is a headless Brag-inspired workflow, not the original Brag CLI; Arena voices are not OmniVoice or VoiceStudio.

## Final checks

| Version | Duration | Dimensions | Moving shots | Caption cues | Integrated loudness | True peak |
|---|---:|---:|---:|---:|---:|---:|
| Short | 43.48 s | 1080×1920 | 11 | 19 | −17.5 LUFS | −1.5 dBTP |
| Full | 136.97 s | 1920×1080 | 31 | 43 | −16.6 LUFS | −1.4 dBTP |

- Both final MP4s passed strict complete FFmpeg audio/video decode, have square pixels, and had no detected black interval of at least 0.06 seconds. All 1,303 Short and 4,108 Full frames were retained, matching the scene frame counts. The renderer's output-level `-shortest` was removed because it could discard rounded-up final frames at scene ends; a regression test covers this case.
- Picture changes occur approximately every 3.7–5.1 seconds. Every shot is configured for oscillating zoom and gentle drift. Image registration measured approximately **1.117× in, then 0.906× out** in the Short's first shot and **1.115× in, then 0.906× out** in the Full. Contact sheets and representative full-resolution caption frames, including Vidura's dialogue and Draupadi's question, were visually reviewed.
- Cut times were checked against exact decoded-frame presentation timestamps. Three active speech windows from each paced clip were cross-correlated with the final mix: correlations were 0.878–0.954 in the Short and 0.821–0.952 in the Full. Narration was approximately **4.3–5.4 ms** behind decoded picture starts, without meaningful cumulative scene drift. No decoded audio sample reached full scale; raw and mastered video-stream hashes match.
- Full predicted scene starts are approximately 00:00, 00:15, 00:33, 00:44, 01:10, 01:31 and 01:54. Upload chapters round down to whole seconds. Individual cut scores, speech correlations, timestamps, motion, loudness, stream hashes and metadata are in `docs/mahabharat-ep12-qa.json`. All 11 tests passed with `.venv/bin/python -m unittest discover -s tests -v`.
- Automated and visual checks do **not** replace subjective listening for Hindi pronunciation, music balance or unwanted noise; that listening remains unverified.

## Rebuild

Use the saved scene configs and cues; do not regenerate captions if their edited timing is to be preserved.

```bash
mkdir -p .arena
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep12/short-cinematic/scenes.json \
  --out .arena/mahabharat-ep12-short-raw.mp4
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep12/full-cinematic/scenes.json \
  --out .arena/mahabharat-ep12-full-raw.mp4
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep12-short-raw.mp4 \
  audio/mahabharat-ep12-short/master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep12/dice-game-short.mp4 --music 0.14 --loudness -17
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep12-full-raw.mp4 \
  audio/mahabharat-ep12-full/master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep12/dice-game-full.mp4 --music 0.14 --loudness -16
```
