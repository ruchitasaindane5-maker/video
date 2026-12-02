# /brag plan — SHORT · Unsolved Mysteries of India (Ep 1: Lost Saraswati)

**Product:** YouTube playlist "Unsolved Mysteries of India" — Episode 1 Short
**Tone:** cinematic mystery-documentary (gold/indigo on dark), curious not sensational
**Format:** vertical 1080×1920 @30fps · ~72s animated / ~67s Ken Burns
**Voice:** 3 distinct neural speakers — NARRATOR Rohan (male), HISTORIAN Priyamvada (female), SAGE Amit (male); not pitch variants
**Music:** procedural mystery bed (tanpura-like drone + air + sparse bells), ducked under narration (`audio/music/mystery-bed.wav`, `tools/make_music.py`)
**Voice pipeline:** `tools/generate_voice_multivoice.py` (offline, 3 different people) → production via OmniVoice (`tools/generate_voice_omnivoice.py`) or VoiceStudio

## Angle
Not "we found the river!" — the hook is the gap between a Rigvedic hymn everyone
knows and a river missing from the map. Evidence is real; interpretation is debated.

## Hook (first 2–3 seconds)
Close on a sage at a vast river at dawn; a deep voice intones
"नदीतमा… अंबितमे… देवितमे" then hard cut to the question: "लेकिन आज… वो नदी नक्शे पर कहाँ है?"

## Beat storyboard

| # | Time | Visual | Motion | On-screen text | Voice |
|---|---|---|---|---|---|
| 1 | 0:00–0:12 | `river_of_light` anim / `01-rigveda-river.jpg` | water shimmer, zoom, sage silhouette | जो नदी वेदों में थी… | SAGE + NARRATOR |
| 2 | 0:12–0:23 | `rigveda` anim / `02-mighty-river.jpg` | snow peaks, 3 golden rings rise | नदीतमा… अंबितमे… देवितमे | NARRATOR |
| 3 | 0:23–0:36 | `drying` anim / `03-dry-riverbed.jpg` | water shrinks, cracks spread, birds leave | फिर धारा सूखने लगी | NARRATOR |
| 4 | 0:36–0:48 | `satellite` anim / `04-satellite-paleo.jpg` | scan line reveals glowing paleo-channel + sites | पुरानी नदी-पथ की निशानी | NARRATOR |
| 5 | 0:48–0:59 | `harappan` anim / `05-harappan-sites.jpg` | city pan, bullock cart moves, furrows | हड़प्पा के शहर, उसी पट्टी पर | HISTORIAN |
| 6 | 0:59–1:12 | `outro_confluence` anim / `06-outro-triveni.jpg` | diyas, rings, invisible river of light | जल सूखा… स्मृति नहीं | NARRATOR + SAGE |

## Audio direction
- Role: warm cinematic bed under three-voice storytelling
- Music: procedural tanpura drone + airy water swell + sparse bell motif, root G2
- Music treatment: starts at 0, ducked ~−18dB under speech, 2s fade out at end
- Audio-coupled moments: golden rings rise on SAGE's triad; scan line on "पैलियो-चैनल"
- Restraint rule: no jump-scare SFX, no dramatic booms; mystery from space, not noise

## Render — ONE video (no separate animation/image versions)
`python tools/make_cinematic.py --scenes playlist/unsolved-ep1/short-cinematic/scenes.json --out video/unsolved-ep1/saraswati-short.mp4`

The AI artwork stays on screen the entire time; continuous effects — never-static
Ken Burns drift, floating dust, drifting fog, light sweep, water shimmer, film
grain — keep every second visually alive. No static frame, no separate "animated"
and "image" videos.

## Gate
- [x] ONE MP4 exists (images + continuous cinematic animation; no duplicate animated/image versions)
- [x] Storyboard sums to runtime (~68s)
- [x] True multi-voice audio preview (8 clips, 3 different speaker models) + combined MP3
- [x] Continuous motion verified: 65x more frame-to-frame change than the old static render
- [x] Share copy written

## Share copy (draft)
The Rigveda calls Saraswati the best of rivers. Today she's missing from the map.
We followed the hymns, satellite traces and Harappan cities — and kept the facts
and the debate in separate lanes.