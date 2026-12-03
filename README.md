# video

AI-assisted Indian-history video production packs — scripts, storyboards,
multi-voice narration, images, procedural animation, and rendered MP4s.

## Playlists

### 1. Unsolved Mysteries of India (new)
**Episode 1 — Lost Saraswati River** · 3-voice Hindi storytelling
(NARRATOR / HISTORIAN / SAGE)

| | File |
|---|---|
| Full (16:9) | `video/unsolved-ep1/saraswati-full.mp4` |
| Short (9:16) | `video/unsolved-ep1/saraswati-short.mp4` |
| Audio previews (3 distinct voices) | `audio/preview/unsolved-ep1-short-preview.mp3`, `audio/preview/unsolved-ep1-full-preview.mp3` |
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
- **Natural voices:** `tools/generate_voice_multivoice.py` — three genuinely
  different neural speakers (Rohan, Priyamvada, Amit), offline. Production:
  [OmniVoice](https://github.com/k2-fsa/OmniVoice) via
  `tools/generate_voice_omnivoice.py`, or
  [VoiceStudio](https://github.com/debpalash/voicestudio) GUI.
- **Video:** `tools/make_cinematic.py` — AI images with continuous animation
  (Ken Burns drift, particles, fog, light sweep, water shimmer, grain). One
  Short + one Full video, no duplicate formats.
- **Music:** `tools/make_music.py` (procedural royalty-free tanpura/mystery beds).
- **Audit:** `tools/audit_media.py` → `docs/unsolved-ep1-audit-report.md`
  (246 assets, 0 issues).

See `tools/README.md` for full commands.
