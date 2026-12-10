# Storyboard — ANCIENT #001 Ashoka (9:16, ~65s) — Hindi, single female voice

| # | Time | Image | Motion | On-screen text | Voice |
|---|---|---|---|---|---|
| 1 | 0:00–0:10 | `assets/ancient-001/01-ashoka-hook.jpg` | Slow zoom-in | Ashoka — 6 अनकहे Facts | NARRATOR |
| 2 | 0:10–0:19 | `assets/ancient-001/02-kalinga.jpg` | Push-in | तथ्य 1: Kalinga yuddh 261 BCE | NARRATOR |
| 3 | 0:19–0:28 | `assets/ancient-001/03-dhamma.jpg` | Pan | तथ्य 2: Dhamm ghosh | NARRATOR |
| 4 | 0:28–0:39 | `assets/ancient-001/04-edicts.jpg` | Slow zoom | तथ्य 3: 33+ shilalekh | NARRATOR |
| 5 | 0:39–0:49 | `assets/ancient-001/05-sarnath.jpg` | Push-in | तथ्य 4: Sarnath Singh Stambh | NARRATOR |
| 6 | 0:49–1:00 | `assets/ancient-001/06-messengers.jpg` | Pan | तथ्य 5: Duniya bhar doot | NARRATOR |
| 7 | 1:00–1:11 | `assets/ancient-001/07-legacy.jpg` | Pull-back | तथ्य 6: Virasat — SE Asia tak | NARRATOR |
| 8 | 1:11–1:20 | `assets/ancient-001/08-outro.jpg` | Fade | रोज़ नए Facts — Subscribe | NARRATOR |

## Image prompts (generate 8 images, 9:16, ancient India style, no modern elements)
1. `01-ashoka-hook.jpg` — Ashoka pillar at Sarnath at sunrise, dramatic sky, ancient India cinematic
2. `02-kalinga.jpg` — Ancient Kalinga battlefield 261 BCE, elephants, soldiers, monsoon, cinematic, no gore
3. `03-dhamma.jpg` — Ashoka in peaceful Dhamma pose, stupa in background, saffron robes, ancient India
4. `04-edicts.jpg` — Ashokan rock edict inscription close-up, Brahmi script on stone pillar, ASI style
5. `05-sarnath.jpg` — Lion Capital of Ashoka, Sarnath, four lions, Ashoka Chakra, frontal, golden light
6. `06-messengers.jpg` — Ancient Indian messengers travelling by foot/boat to Sri Lanka, map-like journey, 3rd century BCE
7. `07-legacy.jpg` — Sanchi Stupa + Southeast Asian temple silhouette, Dhamma spreading, sunrise
8. `08-outro.jpg` — Ancient India skyline at sunset (stupas + pillars), brand outro background

## Production checklist
- [ ] Generate 8 images → `assets/ancient-001/`
- [ ] Voice: `voice-script.txt` → `audio/ancient-001/01..08-narrator.wav` (voice-02)
- [ ] Render: `python tools/make_video.py --scenes playlist/ancient-001/short/scenes.json --out video/facts/ancient-001-ashoka-facts.mp4`
- [ ] Upload: Title `Ashoka — Kalinga ke baad itna bada badlav kyun? #shorts` · Playlist: Prachin Bharat Ke Ankahe Facts · Altered/synthetic: YES
