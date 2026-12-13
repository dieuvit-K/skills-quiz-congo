---
name: quiz-congo-video
description: Analyse les vidéos « Quiz 100 % Congo » du compte TikTok Le Raconteur (@leraconteur242) et écrit le script (le speech) du prochain épisode, façon grand jeu télé, pour que les gens restent jusqu'au bout. C'est la porte d'entrée de toute la famille de quiz (calendrier : mardi Le mot de chez nous, mercredi Vrai ou Faux 242, jeudi QCM, vendredi Zoom Mystère, dimanche La Survie). Livre toujours 3 blocs de code : speech, description TikTok, couverture. La vidéo du QCM se fait ensuite avec le skill quiz-qcm-242. Utilise ce skill dès que Dieuvit parle du quiz, du « prochain épisode », du « quiz du jeudi », demande « le script du quiz », « la vidéo du quiz », « analyse les quiz », même s'il ne nomme pas le skill.
---

# Quiz 100 % Congo: analysis + script (the door to the quiz family)

Talk to Dieuvit in French, short sentences, no long dash (— or –). The script itself is in French.

## 0. Harmonised with the quiz family (Dieuvit, 2026-12-12)
- History: on 2026-12-10 Dieuvit made the videos himself with Gemini Neon (episodes 1 to 6). Since 2026-12-12 the quiz videos are made like the other skills of the family, in Congo colours (green #009543, yellow #fcd116, red #dc241f on dark green), TV game show, real photos, Dieuvit's animated ending. Gemini Neon only if Dieuvit asks for it.
- Weekly calendar (5 videos, posted 20h00-20h30): Tuesday `quiz-mot-de-chez-nous`, Wednesday `quiz-vrai-ou-faux`, Thursday QCM (this skill for the script + `quiz-qcm-242` for the video), Friday `quiz-zoom-mystere`, Sunday `quiz-survie-242` (recap "grande finale" of the week's questions, 3 hearts, 5 levels). Monday and Saturday: rest.
- This skill gives every format the same base: analysis of the numbers, fact checking, the question bank, retention rules. Each format skill then adds its own look.
- Where things live: VPS `~/second-cerveau` and `~/.claude/skills/<skill>`; PC `H:\Second cerveau`. Shared copy of every quiz skill in `skills/` of the second brain.

## Rule no. 1: CAPTURE ATTENTION (Dieuvit, 2026-12-12)
- Hook in the first second: no greeting, question 1 (or a provocation tied to it) is the first thing heard and seen.
- No slow start, rising tension, something happens all the time.
- Voice = a very lively, punchy, almost shocking TV host (Bodi, sped up x1.10). Spice the speech: provocations, teasing, suspense lines ("On coupe les lumières… Roulement de tambour…"), challenges to the viewer, calls to comment along the way. "Un vrai jeu de télé."

## Step 1. Read the brain
- `git -C ~/second-cerveau pull` (PC: `H:\Second cerveau`)
- Read `projects/le-raconteur/about.md`, section "Quiz 100 % Congo" (past stats, lessons).
- Read the question bank: `projects/le-raconteur/quiz-questions.json` AND Dieuvit's Google Sheet "Le Raconteur" (id `1Dkaif0RHJ9Wyy320HL6YTlpJcOrwE_aeJpO-SK2IBnA`, tabs "Publications TikTok" (views, likes, comments per episode), "Questions Posées" (every question asked, by episode, format, category, difficulty), "Questions À Venir", "Analyse Commentaires"). Read it with the Google Sheets connector. Never reuse a question (or a near copy, or the same topic with another angle that gives away the answer). Exception: La Survie (Sunday) reuses the week's questions on purpose. Never write in the Sheet without Dieuvit's OK.

## Step 2. Analyse the published quiz videos (TikTok Studio)
Use the built-in browser on the PC, or on the VPS the `navigateur` tool (Claude Chromium, CDP 9223, never Hermes 9222). Account @leraconteur242 must be signed in there; the Sheet tab "Publications TikTok" also gives views, likes and comments. Never type credentials; if signed out, ask Dieuvit to sign in.
1. Open `https://www.tiktok.com/tiktokstudio/content` and read the list (`get_page_text`): every "QUIZ 100 % CONGO" post with views, likes, comments, date.
2. Get each video id: run in the page `[...document.querySelectorAll('a')].map(a=>a.href).filter(h=>/video\/\d+/.test(h))`.
3. For each quiz (at least the last 3, always the latest one), open `https://www.tiktok.com/tiktokstudio/analytics/<id>` and note: views, average watch time, % watched to the end, new followers, traffic sources (For You vs profile), searches that led to the video, the second where most viewers leave.
4. Compare fairly: a video one day old vs another one day old (use past numbers from the brain for that).
5. Optional, if the page allows it: read the top comments of the latest quiz (scores people give, questions they found too easy or wrong, requests for topics).

Deliver to Dieuvit a short table (episode, views, average watch time, finish %, new followers) and 3 to 5 lessons in plain words: what worked, what lost people, what to change in the next script.

## Step 3. Pick the questions (6 by default for the QCM, with one 50/50 joker)
- Levels: PIÈGE (question 1), FACILE, MOYEN, MOYEN (joker 50/50), DIFFICILE, EXPERT. Other formats: see their own skill for the count.
- Question 1 decides everything (viewers leave at 0:01-0:02). It must be a question everybody THINKS they know, with an obvious wrong answer (ep. 3: "12 ou 15 départements ?" gave 100 K views and many searches). Ask yourself: would a Congolese viewer want to comment "moi je savais" or "c'est faux" ?
- Topics people search and argue about win: geography, football, famous people, cities, history dates, everyday life in Congo. Avoid dry technical topics for questions 1 to 3.
- 4 choices each, all credible. Choices of 28 characters max, question of 80 characters max on screen.
- **Check every fact** with serious sources (official sites, Wikipedia with references, press, BnF). If sources disagree on a date or a number, do not use it. Write the sources under the script. Never invent a figure (not even "90 % se trompent" in the caption).

## Step 4. Write the script (the speech) for retention
Goal: people stay to the end and comment. Rules:
- **0 to 2 s**: no greeting, no "bienvenue". First words = question 1 itself, or a provocation tied to it ("Tout le monde se trompe sur celle-là."). Question 1 and its 4 choices on screen from the first frame.
- **Open loops**: announce early what comes later ("La question 5, presque personne ne l'a." / "Reste jusqu'à la fin pour ton score."). Repeat one loop around the middle.
- **Score on screen** the whole time, number of the question, level.
- **Countdown** after each question: 3 s, 5 s for DIFFICILE and EXPERT. Write the silence in the script ("[3 secondes]").
- **Answer**: letter first, then answer, then ONE short fact that surprises (max 2 short sentences). No long explanations: that is where people scroll away.
- **Middle check** after question 3: "Tu es à combien sur 3 ? Écris-le en commentaire."
- **Rhythm breakers**: a short line before questions 4 and 5 ("Les parents, aidez les jeunes !", "Cinq secondes, et pas de tricherie !"). Change them each episode.
- **Grand suspense** on question 1 and the last one: "On coupe les lumières… Roulement de tambour… La bonne réponse… c'est la C !".
- **Joker** once, around the middle: "Tu hésites ? Joker cinquante-cinquante ! On enlève la A… et la C !" (always two wrong answers).
- **End** (same for the whole family): score levels (6/6, 4 ou 5, moins de 4) with a short reaction each, "Écris ton score et ta ville en commentaire ! Abonne-toi ! Partage la vidéo à un ami ! Et enregistre-la pour rejouer plus tard. Le prochain quiz arrive jeudi !", signature "Moi, le Raconteur, je ne fais que raconter !". On screen: Dieuvit's profile photo animation (see quiz-vrai-ou-faux).
- Numbers: digits on screen, letters in the voice line when the voice must read them ("mille neuf cent soixante-cinq").
- Target length of the speech: 2 to 2 min 30 once read with countdowns.
- Also write the TikTok description and the cover description (see Step 5).

## Step 5. Deliver: ALWAYS 3 code blocks in the chat (rule of Dieuvit, 2026-12-10)
Above the blocks: the stats table, the 3 to 5 lessons, and every doubt, in a few short lines. Then exactly 3 code blocks (```), in this order, each ready to copy:
1. **Speech**: ONLY the words the voice says, from the first word to the signature (rule of Dieuvit, 2026-12-10: "juste le speech, pas le script"). No labels (no VOIX, ÉCRAN, RÉPONSE, QUESTION 1), no stage directions, no screen notes, no brackets. The voice reads each question and its 4 choices ("A, Dakar. B, Brazzaville..."), then says the countdown aloud ("Trois, deux, un !", five to one for DIFFICILE and EXPERT), then the answer. Numbers in letters. One short paragraph per moment.
2. **Description**: the TikTok caption on one line: "QUIZ 100 % CONGO · Ép. N 🇨🇬" + question 1 as a hook + "Ton score sur 5 et ta ville en commentaire 👇" + #QuizCongo #242 #CongoBrazzaville #Brazzaville #CultureGenerale. No invented figure.
3. **Couverture**: a very clear description of the cover, usable as a prompt for Gemini: format 9:16 (1080x1920); main text word for word in capitals (question 1, max 6 words per line, max 3 lines); secondary text "QUIZ 100 % CONGO · ÉP. N"; layout (where each text goes, kept in the middle, away from the TikTok buttons on the right and the caption at the bottom); colours of background and text (strong contrast, not white or pale: ep. 4 cover looked white); one visual element tied to question 1; style; what to avoid (small text, clutter, people's faces, fake logos, spelling mistakes). Must be readable on a phone in a thumbnail.

- Also save the 3 blocks in the episode folder (`~/Videos/quiz-ep<N>/episode-<N>-script.md` on the VPS, `H:\Videos\Raconteur\Quiz Congo\` on the PC), with the sources at the end.
- Do nothing else until he answers. No publication. After his "go" on the script, make the video with `quiz-qcm-242` (or the format skill of the day).
- When Dieuvit validates the script: add the questions to `projects/le-raconteur/quiz-questions.json` (`{"episode": N, "question": "...", "reponse": "..."}`), update the single quiz stats line in `about.md`, commit "<Agent> : ...", `pull --rebase`, push.

## Old files
`scripts/`, `assets/`, `exemples/` are the old video pipeline (before 2026-12-10). Not used: the video is now made with `quiz-qcm-242` (VPS).

## Where this skill lives
VPS: `~/.claude/skills/quiz-congo-video`. PC: `~/.agents/skills/quiz-congo-video` (linked from `~/.claude/skills`). Shared copy: `skills/quiz-congo-video/` in the second brain. After any change, update all copies.
