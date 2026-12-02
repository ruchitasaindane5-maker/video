# video

AI-assisted Indian-history video production packs — scripts, storyboards,
multi-voice narration, images, procedural animation, and rendered MP4s.

## Playlists

### 1. Unsolved Mysteries of India (new)
**Episode 1 — Lost Saraswati River** · 3-voice Hindi storytelling
(NARRATOR / HISTORIAN / SAGE)

| | File |
|---|---|
| Full (16:9, 5:38) | `video/unsolved-ep1/saraswati-full-hindi.mp4` |
| Short — animated (9:16, 71.8s) | `video/unsolved-ep1/saraswati-short-animated.mp4` |
| Short — Ken Burns (9:16, 71.8s) | `video/unsolved-ep1/saraswati-short-hindi.mp4` |
| Audio previews | `audio/preview/unsolved-ep1-short-preview.mp3`, `audio/preview/unsolved-ep1-full-preview.mp3` |
| Preview room | `docs/unsolved-ep1-preview.html` |
| Playlist index | `playlist/Unsolved_Mysteries_of_India.md` |
| Upload pack | `docs/unsolved-ep1-upload-pack.md` |
| Brag plans | `brag-output-unsolved-short/`, `brag-output-unsolved-full/` |

Upcoming: Kailasa Temple · Nalanda · Roopkund Skeleton Lake · Underground Temples.

### 2. The Untold Story of Samudragupta
6 episodes, each with a full video + short — see `playlist/The_Untold_Story_of_Samudragupta.md`.

### 3. Bharat ke Ankahe Facts
Daily fact shorts — see `docs/fact-shorts-calendar.md`.

## Pipeline

- **Video plan/composition:** [brag](https://github.com/latent-spaces/brag)
  (`brag-output-*/brag-plan.md`, headless renderer `tools/make_video.py`).
- **Natural voices:** [OmniVoice](https://github.com/k2-fsa/OmniVoice) via
  `tools/generate_voice_omnivoice.py`, or
  [VoiceStudio](https://github.com/debpalash/voicestudio) GUI.
- **Offline fallback TTS:** `tools/generate_voice_local.py` (espeak-ng).
- **Music:** `tools/make_music.py` (procedural royalty-free tanpura/mystery beds).
- **Animation:** `tools/make_mystery_anim.py` (procedural 2D, no GPU).
- **Audit:** `tools/audit_media.py` → `docs/unsolved-ep1-audit-report.md`
  (246 assets, 0 issues).

See `tools/README.md` for full commands.
