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

### 💎 Lost Treasures (treasures-ep1) — 3 voices
`playlist/treasures-ep1/{short,full}/voice-script.txt` uses three speakers:

| Speaker | किरदार | Instruct |
|---|---|---|
| NARRATOR | आरव (मुख्य कहानी वाचक) | male, middle-aged, warm, expressive, Indian accent, storytelling |
| HISTORIAN | डॉ. मीरा (इतिहासकार) | female, middle-aged, clear, articulate, measured, Indian accent, historian |
| LISTENER | कबीर (जिज्ञासु श्रोता) | male, young adult, curious, energetic, Indian accent, conversational |

```bash
python tools/generate_voice_omnivoice.py \
  --script playlist/treasures-ep1/full/voice-script.txt --out audio/treasures-ep1-full \
  --language Hindi
python tools/generate_voice_omnivoice.py \
  --script playlist/treasures-ep1/short/voice-script.txt --out audio/treasures-ep1-short \
  --language Hindi
```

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
Optional SFX files (e.g. `sfx/whoosh.wav`) go first in a scene's `audio` array.

Brand tag = `FACTS_BRAND` env (e.g. `FACTS_BRAND="LOST TREASURES OF THE WORLD"`).

## make_sfx_bgm.py — SFX + background music (procedural, no samples)
Synthesises cinematic whoosh / boom / shimmer / rumble SFX + a ~90 s ambient BGM bed:

```bash
python tools/make_sfx_bgm.py --out audio/treasures-ep1-full
python tools/make_sfx_bgm.py --out audio/treasures-ep1-short
```

## Final mix — BGM + color grading (ffmpeg pass after make_video.py)
```bash
ffmpeg -y -i <raw.mp4> -stream_loop -1 -i <bgm.wav> -filter_complex \
 "[1:a]volume=0.16,afade=t=out:st=<DUR-2>:d=2[bg];\
[0:a][bg]amix=inputs=2:duration=first:dropout_transition=4:normalize=0[a];\
[0:v]eq=contrast=1.06:saturation=1.10:brightness=0.005,\
colorbalance=rs=0.03:gs=0.01:bs=-0.02,vignette=PI/6[v]" \
 -map "[v]" -map "[a]" -c:v libx264 -crf 19 -preset medium -c:a aac -b:a 192k \
 -movflags +faststart <final.mp4>
```

## 💎 treasures-ep1 renders
```bash
FACTS_BRAND="LOST TREASURES OF THE WORLD" python tools/make_video.py \
  --scenes playlist/treasures-ep1/short/scenes.json \
  --out video/treasures-ep1/treasures-ep1-short-hindi-raw.mp4   # then final mix → …-short-hindi.mp4
FACTS_BRAND="LOST TREASURES OF THE WORLD" python tools/make_video.py \
  --scenes playlist/treasures-ep1/full/scenes.json \
  --out video/treasures-ep1/treasures-ep1-full-hindi-raw.mp4    # then final mix → …-full-hindi.mp4
```

## Audio previews
`audio/preview/` holds the Arena TTS Hinglish previews played for review
(short: 6 scenes + combined preview MP3; full: hook + HARISENA + HISTORIAN sample).
Replace with OmniVoice output for the production master.
