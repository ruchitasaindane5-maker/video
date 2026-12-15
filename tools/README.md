# tools/ — voice + render pipeline

## OmniVoice (primary voice engine)
https://github.com/k2-fsa/OmniVoice — zero-shot TTS, 600+ languages, voice design + cloning.

```bash
pip install omnivoice torch torchaudio soundfile
python tools/generate_voice_omnivoice.py \
  --script playlist/short/voice-script.txt --out audio/short
python tools/generate_voice_omnivoice.py \
  --script playlist/full/voice-script.txt  --out audio/full
```

Speaker → `instruct` (voice design):

| Speaker | Instruct |
|---|---|
| NARRATOR | male, middle-aged, low pitch, warm, gentle, Indian accent, storytelling |
| HARISENA | male, elderly, low pitch, deep, regal, slow, Indian accent, ancient orator |
| HISTORIAN | female, middle-aged, clear, articulate, measured, Indian accent, historian |

Language: `Hindi` (`--language`) — the scripts are Hinglish (Devanagari + Latin English),
Hindi is the base language. **Note:** first run downloads the `k2-fsa/OmniVoice` weights
from the Hugging Face Hub. If your network blocks huggingface.co, run on a machine with
Hub access, or use VoiceStudio.

## VoiceStudio (GUI alternative — also OmniVoice under the hood)
https://github.com/debpalash/voicestudio — desktop app (Win/macOS/Linux).

1. Install VoiceStudio (installer script / DMG / brew, see repo README).
2. Launch → Model Manager → download OmniVoice models.
3. Voice Design: create the three presets from the table above (or Voice Clone from a sample).
4. Import `playlist/<ep>/voice-script.txt` → Narrate (batch) → assign voices per `[SPEAKER]` tag → Export WAV to `audio/<ep>/`.
5. VoiceStudio also exposes a local API/MCP for automating this step.

## make_video.py — render (brag "composition" step, headless)
Ken Burns zoom + gold caption bar + scene audio + fades, concatenated to MP4 via ffmpeg
(imageio-ffmpeg). No browser required — used because this sandbox cannot run Hyperframes'
browser-based renderer.

```bash
pip install pillow imageio-ffmpeg numpy soundfile
python tools/make_video.py --scenes playlist/short/scenes.json \
  --out video/short/samudragupta-short-hinglish.mp4
python tools/make_video.py --scenes playlist/full/scenes.json \
  --out video/full/samudragupta-full-hinglish.mp4
```

`scenes.json` maps images → audio clips (multiple files are concatenated with 0.4 s gaps)
+ on-screen caption text. Duration comes from the audio; `hold` adds a silent tail.

## Audio previews
`audio/preview/` holds the Arena TTS Hinglish previews played for review
(short: 6 scenes + combined preview MP3; full: hook + HARISENA + HISTORIAN sample).
Replace with OmniVoice output for the production master.

---

## Unsolved Mysteries of India — Episode 1 (Saraswati) pipeline

**Single narrator voice** for the whole episode — chosen by the user from an
A/B audition (no cast of speakers, no tone variants). Clips live at
`audio/unsolved-ep1-*/scene-NN.wav` and are generated 10 per turn (Arena TTS
cap), then concatenated to `master.wav`.

```bash
# Music beds (procedural, royalty-free)
python tools/make_music.py --out audio/music/tanpura-drone.wav --seconds 48
python tools/make_music.py --out audio/music/mystery-bed.wav --seconds 48 --root 98

# ONE video per format — AI images with CONTINUOUS animation
# (Ken Burns drift + particles + fog + light sweep + water shimmer + grain)
python tools/make_cinematic.py \
  --scenes playlist/unsolved-ep1/short-cinematic/scenes.json \
  --out video/unsolved-ep1/saraswati-short.mp4
python tools/make_cinematic.py \
  --scenes playlist/unsolved-ep1/full-cinematic/scenes.json \
  --out video/unsolved-ep1/saraswati-full.mp4
```

`make_cinematic.py` replaces both the old static slideshow and the separate
procedural animation: your AI artwork stays on screen the whole time while
never-static effects (slow zoom/pan, floating dust/embers, drifting fog,
light sweeps, water shimmer, film grain) run continuously. One Short, one
Full video — no duplicate "animated vs images" outputs.

Legacy tools (still used by earlier playlists): `make_video.py` (Ken Burns +
music, with a fixed caption-text ordering bug and `music` key support),
`make_mystery_anim.py` (procedural scenes + `--still` renderer used for the
full-video chapter images), `generate_voice_local.py` (espeak fallback).

## Moving-shot scenes (Mahabharat, Episode 2 onward)

`make_video.py` supports several shots under one narration clip. Use `shots`
instead of a single `image`, and opt into oscillating motion so the camera
zooms in **and** back out throughout every shot:

```json
{
  "shots": [
    {"image": "assets/example/river.jpg", "fx": {"phase": 0}},
    {"image": "assets/example/archer.jpg", "fx": {"phase": 3.141593}}
  ],
  "audio": ["audio/example/scene.wav"],
  "transcript": ["यहाँ हिंदी कथन है।"],
  "hold": 0.2,
  "transition": "cut",
  "oversample": 1.25,
  "fx": {"continuous": true, "mode": "oscillate", "zoom": 0.13, "drift": 0.007, "cycles": 1}
}
```

Shots divide the narration scene's frames equally; select enough shots for the
playlist's 4–8 second pacing. `phase` alternates whether a shot initially
zooms in or out. `transition: cut` removes interior fades to black; optional
`fade_in` / `fade_out` are useful at the start / end. Generate the approximate
Devanagari cues with `tools/caption_scenes.py`, then use
`tools/master_render_audio.py` to preserve the edit's narration timing when
mixing music. The exact playlist requirements are in
`playlist/mahabharat/CREATIVE-GUIDELINES.md`.

Run the motion and caption regression tests with:

```bash
.venv/bin/python -m unittest discover -s tests -v
```
