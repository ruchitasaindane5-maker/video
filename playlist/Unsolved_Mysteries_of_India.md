# Unsolved Mysteries of India — YouTube Playlist

**Channel Playlist Name:** `Unsolved Mysteries of India`
**Language:** शुद्ध Hindi (Devanagari) — 3 storytelling voices (NARRATOR / HISTORIAN / SAGE)
**Format:** 1 Full Video (16:9) + 1 YouTube Short (9:16) per episode — one video each, no duplicates
**Brand tag:** `UNSOLVED MYSTERIES OF INDIA`

> New playlist, separate from *The Untold Story of Samudragupta* and *Bharat ke Ankahe Facts*.
> Production pack: scripts + storyboards + voice-scripts + images + animation +
> multi-voice audio previews + rendered videos + brag plans.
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
  short/voice-script.txt    ← [SAGE]/[NARRATOR]/[HISTORIAN] multi-voice script
  short-cinematic/scenes.json ← Short render map (AI images + continuous FX)
  full/script.md            ← full script (9 chapters)
  full/storyboard.md        ← chapter shot list + B-roll + timing
  full/voice-script.txt     ← 18 lines, 3 distinct voices
  full-cinematic/scenes.json ← Full render map (AI images + continuous FX)
assets/unsolved-ep1-short/  ← 6 vertical AI images (9:16)
assets/unsolved-ep1-full/   ← 9 landscape images (16:9, AI + procedural stills)
audio/unsolved-ep1-short/   ← 8 voice clips, 3 distinct speakers (Rohan/Priyamvada/Amit)
audio/unsolved-ep1-full/    ← 18 voice clips, 3 distinct speakers
audio/music/                ← procedural tanpura / mystery beds (royalty-free)
audio/preview/unsolved-ep1-*.mp3 ← combined multi-voice audio previews
video/unsolved-ep1/         ← saraswati-short.mp4 (9:16) + saraswati-full.mp4 (16:9); images + continuous FX
brag-output-unsolved-*/     ← brag plans + share copy + posters
```

### Quick Start — render the videos

```bash
# 1) TRUE multi-voice TTS (3 different people, offline neural)
pip install piper-tts soundfile numpy scipy
python tools/generate_voice_multivoice.py \
  --script playlist/unsolved-ep1/short/voice-script.txt --out audio/unsolved-ep1-short
python tools/generate_voice_multivoice.py \
  --script playlist/unsolved-ep1/full/voice-script.txt  --out audio/unsolved-ep1-full

#    Production masters: OmniVoice (tools/generate_voice_omnivoice.py)
#    or VoiceStudio GUI — same 3 characters, higher quality.

# 2) Music beds (royalty-free, generated)
python tools/make_music.py --out audio/music/tanpura-drone.wav --seconds 48
python tools/make_music.py --out audio/music/mystery-bed.wav --seconds 48 --root 98

# 3) ONE video per format — AI images + CONTINUOUS animation (no slideshow,
#    no separate animation-vs-image duplicates)
python tools/make_cinematic.py \
  --scenes playlist/unsolved-ep1/short-cinematic/scenes.json \
  --out video/unsolved-ep1/saraswati-short.mp4
python tools/make_cinematic.py \
  --scenes playlist/unsolved-ep1/full-cinematic/scenes.json \
  --out video/unsolved-ep1/saraswati-full.mp4
```

### Voice casting (storytelling)

| Speaker | Offline voice model | Role | OmniVoice instruct (production) |
|---|---|---|---|
| NARRATOR | Rohan (hi_IN) | warm cinematic lead | male, middle-aged, low pitch, warm, gentle, Indian accent, storytelling |
| HISTORIAN | Priyamvada (hi_IN) | measured researcher | female, middle-aged, clear, articulate, measured, Indian accent, historian |
| SAGE | Amit (hi_IN) | ancient contemplative | male, elderly, low pitch, deep, slow, contemplative, Indian accent, ancient sage |

**Three genuinely different speakers** — not one voice with tone/pitch changes.
`tools/generate_voice_multivoice.py` downloads the models once to
`~/.cache/unsolved-voices/` (outside the repo) and synthesizes offline.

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
| 2 | Kailasa Temple | कैलाश मंदिर — पहाड़ को काटकर बना एकल-शिला आश्चर्य | एक ही चट्टान से बना इतना बड़ा मंदिर कैसे? #shorts |
| 3 | Nalanda | नालंदा विश्वविद्यालय — जलाया किसने, और क्यों? | नालंदा के 90 लाख ग्रंथ कहाँ गए? #shorts |
| 4 | Roopkund | रूपकुंड Skeleton Lake — 800 कंकालों का राज़ | बर्फ़ीली झील में सैकड़ों कंकाल कैसे? #shorts |
| 5 | Underground Temples | भारत के भूमिगत मंदिर — चट्टान के नीचे छिपा इतिहास | ज़मीन के नीचे छिपा है पूरा मंदिर शहर? #shorts |

**Status:** Episode 1 COMPLETE (scripts, images, 3 distinct voices, continuous cinematic animation, audio previews, one Short + one Full). Episodes 2–5 planned.
