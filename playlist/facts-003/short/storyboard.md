# Storyboard — FACTS #003 हुमायूँ (9:16, ~65s) — Hindi, single female voice

| # | Time | Image | Motion | On-screen text | Voice |
|---|---|---|---|---|---|
| 1 | 0:00–0:10 | `assets/facts-003/01-humayun-hook.jpg` | Slow zoom-in | हुमायूँ — 6 अनकहे Facts | NARRATOR |
| 2 | 0:10–0:19 | `assets/facts-003/02-exile.jpg` | Push-in | तथ्य 1: साम्राज्य खोया, वापस जीता | NARRATOR |
| 3 | 0:19–0:28 | `assets/facts-003/03-dinpanah.jpg` | Pan across library | तथ्य 2: दीन पनाह — पुस्तकालय | NARRATOR |
| 4 | 0:28–0:39 | `assets/facts-003/04-fall.jpg` | Slow zoom | तथ्य 3: मौत का सच — सीढ़ी | NARRATOR |
| 5 | 0:39–0:49 | `assets/facts-003/05-tomb.jpg` | Push-in | तथ्य 4: हुमायूँ का मक़बरा | NARRATOR |
| 6 | 0:49–1:00 | `assets/facts-003/06-badshah.jpg` | Pan | तथ्य 5: बदनसीब बादशाह | NARRATOR |
| 7 | 1:00–1:11 | `assets/facts-003/07-akbar.jpg` | Pull-back | तथ्य 6: 13 साल का अकबर | NARRATOR |
| 8 | 1:11–1:20 | `assets/facts-003/08-outro.jpg` | Fade | रोज़ नए Facts — Subscribe | NARRATOR |

## Image prompts (generate 8 images, 9:16, same style as facts-001)
1. `01-humayun-hook.jpg` — Humayun's Tomb Delhi at sunrise, dramatic sky, Mughal emperor silhouette
2. `02-exile.jpg` — Mughal army in exile, desert road to Persia, 16th century, cinematic
3. `03-dinpanah.jpg` — Old library building in Purana Qila Delhi, manuscripts, warm light
4. `04-fall.jpg` — Stone staircase of a Mughal library pavilion, dramatic, no gore
5. `05-tomb.jpg` — Humayun's Tomb garden tomb, red sandstone + white marble, frontal
6. `06-badshah.jpg` — Battlefield Chausa/Kannauj 1540, elephants, monsoon river, cinematic
7. `07-akbar.jpg` — Young Akbar (13) on throne, Bairam Khan beside, Mughal court
8. `08-outro.jpg` — Delhi skyline at sunset, brand outro background

## Production checklist
- [ ] Generate 8 images → `assets/facts-003/`
- [ ] Voice: `voice-script.txt` → `audio/facts-003/01..08-narrator.wav` (voice-02)
- [ ] Render: `python tools/make_video.py --scenes playlist/facts-003/short/scenes.json --out video/facts/003-humayun-facts.mp4`
- [ ] Upload: Title `हुमायूँ सीढ़ी से गिरके मरा? — 6 अनकहे Facts #shorts` · Playlist: Bharat Ke Ankahe Facts · Altered/synthetic: YES
