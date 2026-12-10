# Mahabharat — 30 Episode Playlist (5 Seasons)

**Playlist name:** `Mahabharat Ke Ankahe Facts` (also add to `Prachin Bharat Ke Ankahe Facts`)
**Format per episode:** 2 versions from same story —
- **Short (9:16, 60–90s):** Hook → 5 beats → CTA. For Shorts feed.
- **Full (16:9, 5–8 min):** Hook → 7 chapters → Outro + next episode. For long-form.
**Visuals:** Still images with **continuous Ken Burns motion** (zoom/pan/drift — never paused). See `tools/make_video.py` `motion` field.
**Voice:** Multi-voice storytelling — OmniVoice (`tools/generate_voice_omnivoice.py`) or VoiceStudio GUI. Cast below.
**Video engine:** brag composition step — `tools/make_video.py` (headless equivalent of https://github.com/latent-spaces/brag — "Turn the project you just created into a short, shareable launch video with one command.")

---

## Voice Casting (OmniVoice instructs — in `tools/generate_voice_omnivoice.py`)

| Speaker tag | Voice design | Used for |
|---|---|---|
| `NARRATOR` | male, middle-aged, low pitch, warm, gentle, Indian accent, storytelling | Main storyteller (most lines) |
| `SHANTANU` | male, elderly, deep, calm, regal, slow, Indian accent, king | King Shantanu |
| `GANGA` | female, young, soft, melodic, gentle, Indian accent, goddess | Goddess Ganga |
| `BHISHMA` | male, elderly, deep, solemn, slow, Indian accent, sage-like | Bhishma (young Devavrata + elder) |
| `KRISHNA` | male, young, calm, divine, warm, measured, Indian accent | Lord Krishna |
| `DRAUPADI` | female, young, strong, emotional, clear, Indian accent | Draupadi |
| `ARJUNA` | male, young, brave, energetic, Indian accent, warrior | Arjuna |
| `KARNA` | male, middle-aged, deep, tragic, slow, Indian accent | Karna |
| `YUDHISTHIRA` | male, middle-aged, calm, righteous, slow, Indian accent | Yudhishthira |
| `BHIMA` | male, middle-aged, loud, powerful, energetic, Indian accent | Bhima |
| `VIDURA` | male, elderly, wise, measured, slow, Indian accent | Vidura |
| `GANDHARI` | female, elderly, sorrowful, soft, Indian accent | Gandhari |

**VoiceStudio alternative:** Install https://github.com/debpalash/voicestudio → Model Manager → download OmniVoice → Voice Design → create 12 presets above → import `voice-script.txt` → assign per `[TAG]` → Narrate → Export WAV to `audio/<ep>/`.

---

## Continuous Motion (no paused images)

Every scene in `scenes.json` has a `motion` field. The renderer (`tools/make_video.py`) runs it for the **full scene duration** — image never freezes:

| Motion | Effect | Best for |
|---|---|---|
| `zoom_in` (default) | Slow push-in | Portraits, palaces, faces |
| `zoom_out` | Pull-back | Battlefields, rivers, maps |
| `pan_left` / `pan_right` | Horizontal drift | Processions, armies, rivers |
| `pan_up` | Bottom-to-top drift | Waterfalls, temples, palaces |
| `pan_down` | Top-to-bottom drift | Descent, journeys |
| `drift` | Diagonal zoom+pan | Epic establishing shots |

**Rule:** Alternate motions scene-to-scene (never same motion twice in a row). Keep `hold` ≤0.5s — motion continues during hold.

---

## The 30 Episodes

### 🏛️ Season 1: The Beginning of Mahabharat (Ep 1–6)

| # | Title | Hook (first line) | Main voices | Key visuals |
|---|---|---|---|---|
| 1 | 🌊 The Untold Story of King Shantanu and Ganga ⭐ | "Ek raja ne nadi se vivah kiya — aur uski har shart maan li. Phir bhi woh chhod gayi." | NARRATOR, SHANTANU, GANGA | Ganga descending, Shantanu hunting, promise |
| 2 | 👑 The Birth of Devavrata: The Great Bhishma | "Aathve bete ko Ganga ne kyun le liya — aur saat ko kyun duboya?" | NARRATOR, GANGA, BHISHMA | 8 sons, Bhishma birth, Ganga leaving |
| 3 | ⚔️ Bhishma's Terrible Oath | "Ek pratigya ne ek raja ko raja nahi banne diya — aur ek parivar ko barbaad kar diya." | NARRATOR, BHISHMA, SHANTANU | Bhishma oath, Hastinapur court |
| 4 | 🏰 The Birth of Dhritarashtra, Pandu and Vidura | "Do bhai — ek andha, ek shraap se jura. Hastinapur ka bhavishya kaun sambhalega?" | NARRATOR, VIDURA | Hastinapur palace, three births |
| 5 | 👶 The Birth of 100 Kauravas and 5 Pandavas | "Ek taraf 100 bete, dusri taraf 5. Yahi se Kurukshetra ki neev padi." | NARRATOR, GANDHARI | Gandhari blindfold, Kunti births |
| 6 | 🏹 Dronacharya: The Guru of Great Warriors | "Ek guru ne do taraf ke rajkumaron ko talwar sikhayi — phir unhi se yuddh kiya." | NARRATOR, BHISHMA | Drona ashram, archery training |

### 🏹 Season 2: Rise of the Pandavas (Ep 7–12)

| # | Title | Hook | Main voices | Key visuals |
|---|---|---|---|---|
| 7 | 🎯 Arjuna: The Greatest Archer of His Time | "Machhli ki aankh par nishana — Arjun ne kaise lagaya?" | NARRATOR, ARJUNA | Archery, machhli-bhed |
| 8 | 🔥 Ekalavya: The Forgotten Archer | "Ek adivasi ladke ne bina guru ke Arjun se behtar seekha — phir guru-dakshina mein angutha kat gaya." | NARRATOR, ARJUNA | Ekalavya practice, thumb |
| 9 | 👑 Karna: The Warrior Born With Divine Armour | "Kavach-kundal ke saath paida hua — par sabse bada yoddha hote hue bhi sabse bada abhishaap." | NARRATOR, KARNA | Karna birth, armour, charity |
| 10 | 🏹 Draupadi Swayamvar: Arjuna's Greatest Challenge | "Swayamvar mein sab raja haare — ek brahman ladke ne machhli-bhed kar diya." | NARRATOR, ARJUNA, DRAUPADI | Swayamvar sabha, bow |
| 11 | 🏰 The Rise of Indraprastha | "Jungle ko sheher banaya — Indraprastha. Pandav wahan se duniya jeetne lage." | NARRATOR, YUDHISTHIRA | Indraprastha building, Maya Sabha |
| 12 | 🎲 The Game of Dice That Changed Everything | "Ek chaupar ke khel ne 13 saal ka vanvas de diya." | NARRATOR, YUDHISTHIRA, DRAUPADI | Dice game, Hastinapur sabha |

### 🔥 Season 3: The Road to Kurukshetra (Ep 13–18)

| # | Title | Hook | Main voices | Key visuals |
|---|---|---|---|---|
| 13 | 😢 Draupadi's Humiliation in the Royal Court | "Sabha mein Draupadi ka vastraharan — sab chup kyun rahe?" | NARRATOR, DRAUPADI, KRISHNA | Sabha, cheer-haran |
| 14 | 🌲 The 12 Years of Pandavas' Exile | "12 saal jungle mein — Pandav kaise jiye?" | NARRATOR, YUDHISTHIRA, BHIMA | Forest exile, Kamyaka |
| 15 | 🕵️ The Secret Year of the Pandavas | "Agyatvas ka saal — Ballav, Sairandhri, Ballava, Vallabha, Bahula." | NARRATOR, DRAUPADI, BHIMA | Virata nagri, agyatvas |
| 16 | 🕊️ Krishna's Final Peace Mission | "Yuddh se pehle Krishna ne shanti ka antim prayas kiya — Duryodhana ne mana kar diya." | NARRATOR, KRISHNA | Krishna in Hastinapur, peace talks |
| 17 | ⚔️ Why Did the Mahabharat War Begin? | "5 gaon maange — Duryodhana ne sui ki nok bhar bhoomi dene se mana kar diya." | NARRATOR, KRISHNA, YUDHISTHIRA | War drums, armies gathering |
| 18 | 🐚 The Bhagavad Gita: Krishna's Message to Arjuna | "Arjun ne dhanush rakh diya — Krishna ne Gita sunayi." | NARRATOR, KRISHNA, ARJUNA | Kurukshetra, rath, Gita |

### ⚔️ Season 4: The 18-Day Kurukshetra War (Ep 19–26)

| # | Title | Hook | Main voices | Key visuals |
|---|---|---|---|---|
| 19 | 🏹 Day 1: The Greatest War Begins | "18 din, 18 akshauhini — duniya ka sabse bada yuddh shuru." | NARRATOR | Battlefield, shankh |
| 20 | 🛡️ Bhishma: The Unstoppable Warrior | "Bhishma ko kaun rok sakta tha? Sirf Shikhandi ke saamne woh haare." | NARRATOR, BHISHMA | Bhishma on arrows, Shikhandi |
| 21 | 🔥 Abhimanyu and the Deadly Chakravyuha | "16 saal ka Abhimanyu chakravyuha mein ghusa — par bahar nahi nikal paya." | NARRATOR, ARJUNA | Chakravyuha formation |
| 22 | ⚔️ The Fall of Dronacharya | "Guru Drona ko kaun hara sakta tha? Ek jhooth ne unhe hara diya." | NARRATOR | Drona, Ashwatthama jhooth |
| 23 | 👑 Karna vs Arjuna: The Ultimate Battle | "Karna vs Arjun — dono maharathi, ek hi din." | NARRATOR, KARNA, ARJUNA | Karna-Arjun duel |
| 24 | 💔 The Tragic Death of Karna | "Karna ka rath keechad mein phansa — nishtha ne use rok diya." | NARRATOR, KARNA, KRISHNA | Karna death, wheel |
| 25 | 🔥 Bhima vs Duryodhana: The Final Battle | "Gada yuddh — Bhima ne Duryodhana ki jaangh tod di." | NARRATOR, BHIMA | Gada yuddh, Sarovar |
| 26 | 🌑 Ashwatthama's Night Attack | "Raat mein shiviron par hamla — Pandav bache, Upapandav nahi." | NARRATOR | Night attack, fire |

### 🪔 Season 5: The End of an Era (Ep 27–30)

| # | Title | Hook | Main voices | Key visuals |
|---|---|---|---|---|
| 27 | 👑 Yudhishthira Becomes King of Hastinapura | "Yuddh jeeta — par jeet ka jashn nahi, shok tha." | NARRATOR, YUDHISTHIRA | Hastinapur throne, Ashwamedha |
| 28 | 😢 Gandhari's Curse on Lord Krishna | "Gandhari ne Krishna ko shraap diya — tumhara vansh bhi aise hi marega." | NARRATOR, GANDHARI, KRISHNA | Gandhari blindfold, curse |
| 29 | 🌊 The End of Krishna's Earthly Journey | "Krishna ka antim din — shikari ka teer, Dwarka ka doobna." | NARRATOR, KRISHNA | Dwarka, Jara teer |
| 30 | 🏔️ The Pandavas' Final Journey to Heaven | "5 bhai Swargaroh — Himalaya ki chadhai, ek-ek karke girte gaye." | NARRATOR, YUDHISTHIRA | Himalaya ascent, Swargaroh |

---

## Production Template (every episode — copy this structure)

```
playlist/mahabharat-ep<NN>/
  short/   (9:16, 60–90s)
    script.md          — scene table + Hindi script + source notes
    voice-script.txt   — [NARRATOR]/[SHANTANU]/... multi-voice lines
    scenes.json        — images + audio + text + motion (continuous!)
    storyboard.md      — image prompts + motion plan
  full/    (16:9, 5–8 min)
    script.md
    voice-script.txt
    scenes.json
    storyboard.md
assets/mahabharat-ep<NN>/
  01-...jpg ... 08-...jpg   (8 images, reused for short+full with different crops)
audio/mahabharat-ep<NN>-short/  +  audio/mahabharat-ep<NN>-full/
video/mahabharat/ep<NN>-short-hindi.mp4  +  ep<NN>-full-hindi.mp4
```

### Step-by-step (brag + OmniVoice + VoiceStudio)

```bash
# 1. VOICE — OmniVoice (CLI, on your PC with GPU + HF access)
pip install omnivoice torch torchaudio soundfile
python tools/generate_voice_omnivoice.py \
  --script playlist/mahabharat-ep01/full/voice-script.txt \
  --out audio/mahabharat-ep01-full --language Hindi
python tools/generate_voice_omnivoice.py \
  --script playlist/mahabharat-ep01/short/voice-script.txt \
  --out audio/mahabharat-ep01-short --language Hindi

# 1b. VOICE — VoiceStudio (GUI alternative, same OmniVoice under the hood)
# Install https://github.com/debpalash/voicestudio → download OmniVoice model
# → Voice Design: create 12 presets (table above) → import voice-script.txt
# → assign per [TAG] → Narrate → Export WAV to audio/mahabharat-ep01-full/

# 2. IMAGES — generate 8 images (prompts in storyboard.md) → assets/mahabharat-ep01/
#    Style: cinematic ancient India, consistent palette (saffron + deep blue + gold)

# 3. VIDEO — brag composition step (headless)
python tools/make_video.py --scenes playlist/mahabharat-ep01/full/scenes.json \
    --out video/mahabharat/ep01-full-hindi.mp4
python tools/make_video.py --scenes playlist/mahabharat-ep01/short/scenes.json \
    --out video/mahabharat/ep01-short-hindi.mp4
# FACTS_BRAND env for brand tag:
FACTS_BRAND="MAHABHARAT KE ANKAHE FACTS" python tools/make_video.py ...
```

**Note:** This sandbox has no GPU / HF access, so OmniVoice weights cannot run here — voice + final render happen on your PC. Scripts, scenes, storyboards and images are ready in this repo.

---

## Upload Pack (every episode)

**Title (Full):** `<Episode title> | Mahabharat Ke Ankahe Facts`
**Title (Short):** `<Episode title> #shorts` (≤100 chars)
**Description:**
```
<1-line hook>

Is episode mein: <3 bullet points>

Agla episode: <next title>. Subscribe karein.
🤖 AI-generated voice & visuals. Katha: Mahabharat (Critical Edition, Poona). Saboot: ASI / NCERT.
#Mahabharat #AncientIndia #HistoryFacts #Shorts
```
**Settings:** Playlist = Mahabharat Ke Ankahe Facts · Not made for kids · Education · Altered/synthetic: YES · End screen: subscribe + next episode
