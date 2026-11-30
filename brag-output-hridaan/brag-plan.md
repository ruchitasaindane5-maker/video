# /brag plan — Hridaan Builders & Developers · Premium 2 BHK Row House, Pimprala

**Product:** WhatsApp / Reels promo video — "स्वप्नातलं घर आता प्रत्यक्षात!"
**Tone:** bright real-estate promo, warm and trustworthy
**Format:** vertical 1080×1920 @30fps · ~55–60s (WhatsApp Status / Reels / Shorts ready)
**Voice:** Marathi, single male narrator (Arena TTS preview `voice-00`, mr-IN) — production master via OmniVoice (`tools/generate_voice_omnivoice.py --script playlist/hridaan/voice-script.txt --out audio/hridaan --language Marathi`) or VoiceStudio GUI
**Voice pipeline:** `playlist/hridaan/voice-script.txt` → `audio/hridaan/01..06-narrator.wav` → combined preview `audio/preview/hridaan-marathi-preview.mp3`

## Storyboard

| # | Scene | Visual | On-screen text | Voice |
|---|---|---|---|---|
| 1 | Hook | `assets/hridaan/01-elevation-3d.jpg` (3D elevation) | स्वप्नातलं घर आता प्रत्यक्षात | NARRATOR — brand + promise |
| 2 | Location | `assets/hridaan/01-elevation-3d.jpg` | पिंप्राळा — उत्तम ठिकाण | NARRATOR — Hyundai Showroom 5 min, Shivaji Maharaj statue 2 min |
| 3 | Options | `assets/hridaan/02-plan-sheet.jpg` (full plan sheet) | रो हाऊस १ व २ — प्रशस्त प्लॉट | NARRATOR — Row House 1: 650 sq ft, Row House 2 (corner): 750 sq ft, 9.00 m road both sides |
| 4 | Ground floor | `assets/hridaan/04-ground-floor-plan.jpg` | ग्राउंड फ्लोअर — प्रशस्त घर | NARRATOR — living hall, kitchen, toilet-bath, parking/porch |
| 5 | First floor | `assets/hridaan/03-first-floor-plan.jpg` | फर्स्ट फ्लोअर — बेडरूम व टेरेस | NARRATOR — 2 bedrooms, toilet-bath, open gallery/terrace, modern elevation |
| 6 | CTA | `assets/hridaan/02-poster-floorplans.jpg` (poster) | आजच संपर्क करा — घर बुक करा | NARRATOR — 24×7 water/light, contact: Akash Ghuge 9423175788 / 7020884926 |

## Render
1. Voice: `python tools/generate_voice_omnivoice.py --script playlist/hridaan/voice-script.txt --out audio/hridaan --language Marathi` (needs Hugging Face Hub access; see `tools/README.md`). Preview clips in `audio/hridaan/` were made with Arena TTS (mr-IN).
2. `python tools/make_video.py --scenes playlist/hridaan/scenes.json --out video/hridaan/hridaan-pimprala-2bhk-marathi.mp4`

## Gate
- [x] Storyboard + chapters defined → this plan
- [x] Audio preview → `audio/preview/hridaan-marathi-preview.mp3`
- [x] brag.mp4 exists → `video/hridaan/hridaan-pimprala-2bhk-marathi.mp4`
- [x] Share copy written → `brag-output-hridaan/share-copy.txt`
