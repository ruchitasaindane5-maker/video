# Storyboard — RAMAYAN #001 Ram Setu (9:16, ~65s) — Hindi, single female voice

| # | Time | Image | Motion | On-screen text | Voice |
|---|---|---|---|---|---|
| 1 | 0:00–0:10 | `assets/ramayan-001/01-ramsetu-hook.jpg` | Slow zoom-in | Ramayan — 6 अनकहे Facts | NARRATOR |
| 2 | 0:10–0:19 | `assets/ramayan-001/02-setu.jpg` | Push-in | तथ्य 1: Ram Setu ~48 km | NARRATOR |
| 3 | 0:19–0:28 | `assets/ramayan-001/03-stones.jpg` | Pan | तथ्य 2: Tairte pathar — geology | NARRATOR |
| 4 | 0:28–0:39 | `assets/ramayan-001/04-nasa.jpg` | Slow zoom | तथ्य 3: NASA satellite — behes | NARRATOR |
| 5 | 0:39–0:49 | `assets/ramayan-001/05-ayodhya.jpg` | Push-in | तथ्य 4: Ayodhya excavation | NARRATOR |
| 6 | 0:49–1:00 | `assets/ramayan-001/06-valmiki.jpg` | Pan | तथ्य 5: Valmiki Ramayan — date behes | NARRATOR |
| 7 | 1:00–1:11 | `assets/ramayan-001/07-viman.jpg` | Pull-back | तथ्य 6: Pushpak Viman — myth | NARRATOR |
| 8 | 1:11–1:20 | `assets/ramayan-001/08-outro.jpg` | Fade | रोज़ नए Facts — Subscribe | NARRATOR |

## Image prompts (8 images, 9:16, ancient India, respectful)
1. `01-ramsetu-hook.jpg` — Ram Setu aerial view, Rameswaram to Lanka, turquoise sea, sunrise, cinematic
2. `02-setu.jpg` — Ram Setu close-up, stones in sea, fishermen boats, Tamil Nadu coast
3. `03-stones.jpg` — Light pumice stones in hand, geological museum style, close-up
4. `04-nasa.jpg` — Satellite view of Ram Setu from space, NASA style, dark ocean
5. `05-ayodhya.jpg` — Ayodhya excavation site, ASI dig, pillar bases, Sarayu river
6. `06-valmiki.jpg` — Valmiki Ramayan manuscript, palm leaves, ancient script, warm light
7. `07-viman.jpg` — Pushpak Viman in sky (mythical flying palace, katha style, clearly fantasy), golden clouds
8. `08-outro.jpg` — Ram Setu at sunset, brand outro background

## Production checklist
- [ ] Generate 8 images → `assets/ramayan-001/`
- [ ] Voice: `voice-script.txt` → `audio/ramayan-001/01..08-narrator.wav` (voice-02)
- [ ] Render: `python tools/make_video.py --scenes playlist/ramayan-001/short/scenes.json --out video/facts/ramayan-001-ramsetu-facts.mp4`
- [ ] Upload: Title `Ramayan — Ram Setu sach mein manav nirmit? #shorts` · Playlist: Prachin Bharat Ke Ankahe Facts + Ramayan Ke Ankahe Facts · Altered/synthetic: YES
