#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

REF_AUDIO="audio/ep2-short/01-narrator.wav"
REF_TEXT='हज़ार साल पुराने foreign rulers — Sakas — को भारत से उखाड़ फेंका एक नौजवान राजकुमार ने। उसका नाम था… चन्द्रगुप्त द्वितीय।'
VOICE_SCRIPT="playlist/mahabharat-ep01/short/voice-script.txt"
VOICE_OUT="audio/mahabharat-ep01-short-samudragupta"
SCENES="playlist/mahabharat-ep01/short/scenes.json"
VIDEO_OUT="video/mahabharat/ep01-short-hindi-samudragupta-voice.mp4"

if ! python -c 'import omnivoice, torch, soundfile' >/dev/null 2>&1; then
  echo "Missing OmniVoice/Torch dependencies. Install OmniVoice and the correct PyTorch build first." >&2
  exit 2
fi

python tools/generate_voice_omnivoice.py \
  --script "$VOICE_SCRIPT" \
  --out "$VOICE_OUT" \
  --language Hindi \
  --ref-audio "$REF_AUDIO" \
  --ref-text "$REF_TEXT"

FACTS_BRAND="महाभारत की अनकही कथा" python tools/make_video.py \
  --scenes "$SCENES" \
  --out "$VIDEO_OUT"

echo "Rendered $VIDEO_OUT"
