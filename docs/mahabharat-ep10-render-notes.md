# Mahabharat Episode 10 — production and QA notes

Episode 10, **Draupadi's Swayamvara**, follows the [playlist creative standard](../playlist/mahabharat/CREATIVE-GUIDELINES.md): Hindi Short and Full, the selected voices, Devanagari captions, frequent moving shots and English upload copy. The voice preview is `audio/preview/mahabharat-ep10-voices.wav`.

## Story, sources and variants

- In Kisari Mohan Ganguli's translation of [Adi Parva CLXXXVII](https://www.swaveda.com/texts/mahabharata/1187/), the Pandavas live unrecognized as Brahmins in a potter's house in Panchala. Drupada secretly hopes for Arjuna and sets up a difficult bow, five arrows and a mark above a machine. In [CLXL](https://www.swaveda.com/texts/mahabharata/1190/), Arjuna strings the bow, shoots down the mark, and Draupadi approaches him with a garment and garland. Donald A. Mackenzie's later retelling, [*Indian Myth and Legend*, chapter XIII](https://sacred-texts.com/hin/iml/iml18.htm), explicitly describes her placing the garland on him. The episode uses that garlanding as her act in the story.
- **The fish-and-reflection detail is a variant**, not something stated in Ganguli's CLXXXVII/CLXL descriptions. The Full names it as popular storytelling, while depicting the raised mark and machinery of the selected version. This [discussion of the swayamvara](https://www.newindianexpress.com/opinion/2017/May/06/brahman-kshatriya-face-off-at-draupadis-swayamvara-1601554.html) notes the familiar fish/reflection imagery as an elaboration; Mackenzie's retelling also describes a golden fish. The episode does not assert that every version includes a fish or water.
- Karna's presence is stated in [CLXXXVII](https://www.swaveda.com/texts/mahabharata/1187/) and [CLXXXIX](https://www.swaveda.com/texts/mahabharata/1189/). Accounts of his attempt differ: Ganguli's CLXXXIX depicts him stringing the bow and Draupadi refusing him as a Suta, while CLXL lists him among those unable to string the bow. Other readings differ again. The episode acknowledges variation without presenting the disputed rejection as universal, and the still shows Karna observing rather than inventing a confrontation.
- [CLXLI](https://www.swaveda.com/texts/mahabharata/1191/) and [CLXLII](https://www.swaveda.com/texts/mahabharata/1192/) describe the anger of the kings, Bhima and Arjuna resisting, and Krishna calming the dispute. At the potter's house, [CLXLIII](https://www.swaveda.com/texts/mahabharata/1193/) has the brothers describe Draupadi as alms and Kunti speak without seeing her; Kunti then worries both about her words and Draupadi's well-being. [CLXLVIII](https://www.swaveda.com/texts/mahabharata/1198/) records further discussion about the proposed marriage, and [CCII](https://www.swaveda.com/texts/mahabharata/1202/) refers to the completed marriage. This condensed retelling does not reduce the complex deliberation to a simple claim about Draupadi's consent.
- The next-episode teaser points ahead to the settlement and building of Indraprastha, described later in [CCIX](https://www.swaveda.com/texts/mahabharata/1209/); it does not imply that the city was built immediately after the swayamvara.

The spoken challenge by Dhrishtadyumna is **invented dramatic dialogue**, based on the announced rules, not a verbatim quotation. AI-generated images are dramatic interpretations, not historical photographs or literal records. The potter's-home image shows only some family members; the garland shot illustrates Arjuna and Draupadi rather than attempting to depict all five marriages. The empty throne is a symbolic teaser, not a literal view of Indraprastha. Character continuity is approximate.

## Audio and captions

- The user-selected Arena narrator `voice-10` reads both videos; the selected dialogue voice `voice-11` speaks Dhrishtadyumna's line in the Full. Original and paced clips are retained. FFmpeg `atempo=0.96` was applied to the Short and `atempo=0.94` to the Full. The `audio/music/tanpura-drone.wav` bed is mixed at 0.14.
- Captions are **proportional estimates, not word-level forced alignment**. The saved scene files contain 19 Short and 44 Full cues; their transcript order matches the saved scripts. HarfBuzz shapes the Devanagari captions. Representative full-resolution frames and shot contact sheets were visually reviewed, including the dialogue caption.
- Artwork comprises new AI-generated stills and cropped reframes, alongside selected earlier-episode assets for continuity. Motion is created from stills; it is not full character animation.

## Final checks

| Version | Duration | Dimensions | Moving shots | Integrated loudness | True peak |
|---|---:|---:|---:|---:|---:|
| Short | 42.83 s | 1080×1920 | 10 | −17.6 LUFS | −1.5 dBTP |
| Full | 134.32 s | 1920×1080 | 29 | −16.6 LUFS | −1.2 dBTP |

- Both final MP4s passed a strict complete FFmpeg audio/video decode, have square pixels and yielded no detected black interval of at least 0.06 seconds. Automated scene-score checks located all 9 Short and 28 Full interior cuts near their predicted picture timestamps. Every shot has continuous oscillating zoom and gentle drift; no recurring black transitions are used.
- Image registration in the first shot measured approximately **1.124× in, then 0.891× out** for both formats. Shot durations are approximately 3.9–4.9 seconds. Representative caption frames and shot contact sheets were visually reviewed.
- Three windows from each source clip were correlated with the mastered final audio. Correlations ranged from 0.863–0.932 for the Short and 0.739–0.926 for the Full. After allowing for measured picture-start timestamps, the narration was approximately **4–6 ms** behind the picture timeline with no meaningful accumulated drift across scenes. Raw and mastered video-stream hashes matched. No decoded 44.1 kHz audio sample reached full scale.
- The Full's scene starts are approximately 0.02, 18.02, 53.80, 73.54 and 96.62 seconds; the potter-house and later marriage shots start at approximately 106.09 and 120.22 seconds. The upload pack rounds chapter markers down to whole seconds, with every chapter at least 10 seconds long.
- Per-cut scores, frame-registration measurements, audio correlations, stream hashes and media metadata are saved in `docs/mahabharat-ep10-qa.json`. These automated and visual checks **do not replace subjective listening** for Hindi pronunciation, mix or unwanted noise; that listening remains unverified. All 10 caption, motion and audio-timing unit tests passed with `.venv/bin/python -m unittest discover -s tests -v`.

## Rebuild

The saved configs reference paced speech, estimated cues and a few previous-episode assets. Reuse the saved cues rather than overwriting them:

```bash
mkdir -p .arena
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep10/short-cinematic/scenes.json \
  --out .arena/mahabharat-ep10-short-raw.mp4
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep10/full-cinematic/scenes.json \
  --out .arena/mahabharat-ep10-full-raw.mp4
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep10-short-raw.mp4 \
  audio/mahabharat-ep10-short/master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep10/draupadi-short.mp4 --music 0.14 --loudness -17
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep10-full-raw.mp4 \
  audio/mahabharat-ep10-full/master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep10/draupadi-full.mp4 --music 0.14 --loudness -16
```

This is a headless Brag-inspired composition workflow, not the original Brag CLI; Arena voices are not OmniVoice or VoiceStudio. English titles, descriptions and measured chapters are in `docs/mahabharat-ep10-upload-pack.md`.
