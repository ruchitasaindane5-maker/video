# Mahabharat Episode 2 — production notes

The playlist-wide creative requirements are in `playlist/mahabharat/CREATIVE-GUIDELINES.md`. Episode 2 introduces the reusable multi-shot rendering mode:

- The Short has nine shots and the Full has nineteen, each approximately 4–7 seconds. Every shot completes a smooth zoom-in/zoom-out cycle with gentle drift; neighboring shots start in alternating directions. Interior transitions are cuts without fades to black.
- Several shots reuse Episode 1 backgrounds or are reframings of Episode 2 artwork. They are AI-generated dramatic interpretations, not historical photographs.
- Hindi speech uses the user's selected Arena narrator and Shantanu voices. Shantanu's dialogue is invented for the retelling, not a verbatim scriptural quotation. The combined preview is `audio/preview/mahabharat-ep2-voices.wav`.
- Scene captions are generated from the transcript and estimated clip timings; they are not word-level forced alignment. The finished mix is made from the rendered, scene-timed narration so picture changes do not shift the speech.
- The renderer is the repository's headless Brag-inspired workflow; it does not invoke the original Brag CLI. The speech is from Arena, not OmniVoice or VoiceStudio.

## Rebuild

```bash
.venv/bin/python tools/caption_scenes.py playlist/mahabharat/ep2/short-cinematic/scenes.json
.venv/bin/python tools/caption_scenes.py playlist/mahabharat/ep2/full-cinematic/scenes.json
mkdir -p .arena
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep2/short-cinematic/scenes.json \
  --out .arena/mahabharat-ep2-short-raw.mp4
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep2/full-cinematic/scenes.json \
  --out .arena/mahabharat-ep2-full-raw.mp4
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep2-short-raw.mp4 \
  audio/mahabharat-ep2-short/master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep2/devavrata-short.mp4 --music 0.14
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep2-full-raw.mp4 \
  audio/mahabharat-ep2-full/master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep2/devavrata-full.mp4 --music 0.14
```

The English upload copy and verified chapters are in `docs/mahabharat-ep2-upload-pack.md`. Tests, including an actual render proving the zoom reverses and shots change without interrupting audio:

```bash
.venv/bin/python -m unittest discover -s tests -v
```
