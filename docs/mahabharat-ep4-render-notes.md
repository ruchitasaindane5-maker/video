# Mahabharat Episode 4 — production notes

This episode follows `playlist/mahabharat/CREATIVE-GUIDELINES.md`.

- Hindi speech uses the user's selected Arena narrator voice and, for Bhishma's line, the second selected storytelling voice. His spoken dialogue is invented for this retelling, not a verbatim quotation. The preview is `audio/preview/mahabharat-ep4-voices.wav`.
- The Short has eight moving shots and the Full has twenty-one. Each shot smoothly zooms in and out with gentle drift; interior transitions are cuts. Some stills are reframings or reuse earlier Episode 1 and 3 artwork. These are AI-generated dramatic interpretations, not historical photographs or fully animated characters.
- Devanagari caption cues are estimated from each narration clip, not word-level forced alignment. The final mix extracts scene-timed audio from the rendered edit so that cuts do not move the narration.
- This is the repository's headless Brag-inspired workflow; it does not invoke the original Brag CLI. The speech is from Arena, not OmniVoice or VoiceStudio.
- The episode is one concise retelling. In the referenced account, Vyasa is father to Dhritarashtra by Ambika, Pandu by Ambalika and Vidura by a palace attendant; the epic describes the arrangement in the context of niyoga. Retellings differ. Dhritarashtra's blindness is described respectfully, without presenting the epic's symbolic explanation as a medical fact. For context, see the *Adi Parva*, Section CVI [1](https://sacred-texts.com/hin/m01/m01107.htm), and the account of Ambalika [2](https://www.wisdomlib.org/hinduism/compilation/puranic-encyclopaedia/d/doc241376.html).

## Final checks

| Version | Duration | Dimensions | Integrated loudness | True peak |
|---|---:|---:|---:|---:|
| Short | 37.67 s | 1080×1920 | −16.2 LUFS | −1.4 dBFS |
| Full | 109.15 s | 1920×1080 | −16.7 LUFS | −1.4 dBFS |

Both final files decoded completely, with no black intervals longer than 0.06 seconds detected. The first shot of each was checked for zoom in followed by zoom out; the Full has twenty detected interior cuts. Sampled mixed-to-dry narration lag was approximately 0.005 seconds, and decoded 22.05 kHz audio samples did not reach full scale. Numerical checks do not replace listening for unwanted noise. All nine caption and motion tests passed.

## Rebuild

```bash
.venv/bin/python tools/caption_scenes.py playlist/mahabharat/ep4/short-cinematic/scenes.json --max-chars 27
.venv/bin/python tools/caption_scenes.py playlist/mahabharat/ep4/full-cinematic/scenes.json
mkdir -p .arena
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep4/short-cinematic/scenes.json \
  --out .arena/mahabharat-ep4-short-raw.mp4
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep4/full-cinematic/scenes.json \
  --out .arena/mahabharat-ep4-full-raw.mp4
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep4-short-raw.mp4 \
  audio/mahabharat-ep4-short/master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep4/three-brothers-short.mp4 --music 0.14
.venv/bin/python tools/master_render_audio.py .arena/mahabharat-ep4-full-raw.mp4 \
  audio/mahabharat-ep4-full/master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep4/three-brothers-full.mp4 --music 0.14 --loudness -16
```

English descriptions and measured chapters are in `docs/mahabharat-ep4-upload-pack.md`. To run caption and motion regression tests:

```bash
.venv/bin/python -m unittest discover -s tests -v
```
