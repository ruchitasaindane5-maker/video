# Mahabharat Production Guide — brag + OmniVoice + VoiceStudio

**Ep01 ready:** `playlist/mahabharat-ep01/` (short + full) + `assets/mahabharat-ep01/` (8 images generated)
**Playlist:** `docs/mahabharat-playlist-30.md` (all 30 episodes, 5 seasons)

---

## 1. Video engine — brag

**Repo:** https://github.com/latent-spaces/brag — *"You built it. Now brag. Turn the project you just created into a short, shareable launch video with one command."*
**In this repo:** `tools/make_video.py` is the headless brag composition step — story (scenes.json) + visuals (images, continuous Ken Burns) + voice (WAVs) + captions (Devanagari drawtext) + mix (ffmpeg) → MP4.

```bash
pip install pillow imageio-ffmpeg numpy soundfile scipy
FACTS_BRAND="MAHABHARAT KE ANKAHE FACTS" python tools/make_video.py \
  --scenes playlist/mahabharat-ep01/full/scenes.json \
  --out video/mahabharat/ep01-full-hindi.mp4
FACTS_BRAND="MAHABHARAT KE ANKAHE FACTS" python tools/make_video.py \
  --scenes playlist/mahabharat-ep01/short/scenes.json \
  --out video/mahabharat/ep01-short-hindi.mp4
```

**Continuous motion (no paused images):** every scene has `"motion"` — `zoom_in`, `zoom_out`, `pan_left`, `pan_right`, `pan_up`, `pan_down`, `drift`. Renderer runs it for full scene duration. Alternate motions scene-to-scene.

---

## 2. Voice — OmniVoice (CLI)

**Repo:** https://github.com/k2-fsa/OmniVoice — High-Quality Voice Cloning TTS for 600+ Languages (zero-shot, voice design + cloning).

```bash
pip install omnivoice torch torchaudio soundfile
# First run downloads k2-fsa/OmniVoice weights from Hugging Face Hub (~GBs) — needs HF access + GPU
python tools/generate_voice_omnivoice.py \
  --script playlist/mahabharat-ep01/full/voice-script.txt \
  --out audio/mahabharat-ep01-full --language Hindi
python tools/generate_voice_omnivoice.py \
  --script playlist/mahabharat-ep01/short/voice-script.txt \
  --out audio/mahabharat-ep01-short --language Hindi
```

Output: one WAV per `[TAG]` line (`01-narrator.wav`, `02-shantanu.wav`, …) + `master.wav`. Filenames match `scenes.json` audio lists.

**Multi-voice cast (12 speakers, in `tools/generate_voice_omnivoice.py`):**
NARRATOR, SHANTANU, GANGA, BHISHMA, KRISHNA, DRAUPADI, ARJUNA, KARNA, YUDHISTHIRA, BHIMA, VIDURA, GANDHARI — each with its own OmniVoice `instruct` (voice design). See `docs/mahabharat-playlist-30.md` casting table.

---

## 3. Voice — VoiceStudio (GUI alternative)

**Repo:** https://github.com/debpalash/voicestudio — open-source, fully-local ElevenLabs alternative (voice cloning, voice design, dubbing, audiobooks in 646 languages). Same OmniVoice under the hood.

1. Install VoiceStudio (installer / DMG / brew — see repo README).
2. Launch → Model Manager → download OmniVoice models.
3. Voice Design → create 12 presets from casting table (or Voice Clone from a sample).
4. Import `playlist/mahabharat-ep01/full/voice-script.txt` → assign voices per `[TAG]` → Narrate (batch) → Export WAV to `audio/mahabharat-ep01-full/`.
5. Repeat for `short/voice-script.txt` → `audio/mahabharat-ep01-short/`.

---

## 4. Images — Ep01 (8 generated, in `assets/mahabharat-ep01/`)

| File | Scene | Motion (full) |
|---|---|---|
| `01-ganga-descend.jpg` | Hook — Ganga descending | zoom_out |
| `02-shantanu-hunt.jpg` | Shantanu hunting | pan_right |
| `03-ganga-woman.jpg` | Ganga as woman | zoom_in |
| `04-promise.jpg` | The promise | drift |
| `05-seven-sons.jpg` | Seven sons | pan_up |
| `06-bhishma-birth.jpg` | Eighth son Devavrata | zoom_in |
| `07-outro.jpg` | Ganga's farewell | pan_left |
| `08-hastinapur.jpg` | Hastinapur outro | zoom_out |

Same 8 images reused for Short (9:16 crop) + Full (16:9) — renderer crops/scales automatically. Style: cinematic ancient India, saffron + deep blue + gold.

**For Ep02–30:** copy Ep01 structure, generate 8 images per episode with same style prompt + episode-specific subject (prompts in each `storyboard.md`).

---

## 5. Why voice + render run on your PC (not this sandbox)

This sandbox has no GPU and Hugging Face is blocked, so OmniVoice weights cannot download/run here. Everything else is ready: scripts, voice-scripts, scenes, storyboards, images, upgraded tools. Run steps 2–3 + brag render on your PC (NVIDIA GPU recommended for OmniVoice).

---

## 6. Checklist — Ep01

- [x] Playlist (30 episodes, 5 seasons) — `docs/mahabharat-playlist-30.md`
- [x] Short script + voice-script + scenes + storyboard — `playlist/mahabharat-ep01/short/`
- [x] Full script + voice-script + scenes + storyboard — `playlist/mahabharat-ep01/full/`
- [x] 8 images — `assets/mahabharat-ep01/`
- [x] Continuous motion in renderer — `tools/make_video.py` (`motion` field)
- [x] Multi-voice cast (12 speakers) — `tools/generate_voice_omnivoice.py`
- [ ] Voice: OmniVoice CLI or VoiceStudio → `audio/mahabharat-ep01-{short,full}/`
- [ ] Render: brag step → `video/mahabharat/ep01-{short,full}-hindi.mp4`
- [ ] Upload: Playlist = Mahabharat Ke Ankahe Facts · Altered/synthetic: YES
