# Animated Facts Shorts — कैसे बनाएँ (anim-studio + fallback)

चैनल की **Facts series** (Samudragupta playlist से अलग) को 3D में बनाने के दो रास्ते:

## A. पूर्ण 3D — anim-studio (आपके PC पर)

यह repo अब `tools/anim-studio` submodule के रूप में जुड़ा है:

```bash
git submodule update --init --recursive   # पहली बार
cd tools/anim-studio
# Blender 4.5+ install करें (default Windows path समर्थित); NVIDIA GPU चाहिए
python -m venv .venv && .venv\Scripts\activate        # skill45video env
# voices: Orpheus (in-proc Hindi female 'ऋतिका') — repo docs देखें
python build_character.py characters/riya/character.yaml   # एक बार, Quaternius डाउनलोड करें
python build_scene.py ../../anim/facts-002-panipat/facts-002.scene.yaml
```

- Input file: `anim/facts-002-panipat/facts-002.scene.yaml` (इस repo में) — anim-studio के `scene.schema.md` का पालन करता है, 6 shots, Orpheus voice 'ऋतिका', 9:16+16:9।
- Assets (characters/HDRI/motions) anim-studio में gitignore हैं — आपकी मशीन पर आप डाउनलोड करते हैं (Poly Haven/Quaternius — CC0)।
- पहला run: `--only hook` से एक shot test करें, फिर पूरा scene चलाएँ।

> ⚠️ इस sandbox में Blender (कोई GPU नहीं, `libXrender.so.1` missing, `apt` blocked) और HF models (Orpheus weights) नहीं चल सकते — इसीलिए repo इसी रूपरेखा में तैयार किया गया है; 3D render आपके PC पर होगा।

## B. Watchable animated fallback — इस sandbox में बना हुआ

`tools/make_anim.py` — शुद्ध Python (PIL + numpy) procedural 2D animation, कोई Blender नहीं:
gradient sky, parallax hills, deterministic particle systems (rain/embers/smoke/flash), glow, Delhi-gate silhouette, sun-rise। Same scenes JSON format, same caption pipeline (ffmpeg drawtext + HarfBuzz Devanagari + Noto Sans Devanagari), same audio path।

```bash
.venv/bin/python tools/make_anim.py --scenes playlist/facts-002/anim/scenes.json \
    --out video/facts/002-panipat-animated.mp4
```

आउटपुट: `video/facts/002-panipat-animated.mp4` — 9:16, voice-02 (Arena TTS), Devanagari captions, brand tag `BHARAT KE ANKAHE FACTS`।

## Guidelines
1. तथ्य: तारीख़ें "लगभग" सहित; मिथ बनाम Fact लेबल करें (जैसे ताज के episode में)।
2. कोई fabricated quote नहीं; debated numbers ("आँकड़े विवादित") स्पष्ट कहें।
3. Voice: assembled episodes में voice-02; 3D pipeline में ऋतिका (Orpheus)।
4. Titles ≤100 chars incl `#shorts`; Altered/synthetic content: YES।
