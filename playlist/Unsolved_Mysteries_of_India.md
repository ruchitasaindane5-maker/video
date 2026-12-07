# Unsolved Mysteries of India — YouTube Playlist

**Channel Playlist Name:** `Unsolved Mysteries of India`
**Language:** शुद्ध Hindi (Devanagari) — 3 storytelling voices (NARRATOR / HISTORIAN / SAGE)
**Format:** 1 Full Video (16:9) + 1 YouTube Short (9:16) per episode — one video each, no duplicates
**Brand tag:** `UNSOLVED MYSTERIES OF INDIA`

> New playlist, separate from *The Untold Story of Samudragupta* and *Bharat ke Ankahe Facts*.
> Production pack: scripts + storyboards + voice-scripts + images + animation +
> single-narrator audio + rendered videos + brag plans.
>
> Pipeline: [brag](https://github.com/latent-spaces/brag) (video plan/composition),
> [OmniVoice](https://github.com/k2-fsa/OmniVoice) + [VoiceStudio](https://github.com/debpalash/voicestudio) (natural human voices).

---

## Episode 1 — Lost Saraswati River

| | Title |
|---|---|
| **Full Video** | सरस्वती नदी का रहस्य — वेदों की महान नदी कहाँ गायब हुई? \| Unsolved Mysteries of India |
| **Short** | जो नदी वेदों में थी… वो आज नक्शे से गायब कैसे? 🌊 #shorts |

**Accuracy frame:** ऋग्वेद के मंत्र पाठ-आधारित हैं; घग्गर-हाकड़ा से पहचान प्रस्तावित है;
सूखने के कारणों पर शोध जारी है। वीडियो किसी एक मत को अंतिम सच नहीं कहता —
तथ्य, परंपरा और बहस को अलग-अलग रखा गया है।

### Files

```
playlist/unsolved-ep1/
  short/script.md           ← 60-sec Shorts script (6 scenes)
  short/storyboard.md       ← shot list + on-screen text + timing
  short/voice-script.txt    ← Short narration (single voice)
  short-cinematic/scenes.json ← Short render map (AI images + continuous FX)
  full/script.md            ← full script (9 chapters)
  full/storyboard.md        ← chapter shot list + B-roll + timing
  full/voice-script.txt     ← full narration (same single voice)
  full-cinematic/scenes.json ← Full render map (AI images + continuous FX)
assets/unsolved-ep1-short/  ← 6 vertical AI images (9:16)
assets/unsolved-ep1-full/   ← 9 landscape images (16:9, AI + procedural stills)
audio/unsolved-ep1-short/   ← 6 scene clips + master, ONE narrator voice
audio/unsolved-ep1-full/    ← scene clips + master, SAME narrator voice
audio/music/                ← procedural tanpura / mystery / cavern beds (band-limited; see docs/audio-click-fix.md)
audio/preview/unsolved-ep1-short-preview.mp3 ← Short voice preview
video/unsolved-ep1/         ← saraswati-short.mp4 (9:16) + saraswati-full.mp4 (16:9); images + continuous FX
brag-output-unsolved-*/     ← brag plans + share copy + posters
```

### Quick Start — render the videos

```bash
# 1) Narration — ONE voice, the one the user picked in Arena TTS
#    (Arena speech cap = 10 clips/turn, so clips are generated in batches;
#     the chosen voice_id is fixed for the whole episode.)

# 2) Music beds (royalty-free, generated)
python tools/make_music.py --out audio/music/tanpura-drone.wav --seconds 48
python tools/make_music.py --out audio/music/mystery-bed.wav --seconds 48 --root 98

# 2) ONE video per format — AI images + CONTINUOUS animation (no slideshow,
#    no separate animation-vs-image duplicates)
python tools/make_cinematic.py \
  --scenes playlist/unsolved-ep1/short-cinematic/scenes.json \
  --out video/unsolved-ep1/saraswati-short.mp4
python tools/make_cinematic.py \
  --scenes playlist/unsolved-ep1/full-cinematic/scenes.json \
  --out video/unsolved-ep1/saraswati-full.mp4
```

### Voice (single narrator)

One voice for the whole episode — the voice the user auditioned and selected
(`voice-03`, Hindi). No speaker changes, no tone variants. Clips are
Arena-TTS generated per scene (`audio/unsolved-ep1-*/scene-NN.wav`) and
concatenated into `master.wav` by the renderer.

### Upload settings
- Playlist: **Unsolved Mysteries of India**
- Audience: **Not made for kids** · Category: **Education**
- Language: **Hindi** · Altered/synthetic content: **YES** (AI voice + visuals)
- End screen: subscribe + next episode; pinned comment with sources
- Hashtags: `#Saraswati #UnsolvedMysteries #IndianHistory #Rigveda #Harappan #Shorts`

---

## Upcoming episodes

| # | Topic | Full title | Short title |
|---|---|---|---|
| 2 ✅ | Kailasa Temple | कैलाश मंदिर — जो बना नहीं, पहाड़ में से खोदा गया | ये मंदिर बना नहीं… खोदा गया है #shorts |
| 3 ✅ | Nalanda | नालंदा — जलाया किसने, और क्या बचा? | दुनिया का सबसे पुराना विश्वविद्यालय… जो जल गया #shorts |
| 4 | Roopkund | रूपकुंड Skeleton Lake — 800 कंकालों का राज़ | बर्फ़ीली झील में सैकड़ों कंकाल कैसे? #shorts |
| 5 | Underground Temples | भारत के भूमिगत मंदिर — चट्टान के नीचे छिपा इतिहास | ज़मीन के नीचे छिपा है पूरा मंदिर शहर? #shorts |

## Episode 2 — Kailasa Temple (Ellora Cave 16)

```
playlist/unsolved-ep2/
  short/script.md, voice-script.txt      ← 6 scenes, ~68s
  full/script.md, voice-script.txt       ← 9 narration blocks, ~5:20
  short-cinematic/scenes.json            ← dark mystery FX map
  full-cinematic/scenes.json             ← 10-scene dark mystery map
assets/unsolved-ep2-short/  ← 6 vertical images
assets/unsolved-ep2-full/   ← 10 landscape images
audio/unsolved-ep2-short/   ← 6 clips + master, SAME narrator voice as Ep 1
audio/music/cavern-bed.wav  ← new minor-key stone-temple bed (make_music --variant cavern)
video/unsolved-ep2/kailasa-short.mp4  ← 1080×1920, 67.6s, 26 MB, −15.8 LUFS ✅
video/unsolved-ep2/kailasa-full.mp4   ← 1920×1080, 191.1s, 46 MB, −15.7 LUFS ✅
docs/unsolved-ep2-preview.html        ← Ep 2 watch page
docs/unsolved-ep2-upload-pack.md      ← Ep 2 titles / description / chapters
```

**Mystery FX added to `tools/make_cinematic.py`** (opt-in per scene):
`shafts` god-rays, `flicker` torch breathing, `letters` drifting Devanagari glyphs,
`darkness` shadow crush, `push` accelerating zoom onto a detail, plus a new
`sparks` particle type and a shadowed brand tag.

Render:
```bash
python tools/make_music.py --out audio/music/cavern-bed.wav --seconds 45 --variant cavern --root 82
FACTS_BRAND="UNSOLVED MYSTERIES OF INDIA" python tools/make_cinematic.py \
  --scenes playlist/unsolved-ep2/short-cinematic/scenes.json --out video/unsolved-ep2/kailasa-short.mp4
```

**Status:** Episode 1 COMPLETE — one narrator voice (user-selected), single video per format: Short 63.7s (1080×1920) + Full 5:01 (1920×1080), both loudness-normalized to −15.7 LUFS. Episodes 2–5 planned.

## Episode 3 — Nalanda (महाविहार)

```
playlist/unsolved-ep3/
  short/script.md, voice-script.txt      ← 6 scenes, ~67s
  full/script.md, voice-script.txt       ← 10 narration blocks, 3:30
  short-cinematic/scenes.json            ← ash/brick/ember mystery map
assets/unsolved-ep3-short/  ← 6 vertical images
assets/unsolved-ep3-full/   ← 10 landscape images
audio/unsolved-ep3-short/   ← 6 clips + master, SAME narrator voice as Ep 1–2
video/unsolved-ep3/nalanda-short.mp4  ← 1080×1920, 67.4s, 28 MB, −16.7 LUFS ✅
video/unsolved-ep3/nalanda-full.mp4   ← 1920×1080, 210.1s, 53 MB, −16.7 LUFS ✅
docs/unsolved-ep3-preview.html        ← Ep 3 watch page
docs/unsolved-ep3-upload-pack.md      ← Ep 3 titles / description / chapters
```

**Mood:** ash, red brick, dusk and firelight. Ember drift, god-rays through broken walls,
drifting Devanagari glyphs on the library/library-loss beats, torch flicker on the fire scene.

**Accuracy framing:** student/teacher counts from Xuanzang & Yijing; Dharmaganja's three
buildings and the nine-storey Ratnodadhi are tradition; the 90-lakh manuscript figure is
tradition, explicitly flagged in the narration; the c.1190s attack is recorded by Minhaj-i-Siraj,
while "burned for months" is later legend; decline is presented as gradual (patronage, trade
routes, political shifts), with the fire as the ending and not the cause.

## Episode 4 — Roopkund (स्केलेटन लेक)

```
playlist/unsolved-ep4/
  short/script.md, voice-script.txt      ← 6 scenes, 1:10
  full/voice-script.txt                  ← 10 narration blocks, 3:15
  short-cinematic/scenes.json            ← ice/bone/lab mystery map
  full-cinematic/scenes.json             ← 10-scene map
assets/unsolved-ep4-short/  ← 6 vertical images
assets/unsolved-ep4-full/   ← 10 landscape images
audio/unsolved-ep4-short/   ← 6 clips + master, SAME narrator voice as Ep 1–3
audio/unsolved-ep4-full/    ← 10 clips + master (180.4s)
video/unsolved-ep4/roopkund-short.mp4  ← 1080×1920, 70.1s, 28 MB, −16.7 LUFS ✅
video/unsolved-ep4/roopkund-full.mp4   ← 1920×1080, 194.8s, 49 MB, −16.4 LUFS ✅
docs/unsolved-ep4-upload-pack.md       ← titles / chapters / guardrails
```

**Accuracy framing:** 2004 radiocarbon + 2019 ancient-DNA work = multiple deposition events
(9th c. and 16th–17th c.). Anayoda is legend. Hailstone trauma is the leading hypothesis of one
study, with weapon trauma competing — both are presented as interpretations.

## Episode 5 — The Temples That Were Dug Downward
Rock-cut / monolithic architecture: why Indian builders cut *down* into the mountain instead of building up.

| Format | File | Length | Size |
|---|---|---|---|
| Short (9:16) | `video/unsolved-ep5/underground-short.mp4` | 1:01.7 | 25 MB |
| Full (16:9) | `video/unsolved-ep5/underground-full.mp4` | 3:20.2 | 47 MB |

**Sites:** Ellora (Kailasa, Cave 16), Ajanta, Badami, Udayagiri Varaha cave, Mamallapuram Pancha Rathas.
**Open questions:** how a top-down excavation was planned with no room for correction; why the Pancha
Rathas were abandoned mid-carving; no surviving plan, drawing or specification for any of it.
**Audio:** −16.5 LUFS, 0 clipped, clean cavern bed.
**Pack:** `docs/unsolved-ep5-upload-pack.md`
