# Mahabharat Production Guide — brag + OmniVoice + VoiceStudio

**Rendered:** Ep01 Short + Full and Ep02 Full are available in `video/mahabharat/` (single selected feminine narrator approximations; exact Samudragupta voice clone remains optional). Ep02 Short script and scene plan are updated; narration/render are pending.
**Playlist:** `docs/mahabharat-playlist-30.md` (all 30 episodes, 5 seasons)

---

## 1. Video engine — brag

**Repo:** https://github.com/latent-spaces/brag — *"You built it. Now brag. Turn the project you just created into a short, shareable launch video with one command."*
**In this repo:** `tools/make_video.py` is the headless brag composition step — story (scenes.json) + visuals (images, continuous Ken Burns) + voice (WAVs) + captions (Devanagari drawtext) + mix (ffmpeg) → MP4.

```bash
pip install pillow imageio-ffmpeg numpy soundfile scipy
FACTS_BRAND="महाभारत की अनकही कथा" python tools/make_video.py \
  --scenes playlist/mahabharat-ep01/full/scenes.json \
  --out video/mahabharat/ep01-full-hindi.mp4
FACTS_BRAND="महाभारत की अनकही कथा" python tools/make_video.py \
  --scenes playlist/mahabharat-ep01/short/scenes.json \
  --out video/mahabharat/ep01-short-hindi.mp4
```

**Continuous motion (no paused images):** every scene has `"motion"` — `zoom_in`, `zoom_out`, `pan_left`, `pan_right`, `pan_up`, `pan_down`, `drift`. Renderer runs it for full scene duration. Alternate motions scene-to-scene.

---

## 2. Voice — current Ep01 render

The current Short and Full use one selected feminine narrator voice throughout. Scene WAVs are in `audio/mahabharat-ep01-short-narrator/` and `audio/mahabharat-ep01-full-narrator/`.

This is the approved approximation, not the exact Samudragupta narrator clone. To clone from `audio/ep2-short/01-narrator.wav` with OmniVoice, see `docs/mahabharat-samudragupta-voice.md` and run it on a machine with model access.

`tools/generate_voice_omnivoice.py` also retains the 12-speaker Mahabharat cast for future multi-voice episodes; see `docs/mahabharat-playlist-30.md`.

---

## 3. Voice — VoiceStudio (GUI alternative)

**Repo:** https://github.com/debpalash/voicestudio — open-source, fully-local ElevenLabs alternative (voice cloning, voice design, dubbing, audiobooks in 646 languages). Same OmniVoice under the hood.

1. Install VoiceStudio (installer / DMG / brew — see repo README).
2. Launch → Model Manager → download OmniVoice models.
3. Voice Design → create 12 presets from casting table (or Voice Clone from a sample).
4. Import `playlist/mahabharat-ep01/full/voice-script.txt` → assign voices per `[TAG]` → Narrate (batch) → Export WAV to `audio/mahabharat-ep01-full-narrator/`.
5. Repeat for `short/voice-script.txt` → `audio/mahabharat-ep01-short-narrator/`.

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

## 5. Exact voice cloning (optional)

The Short and Full renders can use the selected feminine narration available in Arena. Exact cloning from the Samudragupta WAV requires OmniVoice weights from Hugging Face and must run on a machine with model access; instructions are in `docs/mahabharat-samudragupta-voice.md`.

---

## 6. Checklist — Ep01

- [x] Playlist (30 episodes, 5 seasons) — `docs/mahabharat-playlist-30.md`
- [x] Short script + voice-script + scenes + storyboard — `playlist/mahabharat-ep01/short/`
- [x] Full script + voice-script + scenes + storyboard — `playlist/mahabharat-ep01/full/`
- [x] 8 images — `assets/mahabharat-ep01/`
- [x] Continuous motion in renderer — `tools/make_video.py` (`motion` field)
- [x] Multi-voice cast (12 speakers) — `tools/generate_voice_omnivoice.py`
- [x] Single selected feminine narrator approximation — WAVs in `audio/mahabharat-ep01-{short,full}-narrator/`
- [x] Rendered Short + Full MP4s in `video/mahabharat/`
- [ ] Optional: exact Samudragupta voice clone with OmniVoice
- [ ] Upload: Playlist = Mahabharat Ke Ankahe Facts · Altered/synthetic: YES
