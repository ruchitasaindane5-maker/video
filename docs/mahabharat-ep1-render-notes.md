# Mahabharat Episode 1 — production notes

- The Short uses the user's selected Hindi narrator voice. The Full also uses the user's second selected voice for Shantanu's line. The voices were generated with Arena's speech tool, **not** with OmniVoice or VoiceStudio.
- The visuals are AI-generated dramatic interpretations rather than historical photographs. The first seven children and the eighth are distinct: Devavrata is the **eighth** son.
- The headless, brag-inspired composition pipeline is `tools/make_video.py`. It uses FFmpeg for continuous pan/zoom, scene transitions, the narration, and HarfBuzz-shaped Devanagari text; it does not invoke the original `brag` CLI.
- The scene files contain the exact transcript for each WAV. `tools/caption_scenes.py` divides each clip into readable captions and estimates timings based on text length; it is **not** forced alignment. Review the generated cues if exact word-level sync is required.
- Render without a music key in the scene configuration. `tools/master_render_audio.py` extracts narration from the dry edit so the final mix preserves its actual per-scene timing, then applies the project's band-limited music and loudness chain. Concatenating the original clips without scene holds would cause the speech to drift ahead of the pictures.

## Rebuild

From the repository root, install `requirements.txt` into `.venv` if needed:

```bash
.venv/bin/python tools/caption_scenes.py playlist/mahabharat/ep1/short-cinematic/scenes.json
.venv/bin/python tools/caption_scenes.py playlist/mahabharat/ep1/full-cinematic/scenes.json

mkdir -p .arena
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep1/short-cinematic/scenes.json \
  --out .arena/mahabharat-ep1-short-raw.mp4
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep1/full-cinematic/scenes.json \
  --out .arena/mahabharat-ep1-full-raw.mp4

.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep1-short-raw.mp4 \
  audio/mahabharat-ep1-short/master.wav audio/music/cavern-bed.wav \
  video/mahabharat-ep1/shantanu-short.mp4 --music 0.10
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep1-full-raw.mp4 \
  audio/mahabharat-ep1-full/master.wav audio/music/cavern-bed.wav \
  video/mahabharat-ep1/shantanu-full.mp4 --music 0.10
```

The voice preview is `audio/preview/mahabharat-shantanu-dialogue.wav`. The upload descriptions and chapters are in `docs/mahabharat-ep1-upload-pack.md`.

```bash
.venv/bin/python -m unittest discover -s tests -p 'test_caption_scenes.py' -v
```
