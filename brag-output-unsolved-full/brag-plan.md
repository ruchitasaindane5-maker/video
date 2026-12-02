# /brag plan — FULL VIDEO · Unsolved Mysteries of India (Ep 1: Lost Saraswati)

**Product:** YouTube playlist "Unsolved Mysteries of India" — Episode 1, full-length
**Tone:** premium mystery-documentary, museum-exhibit gravity, curious not sensational
**Format:** landscape 1920×1080 @30fps · ~5:32 narrated master (9 chapters; script written for ~8 min pacing)
**Voice:** 3 distinct neural speakers — NARRATOR Rohan (male), HISTORIAN Priyamvada (female), SAGE Amit (male); not pitch variants
**Music:** procedural tanpura drone, ducked under narration (`audio/music/tanpura-drone.wav`)
**Voice pipeline:** `tools/generate_voice_multivoice.py` (offline, 3 different people) → production via OmniVoice or VoiceStudio

## Angle
The honest version of a famous mystery: what the Rigveda actually says, what
satellites actually show, where Harappan cities actually sit — and exactly where
the evidence stops and the debate begins.

## Hook (0:00–0:45)
A sage's triad over a river at dawn, then the narrator: "आज उसका नाम हर भारतीय
जानता है। लेकिन नक्शे पर उसे ढूँढना… आसान नहीं।"

## Chapter storyboard

| # | Chapter | Visual | Motion | On-screen text | Voice |
|---|---|---|---|---|---|
| 1 | Hook — गायब नदी | `01-hook-river.jpg` | slow zoom, water shimmer | जो नदी वेदों में थी… | SAGE + NARRATOR |
| 2 | ऋग्वेद क्या कहता है | `02-rigveda.jpg` | push-in on manuscript | नदीतमा… अंबितमे… देवितमे | NARRATOR + SAGE |
| 3 | बाद के ग्रंथों में बदलता चित्र | `03-scripture-shift.jpg` | pan, parchment fade | पाठ देता है, नक्शा नहीं | NARRATOR |
| 4 | घग्गर-हाकड़ा पहचान | `04-ghaggar-map.jpg` | Ken Burns + route glow | घग्गर-हाकड़ा: प्रस्तावित पहचान | HISTORIAN + NARRATOR |
| 5 | उपग्रह और भूगर्भ के सबूत | `05-satellite-paleo.jpg` | slow zoom, scan lines | सबूत वास्तविक, व्याख्या बहस में | HISTORIAN + NARRATOR |
| 6 | हड़प्पा के शहर और जल | `06-harappan-cities.jpg` | pan across city | शहरों की किस्मत, जल से जुड़ी | NARRATOR + HISTORIAN |
| 7 | सूखने के कारण — सिद्धांत | `07-theories.jpg` | Ken Burns + 3 beats | एक नदी, कई संभावनाएँ | HISTORIAN + NARRATOR |
| 8 | क्या हम कभी जान पाएँगे? | `08-reflection.jpg` | fade, slow push | रहस्य अभी बाकी है | NARRATOR + SAGE |
| 9 | समापन + अगला एपिसोड | `09-outro-kailasa.jpg` | fade to end card | अगला रहस्य: कैलाश मंदिर | NARRATOR + SAGE |

## Audio direction
- Role: low tanpura bed for long-form focus, never competing with speech
- Music: procedural tanpura (Sa-Pa-Sa, slow jivari, air, sparse bells), root A2
- Music treatment: 1.5s fade in, ~−18dB under speech, 2s fade out
- Restraint rule: no trailer braams, no heartbeat SFX — the facts carry the tension

## Accuracy guardrails (baked into script)
- Rigveda's Saraswati praise is presented as text/tradition, not a GPS coordinate
- Ghaggar-Hakra identification is "प्रस्तावित पहचान", with dissenting views voiced
- Paleo-channels are real observations; equating each with Saraswati is rejected
- Collapse of Harappan cities is multi-causal (climate, trade, social), no single-cause claim
- No fabricated quotes; SAGE lines are original contemplative writing, not scripture

## Render
`python tools/make_cinematic.py --scenes playlist/unsolved-ep1/full-cinematic/scenes.json --out video/unsolved-ep1/saraswati-full.mp4` (single video, continuous FX)

## Gate
- [x] ONE MP4 exists (1920×1080, 9 chapters, 3 distinct voices, continuous cinematic FX)
- [x] Audio master + per-scene clips audited (clipping/DC/dead-air) — 245 assets, 0 issues
- [x] Share copy written

## Share copy (draft)
Saraswati: the river the Vedas praise and the map misplaced. Our first Unsolved
Mysteries of India film separates the hymn, the satellite evidence, and the
arguments — no "mystery solved" clickbait.