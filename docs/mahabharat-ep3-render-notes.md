# Mahabharat Episode 3 — production notes

This episode follows the playlist-wide standard in `playlist/mahabharat/CREATIVE-GUIDELINES.md`.

- The Short has eight moving shots and the Full has twenty-two, approximately 5–7 seconds each. Each shot zooms in and out with gentle drift; interior transitions are cuts without fades to black.
- Images are AI-generated dramatic interpretations, with a few backgrounds and characters reused from Episodes 1 and 2. They are not historical photographs.
- Narration uses the user's selected Arena narrator voice; Shantanu uses the second selected voice. His dialogue is invented for this retelling, not a verbatim quotation. The voice preview is `audio/preview/mahabharat-ep3-voices.wav`.
- The captions are estimated from each clip's transcript and timing, not word-level forced alignment. The final mix is built from the rendered scene-timed narration so picture cuts do not shift speech.
- This is the repository's headless Brag-inspired renderer, not the original Brag CLI. Speech is from Arena, not OmniVoice or VoiceStudio.

## Final checks

| Version | Duration | Dimensions | Integrated loudness | True peak |
|---|---:|---:|---:|---:|
| Short | 44.89 s | 1080×1920 | −16.7 LUFS | −1.4 dBFS |
| Full | 125.13 s | 1920×1080 | −16.8 LUFS | −1.2 dBFS |

Both final files decoded completely; no black intervals longer than 0.06 seconds were detected. The Full has 21 detected image cuts (22 shots); the first shot of each final video was checked for zoom in followed by zoom out. Sampled narration-to-dry-render lag was approximately 0.005 seconds, and decoded 22.05 kHz audio samples did not reach full scale. These numerical checks do not replace listening for unwanted noise. All nine caption and motion tests passed.

## Rebuild

```bash
.venv/bin/python tools/caption_scenes.py playlist/mahabharat/ep3/short-cinematic/scenes.json
.venv/bin/python tools/caption_scenes.py playlist/mahabharat/ep3/full-cinematic/scenes.json
mkdir -p .arena
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep3/short-cinematic/scenes.json \
  --out .arena/mahabharat-ep3-short-raw.mp4
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep3/full-cinematic/scenes.json \
  --out .arena/mahabharat-ep3-full-raw.mp4
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep3-short-raw.mp4 \
  audio/mahabharat-ep3-short/master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep3/bhishma-short.mp4 --music 0.14
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep3-full-raw.mp4 \
  audio/mahabharat-ep3-full/master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep3/bhishma-full.mp4 --music 0.14 --loudness -16
```

English descriptions and the verified chapters are in `docs/mahabharat-ep3-upload-pack.md`. Run the caption and motion tests with:

```bash
.venv/bin/python -m unittest discover -s tests -v
```
