# Mahabharat Episode 15 — production notes (in progress)

**The Pandavas' Secret Year** follows Episode 14. The **Short is rendered** (0:54.24, 1080×1920); the **Full is not yet complete**. Full narration groups 02–04 are still missing. Do not represent the Full video, its duration, its chapters, or subjective Hindi listening as complete. The voice-generation service hit the per-turn limit after some requests were rejected or rate-limited; the intended next step is to synthesize the missing groups individually with the user's selected narrator (`voice-10`), then finish, time and QA the Full. Do not repeat the rejected combined request.

## Story and sources

This is a condensed retelling based primarily on Kisari Mohan Ganguli's translation; details vary across editions. Arjuna's line in the film is **invented dramatic dialogue**, not a verbatim quotation.

- [Virata Parva V](https://sacred-texts.com/hin/m04/m04005.htm): the Pandavas put their weapons in a Shami tree before entering the city; Nakula climbs it and secures them. [Virata Parva II–III](https://sacred-texts.com/hin/m04/m04002.htm) describes their planned assumed roles.
- [Virata Parva XXI](https://sacred-texts.com/hin/m04/m04021.htm) and [XXII](https://sacred-texts.com/hin/m04/m04022.htm): Draupadi seeks Bhima's help against Kichaka; their night-time plan leads to Kichaka's death. The subject is handled non-graphically. [XXV](https://sacred-texts.com/hin/m04/m04025.htm): Kaurava spies report Kichaka's death but have not found the Pandavas; the translator disputes a footnote's inference that they had guessed the Pandavas' location. The Full script does not assert that they did.
- [Virata Parva XXXII](https://sacred-texts.com/hin/m04/m04032.htm) describes the Trigarta fight; [XXXVIII](https://sacred-texts.com/hin/m04/m04038.htm) has Prince Uttara panic at the Kaurava army. Later, [LII](https://sacred-texts.com/hin/m04/m04052.htm) records Bhishma's calculation that the vow was fulfilled before the battle. The Short compresses the intervening events and uses an on-screen cattle-raid label for context.
- [Virata Parva LXXI](https://sacred-texts.com/hin/m04/m04071.htm) and [LXXII](https://sacred-texts.com/hin/m04/m04072.htm): after the reveal, Virata offers Princess Uttarā to Arjuna; he proposes his son Abhimanyu, and the wedding joins their families. Prince Uttara is her brother.

## Visuals and provenance

The episode has nine new generated bases; the Short uses selected bases, earlier illustrations, and one visibly labelled historical artwork. The historical file is a search-result preview, not a full-resolution original; Commons notes missing/unfinished rights parameters. The publisher should independently review reuse rights in relevant jurisdictions. Credits and an explicit correction to the misleading blue charioteer in the uncropped cattle-raid image are in `assets/mahabharat-ep15-full/README.md` and `assets/mahabharat-ep15-short/README.md`. The Short uses only the corrected cattle crops. Forest-bow scenery is symbolic rather than a literal depiction of weapons in the branches. `playlist/mahabharat/ep15/build_assets.py` records cropping, titling and compositing.

## Short audio, captions and QA

The selected Arena narrator is `voice-10`; the imagined Arjuna line uses `voice-11`. The two-voice preview is `audio/preview/mahabharat-ep15-voices.mp3`. The Short combines its own group 01, Full groups 05 and 06, and the first **4.55 seconds** of Full group 07. The unpaced `group-01`–`group-04` files and their matching script are retained; `group-04` is an exact sample cut at a sentence boundary. Each Short clip is then processed with FFmpeg `atempo=1.09,aresample=44100`, mono FLAC. The existing tanpura bed is mixed at `0.14`, and the scene-timed PCM master is retained losslessly as `audio/mahabharat-ep15-short/master.flac`.

Devanagari captions are **proportional estimates, not word-level forced alignment**. Optional offline Hindi ASR was used only to help identify speech boundaries and is imperfect; it does not prove exact timing or pronunciation. Captions and representative full-resolution frames were visually checked; the renderer is a headless Brag-inspired adaptation, not the original Brag CLI or full character animation. Arena voices are not OmniVoice or VoiceStudio.

The Short has 13 moving shots and 26 caption cues, with all 1,626 expected 30 fps video frames retained. It passed strict complete FFmpeg audio/video decode and black-frame detection (no interval ≥0.06 s); decoded picture cuts and presentation timestamps were checked. First-shot registration measured approximately 1.125× zoom in and 0.890× out. Loudness was −17.5 LUFS, true peak −1.3 dBTP; no decoded sample reached full scale. Three windows per narration clip correlated 0.733–0.946 with the final audio, with narration 4.86–5.01 ms behind each scene's actual picture PTS. The raw and final video-stream hashes matched and the retained FLAC decoded exactly to the timed PCM master. All 11 repository tests passed. Machine checks do **not** replace subjective listening for Hindi pronunciation, edit smoothness, noise or balance, which remains unverified. Precise measurements are in `docs/mahabharat-ep15-short-qa.json`. The final Short MP4's SHA-256 is `47fd4da01d8694000dc0d1e467559d4d30661212e7c67adc732711af0e4a73e5`.

## Rebuild the Short

Install `requirements.txt` in a Python virtual environment. The source images and saved, paced speech clips are inputs; speech synthesis is not an offline part of this build. The asset rebuild also needs a system `DejaVuSans-Bold.ttf` and an FFmpeg build with HarfBuzz-enabled drawtext (the installed `imageio-ffmpeg` binary was used here).

```bash
mkdir -p .arena/ep15 video/mahabharat-ep15
# Optional if the already-committed derived crops are present:
.venv/bin/python playlist/mahabharat/ep15/build_assets.py
FACTS_BRAND='THE EPIC OF MAHABHARAT' .venv/bin/python tools/make_video.py \
  --scenes playlist/mahabharat/ep15/short-cinematic/scenes.json \
  --out .arena/ep15/short-raw.mp4
.venv/bin/python tools/master_render_audio.py .arena/ep15/short-raw.mp4 \
  .arena/ep15/short-master.wav audio/music/tanpura-drone.wav \
  video/mahabharat-ep15/pandavas-secret-year-short.mp4 --music 0.14 --loudness -17
# Optional automated QA; requires opencv-python-headless in addition to requirements.txt:
.venv/bin/python playlist/mahabharat/ep15/qa_short.py
```

The scene config saves image order, motion and estimated captions. To recreate paced audio, use the bundled FFmpeg binary from `imageio_ffmpeg.get_ffmpeg_exe()` with `-af 'atempo=1.09,aresample=44100' -ac 1 -c:a flac -compression_level 8` on each unpaced Short clip. Encode the scene-timed PCM master as FLAC to reproduce the saved lossless master. The Full configuration and its computed chapters will be added only after its remaining narration exists.
