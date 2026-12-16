# Mahabharat Episode 11 — production and QA notes

Episode 11, **The Rise of Indraprastha**, follows the [playlist creative standard](../playlist/mahabharat/CREATIVE-GUIDELINES.md): a Hindi Short and Full with the user's selected voices, Devanagari captions, frequently changing moving shots and English upload copy. The voice preview is `audio/preview/mahabharat-ep11-voices.wav`.

## Story, sources and chronology

This is a condensed dramatic retelling. The key chronology is **the founding of Indraprastha, then much later the Khandava burning, then Maya's assembly hall, then the Rajasuya and Duryodhana's visit**. It does not claim the forest was burned to build the city or that Maya built the city.

- In Kisari Mohan Ganguli's translation of *Adi Parva*, [CCVI](https://www.swaveda.com/texts/mahabharata/1206/) and [CCVII](https://www.swaveda.com/texts/mahabharata/1207/) recount advice from the elders to give the Pandavas a share; [CCVIII](https://www.swaveda.com/texts/mahabharata/1208/) sends Vidura to invite them back. In [CCIX](https://www.swaveda.com/texts/mahabharata/1209/), Dhritarashtra assigns half the kingdom and Khandavaprastha, the Pandavas go there with Krishna, measure out a city with Vyasa's assistance, and establish what becomes Indraprastha; merchants and craftspeople later come there.
- The epic's sequence includes further events between the city's founding and the burning, as summarized in [Adi Parva LXI](https://www.swaveda.com/texts/mahabharata/1061/). [CCXXX](https://www.swaveda.com/texts/mahabharata/1230/) recounts Krishna and Arjuna helping Agni burn Khandava; many forest-dwellers and animals are killed, and Arjuna protects Maya. The episode explicitly acknowledges the toll on forest inhabitants and animals and uses non-graphic imagery. Its compressed chronology says the burning happened much later, rather than treating it as the city's founding.
- In [Sabha Parva I](https://www.swaveda.com/texts/mahabharata/2001/), Maya offers to repay Arjuna, who directs the offer to Krishna; Krishna requests an assembly hall for Yudhishthira. [Sabha Parva III](https://www.swaveda.com/texts/mahabharata/2003/) describes the hall's golden pillars, deceptive-looking pool and completion in fourteen months. Maya builds the **hall**, not Indraprastha itself.
- [Sabha Parva XLV](https://www.swaveda.com/texts/mahabharata/2045/) places the completed Rajasuya before Duryodhana stays in the hall. In [XLVI](https://www.swaveda.com/texts/mahabharata/2046/), he mistakes the pool for land, falls, and Bhima, the other Pandavas and servants laugh; Duryodhana also speaks of envy at their prosperity. The episode does **not** attribute the laughter to Draupadi. In [XLVII](https://www.swaveda.com/texts/mahabharata/2047/), Shakuni proposes dice; that event is the next-episode teaser. Different retellings vary.

Dhritarashtra's spoken line in the Full is invented dramatic dialogue based on his allocation in CCIX, not a verbatim quotation. The city and market stand symbolically for the Rajasuya section; no literal reconstruction of the ceremony is claimed. The potter's-home image illustrates family continuity but does not show every named person; the rescue and fall are interpreted with still images rather than fully animated actions. Character likenesses and period details are approximate. All new artwork is AI-generated, not historical photography, and some earlier-episode images are reused for continuity.

## Audio and captions

The user-selected Arena narrator `voice-10` reads both videos; `voice-11` reads Dhritarashtra's dramatized line in the Full. Original and paced clips are retained. FFmpeg `atempo=0.96` was used for the Short and `atempo=0.94` for the Full. The existing `audio/music/tanpura-drone.wav` bed is mixed at 0.14. Timestamp-aware mastering preserves the narrated scene edit.

Captions are **proportional estimates, not word-level forced alignment**; speech and cue text share the saved scripts. HarfBuzz shapes the Devanagari captions. Artwork is animated by gentle zoom/pan of still images, not full character animation.

## Final checks

| Version | Duration | Dimensions | Moving shots | Integrated loudness | True peak |
|---|---:|---:|---:|---:|---:|
| Short | 42.98 s | 1080×1920 | 11 | −17.2 LUFS | −1.3 dBTP |
| Full | 137.79 s | 1920×1080 | 30 | −16.8 LUFS | −1.2 dBTP |

- Both final MP4s passed a strict complete FFmpeg audio/video decode, have square pixels and yielded no detected black interval of at least 0.06 seconds. Decoded-frame difference checks located all 10 Short and 29 Full interior cuts within 0.021 and 0.040 seconds respectively of their predicted picture times. Shots last roughly 3.7–7.4 seconds; every shot uses oscillating zoom and gentle drift, without recurring black transitions.
- Image registration in the first shot measured approximately **1.105× in, then 0.905× out** in the Short and **1.105× in, then 0.900× out** in the Full. Representative shot contact sheets and full-resolution caption frames, including Dhritarashtra's dialogue and the revised ending, were visually reviewed.
- Three speech-active windows from every source clip were correlated with the mastered mix: correlation ranges were 0.866–0.931 in the Short and 0.795–0.951 in the Full. After allowing for decoded picture-start timestamps, narration was approximately **4.4–5.5 ms** behind picture, without meaningful accumulated drift across scenes. No decoded 44.1 kHz audio sample reached full scale; the raw and mastered video-stream hashes matched.
- The Full's predicted scene starts are approximately 0.00, 14.27, 41.57, 48.93, 71.70 and 99.07 seconds. Upload-pack chapters use scene/shot boundaries rounded down to whole seconds. Individual cut scores, motion measurements, speech-correlation windows, picture-relative timing, stream hashes and media metadata are in `docs/mahabharat-ep11-qa.json`.
- These automated and visual checks **do not replace subjective listening** for Hindi pronunciation, mix or unwanted noise; that listening remains unverified. All 10 caption, motion and audio-timing unit tests passed with `.venv/bin/python -m unittest discover -s tests -v`.

## Rebuild

The saved scene configs refer to paced speech, estimated cues and some earlier-episode assets. Reuse the saved cues rather than overwriting them:

```bash
mkdir -p .arena
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep11/short-cinematic/scenes.json \
  --out .arena/mahabharat-ep11-short-raw.mp4
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep11/full-cinematic/scenes.json \
  --out .arena/mahabharat-ep11-full-raw.mp4
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep11-short-raw.mp4 \
  audio/mahabharat-ep11-short/master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep11/indraprastha-short.mp4 --music 0.14 --loudness -17
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep11-full-raw.mp4 \
  audio/mahabharat-ep11-full/master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep11/indraprastha-full.mp4 --music 0.14 --loudness -16
```

This is a headless Brag-inspired composition workflow, not the original Brag CLI; Arena voices are not OmniVoice or VoiceStudio. The English upload pack and chapters are in `docs/mahabharat-ep11-upload-pack.md`.
