# v2 — Multi-voice + continuous image animation (fixes)

## Fix 1 — real multiple voices (not one voice with tone changes)

`tools/generate_voice_multivoice.py` uses three **different neural speaker
models** from [anmol-shrivastav/tts-hindi](https://github.com/anmol-shrivastav/tts-hindi)
(MIT, Piper hi_IN VITS voices; downloaded once to `~/.cache/unsolved-voices/`,
outside Git so ~250 MB of weights never lands in the repo):

| Character | Speaker model | Voice |
|---|---|---|
| NARRATOR | Rohan (hi_IN) | male, warm storyteller |
| HISTORIAN | Priyamvada (hi_IN) | female, clear researcher |
| SAGE | Amit (hi_IN) | male, deep ancient voice |

- All 8 Short clips + 18 Full clips regenerated with these 3 distinct people.
- Spectral fingerprints (centroid / zero-crossing rate / RMS) differ per speaker,
  confirming they are not pitch/rate variants of one voice.
- Production path unchanged: OmniVoice / VoiceStudio presets for the same 3
  characters (`tools/generate_voice_omnivoice.py`, SAGE included).

## Fix 2 — one video per format, images with continuous animation

Deleted the separate "animated" and "Ken Burns" videos (both removed from
`video/unsolved-ep1/` and from Git).

New `tools/make_cinematic.py` keeps the AI artwork on screen 100% of the time
while running non-stop effects — no static frames, no duplicate versions:

- continuous Ken Burns drift (zoom + sinusoidal pan, never settles)
- floating dust motes / embers with depth parallax
- drifting fog banks
- diagonal light sweeps
- water shimmer (fused with the camera warp in one resample pass)
- breathing vignette, cinematic teal/gold grade, film grain

Verified quantitatively: the new Short has **~65× more frame-to-frame change**
than the old static render (mean diff 1.43 vs 0.02 on a 0–255 scale).

## Output files (v2)

- `video/unsolved-ep1/saraswati-short.mp4` (9:16, 1080×1920)
- `video/unsolved-ep1/saraswati-full.mp4` (16:9, 1920×1080)
- `audio/unsolved-ep1-short/` (8 clips, 3 speakers) + `audio/unsolved-ep1-full/` (18 clips)
- `audio/preview/unsolved-ep1-{short,full}-preview.mp3` (multi-voice previews)

Removed: `saraswati-short-hindi.mp4`, `saraswati-short-animated.mp4`,
`saraswati-full-hindi.mp4`.
