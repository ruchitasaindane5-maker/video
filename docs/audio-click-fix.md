# Audio fix — the "kirrrrr" buzz in all four videos

## What was wrong
The problem was **not** the narration voice. It was the procedural music bed.

`tools/make_music.py` used a per-sample Python Karplus-Strong loop for the tanpura
jivari shimmer. Each sample re-filtered the delay line, so the output contained a
**broadband click storm**: measured 756–1158 sample-to-sample jumps per second above
0.25 amplitude, concentrated in the first seconds of every loop (where the pluck
train is dense). Spectrum: flat across 2–8 kHz (flatness 0.63) with 6.2 % of all
energy above 8 kHz.

On headphones/phone speakers this reads as a continuous harsh "kirrrrrrr" buzzing
under the narration. Because the bed loops every 45 s, the buzz **recurs through the
whole video**, in all four files (Ep 1 Short + Full, Ep 2 Short + Full).

A second, smaller contributor: the mix used a plain `amix`, so the bed was added on
top of the voice at full brightness with no band limit.

## What was changed
1. `karplus_string()` is now **vectorised per period** (one delay-line filter pass per
   period instead of per sample) and each pluck is **FFT low-passed at 1.2 kHz**.
2. Beds are band-limited at the source: tanpura 1.5 kHz, cavern 1.2 kHz.
3. Music is mixed with a hard `lowpass=f=1700` and lower gain (0.11–0.13).
4. Narration gets only a gentle 2.8 kHz presence lift (+1.5 dB) and a limiter.
   A compressor was tested and rejected — it measurably added its own clicks.
5. New tool `tools/fix_video_audio.py` rebuilds an audio track without re-rendering
   video (`-c:v copy`), padding narration to the exact video duration so `-shortest`
   cannot trim the picture.

## Measured before → after
| File | HF (>8 kHz) energy | Bed flatness 2–8 kHz | Duration |
|---|---|---|---|
| tanpura bed | 6.19 % → **0.00 %** | 0.67 → 0.61 | unchanged |
| cavern bed | 0.36 % → **0.00 %** | 0.63 → **0.09** | unchanged |
| Ep 1 Short | 0.7 % → 0.28 % | — | 63.73 s exact |
| Ep 1 Full | — → 0.28 % | — | 300.94 s exact |
| Ep 2 Short | 0.3 % → 0.22 % | — | 67.65 s exact |
| Ep 2 Full | 0.3 % → 0.27 % | — | 191.22 s exact |

Bed click density: 756–1158/s → **0**. Zero clipped samples. Loudness −15.8 to
−16.6 LUFS on all four.

## Rebuild commands
```bash
python tools/make_music.py --out audio/music/tanpura-drone.wav --seconds 45
python tools/make_music.py --out audio/music/cavern-bed.wav --seconds 45 --variant cavern --root 82
python tools/fix_video_audio.py video/unsolved-ep1/saraswati-short.mp4 \
  audio/unsolved-ep1-short/master.wav audio/music/tanpura-drone.wav --music 0.12
```
