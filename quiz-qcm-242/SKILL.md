---
name: quiz-qcm-242
description: Dieuvit's Thursday "Quiz 100 % Congo" multiple-choice (QCM) video style for Le Raconteur (TikTok @leraconteur242): a big TV studio in Congo colours on dark green, a central round screen ringed with chasing light bulbs, 4 lit answer podiums A/B/C/D appearing one by one on the voice, a countdown where the bulbs switch off one by one, a big suspense moment (lights cut, drum roll, podiums flashing, wrong answers falling away one by one), a 50/50 joker once per episode, a row of score tokens, REAL photos (Wikimedia, cut-outs) for every question and every answer, and the approved ending with Dieuvit's profile photo. Use it whenever Dieuvit asks for "le quiz du jeudi", "le QCM", "quiz QCM 242", "quiz à choix multiples", "A B C D", "quatre réponses", "le prochain Quiz 100 % Congo avec des choix", "quiz avec joker" or "le quiz de jeudi", even if he does not name the skill. Not for Vrai ou Faux (Wednesday, skill quiz-vrai-ou-faux) nor La Survie (Sunday).
---

# Quiz QCM 242 (Le Raconteur, Thursday)

Talk to Dieuvit in French, short sentences, no long dash. Built on `video-plan-continu` (read its SKILL.md, section "Sur le VPS", for voice, Whisper, mix and render commands). This skill adds the QCM format and the studio look.

Prototype (2026-12-12, not yet validated by Dieuvit): `~/Videos/skills-tele/quiz-qcm-242/` (code `gen.py`, `snaps/`, `planche.jpg`). Model code: `modele/gen.py`.

## 0. Rule no. 1: CAPTURE ATTENTION (Dieuvit, 2026-12-12)
The main goal of every video is to grab and keep attention.
- **Hook in the first second**: no greeting, no title. Frame 1 = question 1 already on screen (the mystery visual in the round screen, the level pill "PIÈGE", the first words). The intro "Bienvenue dans le Quiz" comes only AFTER question 1 is answered.
- **No slow start, rising tension**: easy question 2, then harder; announce early that the last one is the hardest ("même les tontons vont transpirer"); grand suspense on Q1 and on the last question.
- **Something happens all the time**: bulbs chase, spotlights sweep, LED wall wave, podiums breathe during the countdown, +1 flies to the score row. No still image longer than 1 s.
- **Voice = a very lively, punchy, almost shocking TV host**: short exclamations, provocations ("Tu le vois tous les jours… mais tu ne l'as jamais regardé !"), teasing, challenges, breakers. Bodi, sped up x1.10 to x1.15.

## 1. Script (before anything else)
- Follow `~/second-cerveau/skills/quiz-congo-video/SKILL.md` for research rules (on the VPS: `~/second-cerveau`, not `H:\`): read `projects/le-raconteur/quiz-questions.json`, never reuse a question or a near copy, check every fact with serious sources, never invent a number. If sources disagree, drop the question.
- 5 to 8 questions (6 by default): PIÈGE, FACILE, MOYEN, MOYEN (joker), DIFFICILE, EXPERT. 4 credible choices each (max 28 characters), question max ~80 characters on screen.
- Per question, the voice says: the question, then "A, … ! B, … ! C, … ! D, … !", then the countdown aloud ("Trois, deux, un !"; "Cinq, quatre, trois, deux, un !" for DIFFICILE and EXPERT), then the letter ("B !") and ONE short surprising fact.
- Grand suspense (Q1 and the last one): "On coupe les lumières… Roulement de tambour… La bonne réponse… c'est la C !" (the wrong podiums fall during these words).
- Joker once per episode (around the middle): "Tu hésites ? Joker cinquante-cinquante ! On enlève la A… et la C !" (always two WRONG answers).
- Breakers (change them every episode): score check after Q3 ("Stop ! Tu es à combien sur trois ? Écris-le en commentaire !"), "Les tontons, réveillez-vous !", "Dernière question ! Pas de Google !".
- Ending: score levels (6/6, 4 ou 5, moins de 4), "Écris ton score et ta ville en commentaire ! Abonne-toi ! Partage la vidéo à un ami ! Et enregistre-la pour rejouer plus tard. Le prochain quiz arrive jeudi !" then "Moi, le Raconteur, je ne fais que raconter !".
- Deliver like quiz-congo-video: 3 code blocks (speech, description with photo credits, cover) + sources. Example: `modele/episode-exemple-script.md`. Wait for Dieuvit's "go".

## 2. The look (different from Vrai ou Faux and from La Survie)
- Set: dark green (#03170c / #0a3a1f), back LED wall of vertical light columns with a yellow wave passing, 4 searchlights rising FROM THE FLOOR (green, yellow, red, white) sweeping, haze, glossy floor. Colours: green #009543, yellow #fcd116, red #dc241f. No diagonal flag ribbon, no yellow grid floor, no buzzers (those are Vrai ou Faux). No money ladder or levels climb (that is La Survie).
- Central object: a big ROUND SCREEN (tricolour ring + 28 bulbs chasing). Everything happens in it: mystery visual, photos (circle opening + Ken Burns), countdown digits, joker coin, number on a split-flap board, trophy, and finally Dieuvit's profile photo.
- 4 answer podiums (horizontal lit bars, letter badge A green, B yellow, C red, D tricolour), each lighting up on its letter (rises from below + white flash + shine sweep + "panneau-on" sound).
- Countdown: big digits in the screen + the bulbs switch off one by one + "tic-qcm".
- Reveal: normal = wrong podiums drop, good one turns green with a white outline, confetti, "+1" flies to its token in the score row (top left), screen flips (rotationY) to the answer photo. Grand = lights cut (black veil, spots and bulbs down, "lumieres-off"), drum roll trimmed to the exact length, a white light brush sweeps, podiums flash in a chase, wrong ones fall one by one, then flash + lights back on at the letter.
- Joker: the small "50:50" coin of the HUD flies spinning into the screen, a red slash cuts each eliminated podium which falls, the coin goes back crossed out.
- Words: rise from below with vertical stretch and blur, centred lines; lines exit by squashing (scaleY 0). HUD: "QUIZ 100 % CONGO" pill, "Q n/6" with flipping digit, score tokens, joker coin.
- Transitions: the round screen swallows the whole set and gives it back (disc x9, signature "one shape becomes another"), alternating with tricolour shutters (`F.volets`); white flash only for the suspense lights-on and the ending (max 3).
- Ending: score podiums (columns rising on their words, crown on 6/6, trophy in the screen), then the profile photo appears IN the round screen (screen flip), "+" becomes ✓, three buttons S'abonner / Partager / Enregistrer tapped by the brown hand 👆🏾 exactly on their words, flying share arrows, then the screen shrinks to the top and the signature appears (same ending as Vrai ou Faux, adapted).

## 3. Photos
- Real photos only: Wikimedia Commons API (generic User-Agent, no personal data, 2 to 4 s between calls; 429 = wait and retry), `Special:FilePath/<file>?width=1400`. Note licence + author (`sources/CREDITS-PHOTOS.md`); CC BY / CC BY-SA authors go in the TikTok description.
- One visual per question AND one per answer. The question visual must NOT give the answer away (Q1 flag in grey with a "?", Q3 the writer cut out with no city behind him).
- People: cut out with `~/.venvs/rembg/bin/python` (`new_session("u2net")`), check on a contact sheet; a cut-out can break out of the round screen (head above the ring). Images with embedded text: crop it out.
- Flags and maps: `video-plan-continu/assets/cartes` (public domain). If no free photo exists: Flow / Nano Banana (visual-ad-campaign-director rules). Never draw a photo by code. Never the Olympic rings.

## 4. Build, check, render
- Video folder `~/Videos/<name>/`: copy `modele/gen.py`, `assets/profil.jpg` into `assets/img/`, the photos into `assets/img/`, `NotoColorEmoji.ttf` into `assets/fonts/` (from `~/Videos/quiz-ep7-v2/assets/fonts/`), `hyperframes.json` + `package.json` (from `~/Videos/quiz-ep7-v2/`).
- Edit ONLY the "ÉPISODE" block of `gen.py`: texts are what the voice says; the generator finds every word in `audio/mots.json` by itself (cursor search). Marks: `*word` accent, `^word` reveal instant, `~A` joker eliminates A, `1966=mille` shows 1966 but aligns on "mille", `|` line break. `python3 gen.py` prints the key times (for snapshots) and "REPÈRES NON TROUVÉS" if a word is missing: fix the text or the voice, never ignore it.
- Without a voice yet: copy `modele/mots_factices.py` into `audio/` next to `script.txt`, run it (fake timings) to prototype.
- Voice: `tts.py` Bodi (quota 10/day: split in 2 or 3 chunks at most), Whisper `mots.py`, check word by word ("A", "B", "C", "D" letters especially: the generator falls back if Whisper hears "à" or "c'est").
- Sounds: put `video-plan-continu/assets/sfx/*` and this skill's `sfx/*` (lumieres-off, tic-qcm, bonne-reponse, elimine, joker, panneau-on, made with ffmpeg) in ONE folder, then `modele/mix.py` (`python3 mix.py <sfx dir> bgm.wav <TOTAL> 0.13 0`); the drum roll entry carries its own length (4th field). Music: a track different from Wednesday's.
- `npx -y hyperframes lint` (0 errors), snapshots of: hook, a question with 4 podiums, countdown, suspense, reveal with photo, joker, score, CTA, signature. Render `--workers 3 --no-low-memory-mode` as a direct background task.
- Machine shared with Hermes and other agents: snapshots always behind `flock /tmp/hf-snap.lock`.

## 5. Delivery
- 720p for a quick look; "version optimale" 1080p two-pass ~2800 kb/s under 50 MB, sent with `hermes send --to "telegram:Dieuvit Haïdide" "MEDIA:<path>"` only after his OK.
- After validation: add the questions to `quiz-questions.json` (`{"episode": N, "question": "...", "reponse": "..."}`), one line in `projects/le-raconteur/about.md`, commit with the second-brain rules.
