---
name: quiz-zoom-mystere
description: Dieuvit's "Zoom Mystère" quiz video style for Le Raconteur (TikTok @leraconteur242), the FRIDAY episode of Quiz 100 % Congo (the video people share to challenge a friend). A surveillance-room / giant game-show screen in Congo colours (green, yellow, red on dark green): 4 iconic places of Congo-Brazzaville, each REAL photo (Wikimedia) starts pixelated and zoomed on a detail and is revealed in 3 steps (3, 2, 1 points) with a spoken clue, a magnifier sweeping the image and a 2-second LED countdown, then a drum roll, the name stamp, a 3D map move (globe, Africa, Congo, exact point with d3-geo and Natural Earth) and one surprising fact; score out of 12, "identifie l'ami qui n'aurait rien trouvé", and the approved ending with Dieuvit's profile photo. Use it whenever Dieuvit asks for "Zoom Mystère", "la vidéo du vendredi", "devine le lieu", "photo floue / pixelisée à deviner", "quiz des lieux du Congo", "où a été prise cette photo", or a new Quiz 100 % Congo episode about places, even if he does not name the skill.
---

# Zoom Mystère (Le Raconteur, vendredi)

Talk to Dieuvit in French, short sentences, no long dash. Built on `video-plan-continu` (read its SKILL.md, section "Sur le VPS", for voice, Whisper, mix and render) and sister of `quiz-vrai-ou-faux` (same family: Congo colours, TV show, real photos, same ending). This skill adds the "guess the place" format and its own set.

Model: `modele/gen.py` (working generator), prototype in `~/Videos/skills-tele/quiz-zoom-mystere/` (snapshots `snaps/`, contact sheet `planche.jpg`). Sample episode: `modele/episode-exemple-script.md`.

## 0. Rule no. 1: CAPTURE ATTENTION (Dieuvit, 2026-12-12)
The main goal of every video is to grab attention and keep it.
- **Hook in the first second**: frame 0 already shows the screen ON with photo 1 pixelated, the magnifier moving and "STOP !" slamming with a shake and TV static. No greeting, no logo first, no slow start.
- **Rising tension**: points drop 3 → 2 → 1, the image gets clearer, the third countdown carries a drum roll, the reveal hits (flash, stamp, confetti, sound). Places get harder (easy → expert).
- **Something happens all the time**: magnifier, scanner line, REC, timecode, rolling badges, wall of monitors blinking, camera drift. No hold longer than 1 s.
- **Host voice**: very lively, punchy, almost shocking TV host. Short sentences, provocations ("Je te parie que tu ne trouves pas où !", "Ne triche pas, je te vois !"), teasing ("Ça se corse !", "Les tontons, c'est pour vous !").

## 1. Script (before anything else)
- Research rules of `quiz-congo-video` (`~/second-cerveau/skills/`): read `projects/le-raconteur/quiz-questions.json`, never reuse a question (Sainte-Anne ép. 5 and Odzala ép. 2 already asked as answers), check every fact with serious sources, never invent a number. If sources disagree (example: distance of Diosso from Pointe-Noire), do not say it.
- 4 places, easy → expert, ideally mixing Brazzaville, Pointe-Noire and nature. A place needs a real free photo (section 3) AND true coordinates.
- Per place, 3 clues from vague to almost giving it away (clue 3 is worth 1 point: it can be generous). Then the reveal ("C'est la tour Nabemba !") and ONE short surprising fact (max 2 short sentences).
- Breakers: line before place 2 ("Ça se corse !"), pause after place 2 ("Stop ! Tu as combien sur six ? ... je te vois !"), line before place 4 ("Les tontons de Pointe-Noire, c'est pour vous !"). Change them every episode.
- Ending: score levels (12, 8 à 11, moins de 8), "Écris ton score sur douze en commentaire et identifie l'ami qui n'aurait rien trouvé !", subscribe / share / save, "Rendez-vous vendredi pour un nouveau Zoom Mystère !", "Moi, le Raconteur, je ne fais que raconter !".
- Numbers in words in the voice. Do NOT write the countdown in the voice: silences are inserted by `gen.py --pauses`.
- Show Dieuvit the speech (3 blocks: speech, TikTok description with photo credits, cover prompt) and wait for his "go".

## 2. The look
- Set: dark green studio (#03170c / #0a3a1f), a **wall of small monitors** behind (some blink green / yellow / red), a rotating tricolour halo behind a **giant surveillance screen** (960 x 920, yellow neon frame) with scanlines, a green scanner bar, viewfinder corners, red reticle, "REC · CAM 01", running timecode, "ZOOM ×3,2" readout.
- HUD: pill "🔍 ZOOM MYSTÈRE" top left + "LIEU n/4" rolling; red badge "3 PTS EN JEU" top right that rolls 3 → 2 → 1 with a red "−1" falling and a short "point-perdu" sound.
- Per place: clue pill "INDICE n · x PTS" + clue words decoding one by one (scramble) under the screen; LED countdown bar (10 segments green → yellow → red, 2 s, ticks + alarm, frame flashing red at the end).
- The 3 steps: ×3.2 + big pixels (26 px wide source) → ×1.9 + medium pixels (64 px) → ×1.35 slightly blurred real photo → reveal ×1.0 sharp. Each step = focus pull (blur up and down) + zoom back. The magnifier sweeps the screen and shows the SHARP photo inside its circle (clip-path painted by the clock).
- Reveal: drum roll during the 3rd countdown, cut exactly on the reveal; white flash in the screen, red stamp with the name, tricolour confetti, push of the camera.
- Map: the photo flies into a polaroid in the corner; the screen becomes "SAT · LOCALISATION": d3 orthographic globe → Africa → Congo (10 m outline, rivers, Brazzaville / Kinshasa / Pointe-Noire) → exact point, red pin with pulse, coordinates scrolling to the true value.
- Transitions (all different from Vrai ou Faux): circle opening from the map pin (1→2), CRT TV switching off (2→pause) and on (pause→3), channel change glitch + static (3→4), tricolour iris (4→score). Word entrances: shutter for the host lines, decoding for clues and facts; exits: vertical squash.
- Ending: copied from the approved Vrai ou Faux model (profile photo in rotating tricolour ring, + becomes ✓, 3 buttons tapped by 👆🏾 on their word, share arrows, signature). Profile photo: `assets/profil.jpg` → video folder `assets/img/profil.jpg`.
- Safe zones: nothing important at y < 140, x > 920 between y 900 and 1600, y > 1640.

## 3. Photos
- Real photos only: Wikimedia Commons API (generic User-Agent, no personal data, batch the titles in one `imageinfo` call, 2 s between calls, back off on 429). Download `Special:FilePath/<file>?width=1400`. Check them on a contact sheet: many "monument" photos are interiors (memorial 01-06).
- Note licence + author; CC BY / CC BY-SA need the author in the TikTok description (the video also shows a small credit line under the reveal).
- Pick a **focus point** (`foc`, fraction of the image) on a detail that is intriguing but not obvious (avoid plain sky: the first Nabemba focus gave a white screen). Check the 3 steps on snapshots.
- Pixel versions (`-pix1.png`, `-pix2.png`) are made automatically by `gen.py` from the real photo (simple processing). Never draw or generate a photo by code; if no free photo exists, generate it with Flow / Nano Banana (visual-ad-campaign-director rules) or choose another place.
- Coordinates: Wikipedia (`prop=coordinates`) or the photo GPS; when they disagree, check on a map and flag it.

## 4. Build, check, render
- Video folder `~/Videos/<name>/`: copy `modele/gen.py`, `hyperframes.json` + `package.json` (from `~/Videos/skills-tele/quiz-zoom-mystere/`), `assets/fonts/NotoColorEmoji.ttf`, photos and `profil.jpg` in `assets/img/`, and `audio/mix.py`.
- Edit `LIEUX` (name, display name, photo, focus, lon/lat, final map zoom: ~38000 for a Brazzaville landmark, ~20000-26000 for Pointe-Noire / nature, credit) and `SEG` (id, voice text, screen text with `*accent*` and `|` line breaks). Segment ids `lNa/lNb/lNc` = clues, `lNr` = reveal, `lNf` = fact.
- Prototype without voice: `python3 gen.py --faux-mots` (fake timings), then `python3 gen.py`.
- Real voice (video-plan-continu): tts.py → `voix-brute.wav`, cut the style instruction, `atempo=1.10` → `audio/voix-brute-rapide.wav`, Whisper → `audio/mots-brut.json`. Then `python3 gen.py --pauses` inserts 2.25 s of silence after every clue (countdown) and 1.1 s after every fact (transition) and writes `audio/voix-bodi.wav` + `audio/mots.json`. Then `python3 gen.py` (it prints any word it could not align: check them). Check the voice word by word with Whisper before building.
- Sounds: copy `video-plan-continu/assets/sfx/*` AND this skill's `sfx/*` (static-tv, crt-off, crt-on, bip-scan, alarme-chrono, point-perdu, revelation, tic-chrono, buzzer-faux, ding-vrai, all made with ffmpeg) into the video `sfx/` folder. Mix: `cd audio && python3 mix.py ../sfx bgm.wav <TOTAL> 0.13 0` (the drum roll is trimmed to stop on the reveal). Music different from Wednesday's (e.g. afrique-lets-play-africa or tonight-hiphop, looped).
- `npx -y hyperframes lint` (0 errors). Snapshots at the moments printed by `gen.py` ("SNAPS"), always behind the shared lock when other agents work: `flock /tmp/hf-snap.lock npx -y hyperframes snapshot --at <...> --no-end -o snaps`. Look at: hook frame, the 3 steps of each place, reveal, map (Africa and final point), pause, score, ending.
- Render only with Dieuvit's go: `--workers 3 --no-low-memory-mode`, run directly as a background task. Expect ~2 min 15 of video (about 135 s with 4 places).

## 5. Delivery
- 720p for a quick look; "version optimale" 1080p two-pass ~2800 kb/s (< 50 MB), sent with `hermes send --to "telegram:Dieuvit Haïdide" "MEDIA:<path>"` only after his OK. Never publish.
- With the video: the TikTok description WITH photo credits, the cover prompt, the list of what was checked and what was not.
- After validation: add the 4 places to `quiz-questions.json` (`{"episode": N, "question": "Zoom Mystère : <lieu>", "reponse": "<nom>"}`) and one line in `projects/le-raconteur/about.md`.

## Known pitfalls
- The voice is continuous: without `--pauses` the countdowns overlap the next clue.
- Map paths are recomputed each frame in screen coordinates (no CSS scale), so stroke widths stay right. d3-array + d3-geo are inlined in the composition (no internet at render).
- The magnifier ring and its sharp circle are painted by the clock (`ZC`), not by GSAP: change `LENS` if you change timings.
- Screen text and voice may differ (digits): screen words are spread over the voice words starting at the first matching word; key numbers should still land on the voice.
- During the pause the reticle passes over the "?/6" (minor, accepted in the prototype).
