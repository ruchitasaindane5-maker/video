# Reuse the Samudragupta Narrator for Mahabharat

The Samudragupta Episode 2 Short has the reference narrator sample at
`audio/ep2-short/01-narrator.wav` (11.2 seconds). Its exact spoken text is the
first line of `playlist/ep2/short/voice-script.txt`:

> हज़ार साल पुराने foreign rulers — Sakas — को भारत से उखाड़ फेंका एक नौजवान राजकुमार ने। उसका नाम था… चन्द्रगुप्त द्वितीय।

OmniVoice supports voice cloning from `ref_audio` + its exact `ref_text`.
`tools/generate_voice_omnivoice.py` now accepts `--ref-audio` and `--ref-text`
to generate every line in one consistent cloned voice. This mode replaces the
speaker-design presets; it does not reuse the Samudragupta words as Mahabharat
narration.

## Generate and render on a machine with OmniVoice model access

Run from the repository root after installing OmniVoice and its PyTorch
requirements (the first run downloads the model weights):

```bash
python tools/generate_voice_omnivoice.py \
  --script playlist/mahabharat-ep01/short/voice-script.txt \
  --out audio/mahabharat-ep01-short-samudragupta \
  --language Hindi \
  --ref-audio audio/ep2-short/01-narrator.wav \
  --ref-text 'हज़ार साल पुराने foreign rulers — Sakas — को भारत से उखाड़ फेंका एक नौजवान राजकुमार ने। उसका नाम था… चन्द्रगुप्त द्वितीय।'

FACTS_BRAND="महाभारत की अनकही कथा" python tools/make_video.py \
  --scenes playlist/mahabharat-ep01/short/scenes.json \
  --out video/mahabharat/ep01-short-hindi-samudragupta-voice.mp4
```

`scenes.json` expects seven narrator WAVs in the output folder. It uses the new
portrait compositions and full-duration camera motion.
Reuse the same `--ref-audio` and `--ref-text` pair for later Mahabharat scripts
to keep the narrator consistent across the playlist.

The current `video/mahabharat/ep01-short-hindi.mp4` uses the selected feminine
voice as an approximation; it is **not** an exact Samudragupta-voice clone. The
one-command wrapper below the clone steps generates the exact-reference version
when run on a machine with OmniVoice model access.

A one-command wrapper is also included:

```bash
bash tools/render_mahabharat_ep01_short_clone.sh
```

The current Arena render sandbox cannot download the OmniVoice checkpoint from
Hugging Face, so the wrapper must run on a computer with OmniVoice/PyTorch and
model access. It writes the cloned-voice MP4 to
`video/mahabharat/ep01-short-hindi-samudragupta-voice.mp4`. Do not substitute the
previous selected voice if an exact Samudragupta narrator match is required.
