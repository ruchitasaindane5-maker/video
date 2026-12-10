# 🕰️🚀 Time Travel Adventures — Series Bible

**समय की अनोखी यात्रा** | 20 Episodes | Hindi | YouTube Shorts (9:16) + Full (16:9)

## Main Cast (identical across all 20 episodes)

| Character | Design lock |
|---|---|
| **AARAV** | 20-year-old Indian boy, black hair, expressive brown eyes, blue jacket + black jeans. Curious, adventurous. Young Indian male voice. |
| **ANAYA** | 21-year-old Indian girl, long black hair, intelligent + courageous. Young Indian female voice. |
| **TIKO** | Small futuristic AI robot, expressive eyes, floats, friendly robotic voice. Operates the time machine. |
| **NARRATOR** | Deep cinematic male Hindi narrator. |

Character references (user-selected): `assets/timetravel/characters/aarav-v2.png` (option 2), `anaya-v2.png` (option 1), `tiko.png`. Earlier options kept as `aarav.png`, `anaya.png`.

Voice locks (user-selected): Aarav `voice-09`, Anaya `voice-07`, Tiko `voice-03`, Narrator `voice-00` (auto-assigned, re-audition if needed). Previews: `audio/timetravel/preview/*.mp3`. Animated preview: `video/timetravel/ep01-preview-10s.mp4`.
Every scene prompt must reuse these references (image-to-video / character-lock) so faces never drift.

## 20 Episodes

| # | Title | Era / Setting | Historical anchor (FACT) vs fiction |
|---|---|---|---|
| 1 | What If You Woke Up 1,000 Years Ago? | 1026 CE, Chola village near Thanjavur | FACT: Brihadeeswara Temple (1010 CE), Chola navy, paddy farming. FICTION: time-machine malfunction. |
| 2 | A Boy Meets Emperor Ashoka | 3rd century BCE, Pataliputra | FACT: Ashoka's edicts, Kalinga war remorse. FICTION: time travel. |
| 3 | Trapped in the Dinosaur World | Cretaceous, ~66M years ago | FACT: dinosaurs, no humans. FICTION: time machine. |
| 4 | A Journey to Ancient Egypt | ~1279 BCE, New Kingdom | FACT: Ramesses II, pyramids, Nile. FICTION: time travel. |
| 5 | A Journey to the Year 3000 | Future | FICTION: future tech. |
| 6 | Trapped in a Medieval Battlefield | 12th century Europe | FACT: knights, castles. FICTION: time travel. |
| 7 | A Journey on the Titanic | 1912 | FACT: RMS Titanic voyage. FICTION: time travel. |
| 8 | Life in the Indus Valley Civilization | ~2600 BCE, Mohenjo-daro | FACT: grid streets, Great Bath. FICTION: time travel. |
| 9 | 10,000 Years Into the Future | Far future | FICTION. |
| 10 | Meeting Chandragupta Maurya | 4th century BCE | FACT: Maurya Empire, Chanakya. FICTION: time travel. |
| 11 | Surviving the Ice Age | ~20,000 BCE | FACT: glaciers, megafauna. FICTION: time travel. |
| 12 | A Journey to Ancient China | Tang dynasty | FACT: Tang culture, silk road. FICTION: time travel. |
| 13 | Trapped in Pompeii | 79 CE, Vesuvius eruption | FACT: eruption date. FICTION: time travel. |
| 14 | Witnessing the First Moon Landing | 1969 | FACT: Apollo 11. FICTION: time travel. |
| 15 | A Day in Ancient Rome | 1st century CE | FACT: forum, legions. FICTION: time travel. |
| 16 | The Search for a Lost Ancient Treasure | Mixed eras | FICTION adventure. |
| 17 | Journey to the Lost City of Atlantis | Mythic | MYTH vs FACT labelled. |
| 18 | Meeting Nikola Tesla | 1890s, New York | FACT: Tesla's inventions. FICTION: time travel. |
| 19 | A Journey to the End of the Universe | Deep space | FACT: cosmology. FICTION: time travel. |
| 20 | The Time Machine That Cannot Return | Finale | FICTION. |

## Production pipeline — honest evaluation

| Repo | What it does | Verdict for this series |
|---|---|---|
| [Wan2.1](https://github.com/Wan-Video/Wan2.1) (Alibaba) | Text/image-to-video, open weights | Best open option for moving scenes. Needs 24GB+ VRAM GPU. Cannot run in this sandbox (no GPU, 3.8GB RAM). Run on user's PC / cloud GPU. |
| [MimicMotion](https://github.com/Tencent/MimicMotion) | Pose-driven human motion transfer | Good for walk/run cycles from a reference pose. Needs GPU. Same constraint. |
| [LivePortrait](https://github.com/KwaiVGI/LivePortrait) | Portrait facial animation | Good for close-up talking shots. Needs GPU. |
| [MuseTalk](https://github.com/TMElyralab/MuseTalk) | Real-time lip sync | Use for dialogue shots after voice is final. Needs GPU. |
| [ComfyUI](https://github.com/comfyanonymous/ComfyUI) | Node workflow UI | Orchestrates the above. Needs GPU machine. |
| [OmniVoice](https://github.com/k2-fsa/OmniVoice) | Zero-shot Hindi TTS (already in this repo) | ✅ Voice engine. Runs on CPU slowly / GPU fast. Already wired in `tools/generate_voice_omnivoice.py`. |
| [VoiceStudio](https://github.com/debpalash/voicestudio) | GUI for OmniVoice | ✅ Alternative for voice design on PC. |
| [brag](https://github.com/latent-spaces/brag) | Video composition/orchestration (see evaluation note) | ⚠️ Not an animation engine. This repo already uses its "composition" pattern headlessly via `tools/make_video.py`. Not suitable as the 3D animator — use Wan2.1 + ComfyUI instead. |

**Bottom line:** True photoreal 3D + lip-sync (Wan2.1/MimicMotion/MuseTalk) requires a GPU machine (user's PC or cloud GPU). This sandbox has no GPU and no Blender, so full 3D renders cannot be produced here. What IS produced here: scripts, character locks, scene prompts, Hindi voices, and a moving-character animated preview (puppet-rig renderer `tools/make_puppet.py` extended for Time Travel) so you can approve style, story and voices before GPU rendering.

## Workflow per episode
1. Script (short + full) → 2. Character refs → 3. Scene prompts → 4. Voice (OmniVoice) → 5. Animated preview (10s) → **APPROVAL** → 6. GPU 3D render (Wan2.1/ComfyUI + MuseTalk lip-sync) → 7. Subtitles, SFX, music → 8. YouTube pack.

> Rule: Episode N+1 starts only after Episode N is approved.
