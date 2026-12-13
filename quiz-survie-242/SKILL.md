---
name: quiz-survie-242
description: Dieuvit's SUNDAY video for Le Raconteur (TikTok @leraconteur242), "La Survie du dimanche" / "La Survie 242" - a recap quiz of the week's questions (10 to 12, mixed formats true/false, QCM, "devine le lieu", "le mot") where the viewer has 3 lives (3 hearts in Congo colours, a wrong answer costs a heart, dramatic crack) and climbs 5 levels Touriste, Visiteur, Habitué, Mwana Mboka, Légende du 242. The whole video is one continuous ASCENT up a tower in Congo colours (camera always going up, a step per question, a big rise per level, altimeter on the left, each floor bigger and brighter, quitte-ou-double final question, real photo at the summit), TV host tone, REAL photos (Wikimedia), and the approved ending with Dieuvit's profile photo. Use it whenever Dieuvit asks for "la Survie", "la vidéo du dimanche", "le récap de la semaine", "les paliers", "Touriste jusqu'à Légende du 242", "trois cœurs / trois vies", "quiz de survie", "écris ton palier en commentaire", or a special edition for a subscriber milestone, even if he does not name the skill.
---

# La Survie 242 (Le Raconteur, every Sunday)

Talk to Dieuvit in French, short sentences, no long dash. Built on top of `video-plan-continu` (read its SKILL.md, section "Sur le VPS", for voice, Whisper, mix, render) and sister of `quiz-vrai-ou-faux` (same family: Congo colours, TV, real photos, same ending). This skill adds the survival format and the ascent look.

Model: `modele/gen.py` (generator), `modele/mix.py` (mix with music that rises per level), `modele/episode-exemple-script.md` (episode 1 script, sources, doubts). Prototype with fake timings and snapshots: `~/Videos/skills-tele/quiz-survie-242/` (`planche.jpg`).

## 0. Goal (Dieuvit, 2026-12-12)
- **Capture attention from the first frame**: no greeting, no slow start. Frame 1 already shows the 3 big hearts beating, the first words slam ("Trois erreurs, et tu tombes !"). Tension only goes up until the quitte-ou-double.
- **The intro recaps the week** ("Le fleuve, Pointe-Noire, nos armoiries... cette semaine, on a tout vu.") then throws the challenge ("Tu as suivi ? Alors survis !").
- Voice: a very lively, punchy TV host (Bodi x1.10 by default). He teases, puts pressure, calls the comments.

## 1. Script
- Source of the questions: the episodes of the week (Tue Le mot de chez nous, Wed Vrai ou Faux 242, Thu QCM, Fri Zoom Mystère). Dieuvit prepares a **Google Sheet** with all the week's episodes and questions: use it when he sends it. Otherwise `~/second-cerveau/projects/le-raconteur/quiz-questions.json`. This skill is the only one allowed to reuse questions (it is a recap), but **reformulate** them and change the format (a true/false of Wednesday can come back as a QCM; a Zoom Mystère place as "devine le lieu"). Never invent a fact: re-check each one, list the source episode and the source link (`quiz-congo-video` rules).
- 10 questions (12 max), **rising difficulty**, 2 per level (3 allowed), mixed formats: `vf`, `qcm` (2 or 3 choices), `lieu` (blurred real photo), `mot` (word to complete, letter tiles).
- Fixed structure (change the wording every week, keep the beats):
  1. Hook 0-2 s: "Trois erreurs, et tu tombes !" (or a variant).
  2. Week recap (4 themes, one real photo each) + "Tu as suivi ? Alors survis !" -> logo LA SURVIE 242.
  3. Rules in 2 lines: "Trois cœurs. Une erreur, crac ! Un cœur en moins." (the big heart cracks on "crac").
  4. Each level: a teasing line + "On monte ! Palier X !" (breakers: "Trop facile ?", "Là, ça pique.", "Combien de cœurs il te reste ? Dis-le en commentaire !", "Toujours debout ? Respect !").
  5. Each question: type label said by the voice ("Vrai ou faux :", "Devine le lieu :", "Le mot :"), countdown "Deux, un !" in levels 1 to 3, "Trois, deux, un !" in levels 4 and 5, answer first, then ONE short fact (max 8 words) or nothing.
  6. Before the last question: "Dernière, à quitte ou double : une erreur, et tu perds deux cœurs !"
  7. End: "Alors, tu es monté jusqu'où ? Écris ton palier en commentaire !" then the approved call to action ("Abonne-toi, partage à un ami, et enregistre pour rejouer. Dimanche prochain, nouvelle Survie !") and "Moi, le Raconteur, je ne fais que raconter !".
- Rule shown on screen (not said): 3rd heart lost = your level; still one heart at the end = LÉGENDE.
- Length: 75 to 100 s of voice (about 250 to 300 words; Bodi x1.10 reads about 3.25 words/s with pauses).
- Deliver like `quiz-congo-video`: 3 code blocks (speech, TikTok description with photo credits, cover), the sources table, the doubts. Wait for Dieuvit's "go" before any voice.

### Swapping in the questions (one data block)
Everything that changes each week is in **section 1 of `gen.py`**: `INTRO` (hook, recap, challenge, rules), `RECAP_IMAGES`, `PALIERS` (announcement lines), `QD`, `QUESTIONS`, `FIN`, `SOMMET`, `COMMENTAIRE_EXEMPLE`. Markup in texts: `*word*` = accent colour, `[words]` = said by the voice but not written, `{shown|said}` = digits on screen, words in the voice (`{1940|mille neuf cent quarante}`). One question:
```python
dict(p=2, type="qcm", src="ép. 3", q="Combien de *départements&nbsp;:* {12,|douze,} {15|quinze} ou {18&nbsp;?|dix-huit ?}",
     choix=["12","15","18"], dits=["douze","quinze","dix-huit"], bon=1, cd="Deux, un !", rep="*Quinze* !", fait="",
     vq=("carte", ""), vr=("compteur", 15, "départements"))
```
`vq` (question visual): `("photo", file, label)`, `("flou", file, label)` for `lieu`, `("cut", png)`, `("drapeau",)`, `("carte", "?")`, `("calendrier", day, month)`. `vr` (answer visual): `("photo", file, label)`, `("net",)`, `("armoiries", png)`, `("calendrier", day, month)`, `("compteur", n, suffix)`, `("palettes", "1940")`, `("profondeur", 220)`, or `None`. `mot=("LA", "CONGOLAISE")` for the tiles. `qd=True` on the last question.
Then: `python3 gen.py --script` writes `audio/script.txt` (the exact speech for the voice: the screen and the voice can never drift apart).

## 2. The look (the ascent)
Dieuvit's words: "un style où on se déplace vers l'avant, palier par palier... comme tu montes, comme ce sont des étapes. On quitte du plus petit, on remonte. Petit à petit."
- **The tower**: a vertical world of 7 sections (`#monde`): the street, 5 floors, the summit. Floor colours rise green (Touriste) -> bright green (Visiteur) -> yellow-olive (Habitué) -> red (Mwana Mboka) -> gold (Légende). Each floor has a giant engraved number, two light pillars, a platform with a moving grid (wider at each level: 620 -> 1080 px), a tricolour edge, one more spotlight per level (1 to 5) and more rising sparks.
- **The camera always goes up**: a small step (+140 px, whoosh) between two questions of the same level, a big rise (`monter`, 1.1 to 1.6 s, slow-fast-slow, vertical stretch 1.22 + speed lines + `montee` + `whoosh-tunnel`) at each level, the final rise to the summit (real photo `SOMMET`, rotating sun rays, white flash). The camera (`#cam`) also zooms forward slowly the whole time.
- **Altimeter** (left rail, x 0-170, always visible): 5 numbered rungs with names, tricolour fill that rises, glowing ring marker, crown at the top. Content column: x 180-910.
- **HUD**: "LA SURVIE 242" pill top left, 3 hearts green/yellow/red top right, "Q n/10" rolling counter, current level pill ("PALIER 3 · HABITUÉ").
- **Level banner**: "PALIER n" + giant name falling from above, tricolour bar, `niveau` arpeggio, spotlights of the new floor switch on one by one.
- **Hearts**: the big demo heart cracks on "crac" (white crack line, halves fall, red vignette flash, shake, `craquement` + bass). After each answer: hearts shake + "Raté ? −1 ❤️" pill. Quitte ou double: red iris, red vignette, "QUITTE / OU / DOUBLE" slam, "−2 💔", two hearts glowing, drum roll; the red stays during the last countdown, the music drops almost to silence, spotlights converge.
- **Questions**: format chip (VRAI OU FAUX / QUESTION / DEVINE LE LIEU / LE MOT), words falling on the voice, real visual rising like a step, choices as tiles on the floor (QCM A/B/C, VRAI/FAUX), countdown = giant digits slamming + a tricolour fuse burning along the floor + heartbeat (`battement`, louder per level) + camera pulse. Answer: the right tile lights green, the **wrong ones fall into the void**; VRAI/FAUX stamp; `lieu` photo goes sharp + name label; `mot` tiles flip and turn yellow; tricolour confetti.
- **Result**: at the summit, a 5-step staircase grows from Touriste to Légende (crown), sample comment "💬 Mwana Mboka · Brazza", rule pill.
- **Ending (approved, do not change)**: profile photo in rotating tricolour ring (`assets/profil.jpg` -> video `assets/img/`), "+" that becomes ✓, S'abonner / Partager / Enregistrer, brown hand 👆🏾 on each word, share arrows, "Dimanche prochain · nouvelle Survie" pill, avatar rises, signature.
- Different from Vrai ou Faux 242: vertical ascent instead of a fixed set with buzzers, altimeter, hearts, level banners, falling wrong answers, fuse + heartbeat instead of the yellow ring, letter tiles, blurred-photo guessing, summit photo.

## 3. Photos
Same rules as `quiz-vrai-ou-faux`: real photos from Wikimedia Commons (generic User-Agent, 2 to 3 s between calls, `Special:FilePath/<file>?width=1400`), note licence and author (credit CC BY / CC BY-SA authors in the TikTok description: see `modele/credits-photos-episode-1.md`), cut-outs with rembg, never draw a photo by code, never the Olympic rings. Reuse the cut-outs and photos of the week's episodes when possible (same licence notes). The summit photo must be a real Congo landmark (episode 1: tower by the river in Brazzaville, `TOUR 01.jpg`, Leon Bilili, CC BY-SA 4.0).

## 4. Build, check, render
1. Video folder `~/Videos/survie-epN/`: copy `modele/gen.py`, `modele/mix.py` into `audio/`, `hyperframes.json` + `package.json` (from the prototype), `assets/fonts/NotoColorEmoji.ttf`, `assets/img/` (photos + `profil.jpg` + `congo-brazzaville.svg`), `sfx/` = `video-plan-continu/assets/sfx` + `quiz-vrai-ou-faux/sfx` + this skill's `sfx/` (battement, craquement, montee, niveau: made with ffmpeg).
2. Edit section 1 of `gen.py`, then `python3 gen.py --script` -> show Dieuvit the speech, wait for "go".
3. Voice (main session only, quota 10/day): `tts.py audio/script.txt` with Bodi, cut the style read at the start, `atempo=1.10`, `mots.py` -> `audio/mots.json`. Check the transcription word by word (Whisper "medium" on numbers and Lingala words: "Mwana Mboka", "quarante-quatre", "C, F, C, O").
4. `python3 gen.py`: it **aligns the script on Whisper automatically** (difflib; it prints the number of words it could not match: they are interpolated, check them if > 10). Prototype without voice: `python3 gen.py --faux-mots` then `python3 gen.py`.
5. Mix (in `audio/`): loop the music (house-vibez or another), then `python3 mix.py <sfx dir> bgm.wav <TOTAL> 0`. `mix.py` reads `musique.json` written by `gen.py`: music muffled and low at Touriste, louder and brighter at each level, nearly cut during the last countdown, full at the summit.
6. `npx -y hyperframes lint` (0 errors), snapshots of: hook, heart crack, each level banner, one question of each format, the quitte ou double, the last countdown, the summit/staircase, the buttons, the signature (`audio/moments.json` lists the times). Render `--workers 3 --no-low-memory-mode`, launched directly as a background task.
7. Delivery: 720p for a look; 1080p two-pass about 2800 kb/s under 50 MB via `hermes send`, only after Dieuvit's OK. After validation: one line in `projects/le-raconteur/about.md`.

Avoid (seen on the prototype): long texts overlapping the level banner (keep announcement lines short: 2 lines max at 84 px), a long tile word (> 10 letters: tiles shrink automatically, check), the avatar must appear before "Abonne-toi" (gen.py does it), "heavy overlay" lint warning: do not add blurred or clip-path elements in the 7 floors (spotlights are CSS border trapezoids on purpose).

## 5. Special editions (subscriber milestones)
When Dieuvit passes a milestone (next ones: 40 K, 50 K, 100 K followers, to confirm with his real numbers in TikTok Studio, never invented): "La Survie spéciale <N> K".
- Thank-you line in the hook ("On est <N> mille ! Pour fêter ça : la Survie la plus dure de l'année.").
- 12 questions, a 6th level "Ambassadeur du 242" above Légende (add a section to the tower: `NS = 8`, one more rung on the rail), gold everywhere at the summit, confetti burst, the milestone number as a split-flap board at the summit.
- Comment call: "Écris ton palier, et depuis quand tu nous suis."
- Same ending.

## 6. Episode 1 lessons (2026-12-12, "la grande finale", validated voice)
- Dieuvit wants the Survie presented as **"la grande finale de la semaine"**: intro = hook, logo on "Survie", "7 épisodes, 40 questions, on a gardé les 10 plus redoutables" (giant numbers), recap with 3 photo medallions, the 5 levels lighting on the rail, 3 hearts + "crac", then "Tu as suivi toute la semaine ? Alors prouve-le !". Comment calls along the way ("Il te reste combien de cœurs ?") and at the end ("Il te reste combien de cœurs ? Ou tu es tombé à quel palier ?"). Full code of that episode: `modele/gen-episode-1-grande-finale.py` (start from it next Sunday).
- Questions come from Dieuvit's Google Sheet (tab "Questions Posées"): 10 among the week's, at least one per episode, easy to hard. Never all 40 (too long for TikTok).
- Voice: generate in 2 parts, check with Whisper "medium", regenerate only the doubtful lines in one request and splice them (ep. 1: "trois cœurs", "franc CFA", "quitte ou double").
- Alignment: gen.py now maps Whisper digits/acronyms ("2," -> deux, "XAF" -> x a f) and œ, so fewer words are unmatched (33/311 on ep. 1).
- After the first render, `measure events`: ep. 1 had 4 calm passages of 1.1 to 2 s in the intro; fixed with `pousse()` at those times.
