---
name: quiz-vrai-ou-faux
description: Dieuvit's approved "Vrai ou Faux 242" quiz video style for Le Raconteur (TikTok @leraconteur242), validated on 2026-12-12 ("j'aime énormément"): a TV game-show set in the colours of Congo (green, yellow, red), 10 true/false statements with a 2-second countdown, VRAI/FAUX buzzers, REAL photos (Wikimedia, cut out) during each question AND each answer, and an ending with Dieuvit's profile photo (subscribe, share, save). Use it whenever Dieuvit asks for a "Vrai ou Faux" episode, a "vrai ou faux" quiz video, the "même style que l'épisode 7", or a new Quiz 100 % Congo episode in true/false format, even if he does not name the skill.
---

# Vrai ou Faux 242 (Le Raconteur)

Talk to Dieuvit in French, short sentences, no long dash. Built on top of the `video-plan-continu` skill (read its SKILL.md, section "Sur le VPS", for voice, Whisper, mix and render commands). This skill only adds the quiz format and the look.

Approved reference: episode 7 v2, `~/Videos/quiz-ep7-v2/` (code `gen.py`, final `quiz-ep7-v2.mp4`). Model code copied in `modele/gen.py`.

## 1. Script (before anything else)
- Follow the `quiz-congo-video` skill (in `~/second-cerveau/skills/`) for research rules: read `projects/le-raconteur/quiz-questions.json`, never reuse a question, check every fact with serious sources, never invent a number.
- 10 statements, mix of true and false (about 4 true / 6 false), varied topics. Statement 1 = strong trap ("Le Congo est plus grand que la France"). Breakers: "Stop ! Tu es à combien sur cinq ?" after 5, a line before 8 ("Les tontons, c'est pour vous !"), "Dernière ! Pas de Google !" before 10. Change the breakers every episode.
- Each statement: "Vrai ou faux ? <statement>" / "Deux, un !" / "Vrai !" or "Faux !" + ONE short fact.
- Ending (keep this, it is what Dieuvit liked): score levels (10/10, 7 à 9, moins de 7), "Écris ton score sur dix et ta ville en commentaire. Abonne-toi ! Partage la vidéo à un ami ! Et enregistre-la pour rejouer plus tard. L'épisode N+1 arrive bientôt." then "Moi, le Raconteur, je ne fais que raconter !".
- Show Dieuvit the speech and wait for his "go". Then ask only what is new (topics, photos he wants); the look is fixed by this skill.

## 2. The look (fixed, approved)
- Background: dark green set (#03170c / #0a3a1f), slowly sliding green-yellow-red diagonal ribbon, green/red/yellow spotlights sweeping, yellow perspective grid floor, coloured bokeh. Colours: green #009543, yellow #fcd116, red #dc241f.
- HUD: tricolour "VRAI OU FAUX 242" pill top left + rolling counter "n/10" top right.
- Two big buzzers VRAI (green) / FAUX (red) always on screen (y 1430). The right one lights up with a halo, the other dims.
- Per statement: yellow "VRAI OU FAUX ?" header, words falling one by one on the voice, a REAL visual from the header on, a yellow countdown ring 2-1 over the darkened visual, the big "VRAI !"/"FAUX !" stamp with tricolour confetti, then the stamp flies to the header and the explanation comes with its own real visual.
- Transitions: Congo flag diagonal bands (function `drapeau`), yellow/green/red iris, whip, grid of yellow squares, white flash for "lights on". Intro title VRAI (green) / OU (yellow) / FAUX (red) / 242 over a waving Congo flag.
- Ending: Dieuvit's profile photo (copy `assets/profil.jpg` of this skill into the video folder `assets/img/`) in a rotating tricolour ring, "+" that becomes ✓, three buttons S'abonner / Partager / Enregistrer, a brown hand 👆🏾 tapping each one exactly on its word, flying share arrows, then the avatar shrinks to the top and the signature appears.

## 3. Photos (Dieuvit, 2026-12-12)
- Real photos first: Wikimedia Commons API (generic User-Agent, no personal data, pause between calls: 429 otherwise). Download with `Special:FilePath/<file>?width=1400`. Note the licence of each photo; CC BY / CC BY-SA photos need the author credited in the TikTok description.
- People and animals: cut out with rembg (`~/.venvs/rembg/bin/python`, `new_session("u2net")`), check the result on a contact sheet (the leatherback turtle cut-out failed: use the photo instead). Landscapes: soft oval mask (class `fondu`), circle opening + slow Ken Burns zoom (`photo_in`).
- Maps: silhouettes from `video-plan-continu/assets/cartes` (Natural Earth), true-scale local projection (`silh`).
- If no free photo exists or it is too heavy: generate it with Flow / Nano Banana (rules of the visual-ad-campaign-director skill), never draw a photo by code.
- Never the Olympic rings logo (protected): show the stadium.

## 4. Build, check, render
- Copy `modele/gen.py` and adapt: word indexes `t(i)` from `audio/mots.json`, the ITEMS list, the QV dict (question visuals) and the answer illustrations. Keep ids unique (a duplicated id made texts overlap in episode 7 v1).
- Sounds: `sfx/` here (buzzer-faux, ding-vrai, tic-chrono, made with ffmpeg) + the sounds of `video-plan-continu/assets/sfx`. Music house-vibez looped (or another one if Dieuvit asks). `modele/mix.py`: `python3 mix.py <sfx dir> bgm.wav <TOTAL> 0.13 0`.
- Check the Bodi voice word by word with Whisper "medium" on doubtful passages before building (episode 7: Bodi said a wrong sentence, regenerated alone and spliced).
- `npx -y hyperframes lint` (0 errors), snapshots of every statement and of the ending, then render with `--workers 3 --no-low-memory-mode` launched directly as a background task (a `nohup ... &` render was cancelled when its shell closed).
- Delivery: 720p for a quick look; "version optimale" = 1080p two-pass at about 2800 kb/s so it stays under the 50 MB Telegram limit, sent with `hermes send --to "telegram:Dieuvit Haïdide" "MEDIA:<path>"`, only after his OK.
- After validation: add the 10 statements to `quiz-questions.json` and one line in `projects/le-raconteur/about.md`.
