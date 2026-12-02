# Unsolved Mysteries of India — YouTube Playlist

**Channel Playlist Name:** `Unsolved Mysteries of India`
**Language:** शुद्ध Hindi (Devanagari) — 3 storytelling voices (NARRATOR / HISTORIAN / SAGE)
**Format:** 1 Full Video (16:9, ~8 min) + 1 YouTube Short (9:16, ~60 sec) per episode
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
  short/scenes.json         ← image+audio+caption render map (Ken Burns)
  full/script.md            ← ~8 min full script (9 chapters)
  full/storyboard.md        ← chapter shot list + B-roll + timing
  full/voice-script.txt     ← 18 lines, 3 voices
  full/scenes.json          ← full render map
  anim/scenes.json          ← 6 procedural animation scenes for the Short
assets/unsolved-ep1-short/  ← 6 vertical AI images (9:16)
assets/unsolved-ep1-full/   ← 9 landscape images (16:9)
audio/unsolved-ep1-short/   ← 8 voice clips (Arena TTS preview + local fallback)
audio/unsolved-ep1-full/    ← 18 voice clips (local fallback multi-voice)
audio/music/                ← procedural tanpura / mystery beds (royalty-free)
audio/preview/unsolved-ep1-*.mp3 ← combined audio previews
video/unsolved-ep1/         ← rendered MP4s (animated short + full)
brag-output-unsolved-*/     ← brag plans + share copy
```

### Render

```bash
# 1) Natural human voices (choose ONE)
#    A. OmniVoice (recommended, free, local, 600+ languages)
pip install omnivoice torch torchaudio soundfile
python tools/generate_voice_omnivoice.py \
  --script playlist/unsolved-ep1/short/voice-script.txt --out audio/unsolved-ep1-short
python tools/generate_voice_omnivoice.py \
  --script playlist/unsolved-ep1/full/voice-script.txt --out audio/unsolved-ep1-full

#    B. VoiceStudio GUI (same OmniVoice engine) — see tools/README.md
#    C. Offline fallback in this sandbox (espeak-ng; robotic, for previews)
python tools/generate_voice_local.py \
  --script playlist/unsolved-ep1/short/voice-script.txt --out audio/unsolved-ep1-short

# 2) Video — Ken Burns slideshow + captions + music (brag "composition")
python tools/make_video.py --scenes playlist/unsolved-ep1/short/scenes.json \
  --out video/unsolved-ep1/saraswati-short-hindi.mp4
python tools/make_video.py --scenes playlist/unsolved-ep1/full/scenes.json \
  --out video/unsolved-ep1/saraswati-full-hindi.mp4

# 3) Animated short (procedural 2D motion, no GPU)
python tools/make_mystery_anim.py --scenes playlist/unsolved-ep1/anim/scenes.json \
  --out video/unsolved-ep1/saraswati-short-animated.mp4

# 4) Music beds (royalty-free, generated)
python tools/make_music.py --out audio/music/tanpura-drone.wav --seconds 48
python tools/make_music.py --out audio/music/mystery-bed.wav --seconds 48 --root 98
```

### Voice casting (storytelling)

| Speaker | Role | OmniVoice instruct |
|---|---|---|
| NARRATOR | warm cinematic lead | male, middle-aged, low pitch, warm, gentle, Indian accent, storytelling |
| HISTORIAN | measured researcher | female, middle-aged, clear, articulate, measured, Indian accent, historian |
| SAGE | ancient contemplative | male, elderly, low pitch, deep, regal, slow, Indian accent, ancient orator |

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

**Status:** Episode 1 COMPLETE (scripts, images, animation, audio previews, rendered short + full). Episodes 2–5 planned.
