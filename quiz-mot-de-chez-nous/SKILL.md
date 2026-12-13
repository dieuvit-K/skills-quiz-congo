---
name: quiz-mot-de-chez-nous
description: Dieuvit's TUESDAY video for Le Raconteur (TikTok @leraconteur242), "Le mot de chez nous" - a word quiz made to make comments explode. 3 words or expressions per episode (one Lingala, one Kituba / Munukutuba, one Brazzaville French or street word), each typed big on the page of a giant dictionary on a dark-green TV set in Congo colours, said by the host, 3 meanings A/B/C, a split-flap 3-2-1 countdown with a burning tricolour fuse, the answer (red strike-through on wrong ones, yellow highlighter + "C'EST ÇA !" stamp), then the page turns to "PAROLE D'ANCIEN" (a REAL photo glued on the page, an example sentence typed, its translation, the source). Ends with "Dis-nous en commentaire comment on dit ça chez toi" and the approved ending with Dieuvit's profile photo. Every word comes from a sourced word bank and is validated by Dieuvit first; the native word can be recorded with Dieuvit's own voice. Use it whenever Dieuvit asks for "le mot de chez nous", "la vidéo du mardi", "un quiz de mots", "quiz lingala", "quiz kituba / munukutuba", "les mots de Brazza", "que veut dire ce mot", "comment on dit ça chez toi", or new words for the word bank, even if he does not name the skill.
---

# Le mot de chez nous (Le Raconteur, mardi)

Talk to Dieuvit in French, short sentences, no long dash. Built on `video-plan-continu` (read its SKILL.md, section "Sur le VPS", for voice, Whisper, mix and render commands) and on the sister style `quiz-vrai-ou-faux` (same family: Congo colours, TV, real photos, same ending). This skill adds the word format, the dictionary look and the word-research rules.

Prototype (temporary word timings, no voice): `~/Videos/skills-tele/quiz-mot-de-chez-nous/` (contact sheet `planche.jpg`). Model code: `modele/gen.py`.

## 0. Rule no. 1: CAPTURE ATTENTION (Dieuvit, 2026-12-12)
The main goal of every video is to grab attention and hold it.
- **Hook in the first second**: frame 0 already shows the first word typed huge on the page, and the first spoken word IS the word ("Lóbí !"), followed by a challenge ("je te parie que tu ne sais pas ce qu'il veut dire"). No greeting, no title first: the title comes AFTER word 1 (the book closes on its cover, then reopens).
- **No slow start, rising tension**: word 1 = the trap everybody thinks they know, word 3 = the hardest or funniest ("même les tontons hésitent"). The countdown, the fuse and the drum of the flap clicks build tension every time.
- **Something happens all the time**: words typed on the voice, options sliding in, page turns, photo zoom, floating letters, light sweeps. No still image longer than 1 s (rule of video-plan-continu).
- **Host voice**: a very lively, punchy, almost shocking TV host. Short sentences, exclamations, challenges ("Tu es à combien sur deux ?"), teasing. Write the speech for that.

## 1. Words: research and validation (before anything else)
- **NOTHING goes into a video before Dieuvit validates it.** Pick the 3 words in `references/banque-mots.md` (status "à valider par Dieuvit"), show them to Dieuvit with meaning, source and doubts, and wait for his OK on each word (meaning, spelling, how it is said in Brazzaville / Pointe-Noire). Then mark them "validé (date)" and, after publishing, "utilisé ép. N". Never reuse a word.
- Mix per episode: 1 Lingala, 1 Kituba (Munukutuba), 1 Brazzaville French / street word. Prefer words with a surprise (double meaning: *lóbí* = yesterday AND tomorrow, *mbúla* = rain AND year; literal image: *kudia ntangu* "eat the time"; funny story: *ngembo*).
- Only words with confidence "élevée" go in without discussion; "moyenne" needs Dieuvit's explicit confirmation; "faible" (oral slang, no written source) only if Dieuvit himself gives the meaning. Be honest about it in the script ("source : Dieuvit").
- New words: search serious sources only (published dictionaries, the OIF French-Lingala-Sango dictionary, the FSI Kituba course, the BDLP Congo-Brazzaville base, Wiktionary entries WITH references, university work). Write each new word in the bank with meaning, part of speech, example, source + URL, confidence, status. Never invent a meaning or an example sentence: if the source has none, write "à fournir par Dieuvit".
- Banned: insults, vulgar or sexual words, alcohol, corruption, sorcery, mourning, anything political or ethnic (list in the bank, section E).
- The 3 wrong options must be credible and, when possible, other real words (ex: "un danseur sur échasses" = the *kébé-kébé*). Never a wrong option that mocks a group.

## 2. Script (speech)
Structure (≈ 75 to 90 s), example in `modele/episode-exemple-script.md`:
1. Hook = word 1 itself + challenge (0 to 5 s).
2. Word 1: "Mot numéro un, en lingala. <mot>, c'est quoi ? A : ... B : ... C : ..." / "Trois, deux, un !" / "Réponse X !" + one punchy line / parole d'ancien: example sentence + translation.
3. Title: "Bienvenue dans Le mot de chez nous ! Trois mots, trois secondes chacun. Compte tes points !"
4. Word 2 (same pattern, + "mot à mot" when the literal image is funny, + a bonus expression if sourced).
5. Breaker: "Tu es à combien sur deux ?" + tease for word 3. Change the breakers every episode.
6. Word 3 (same pattern).
7. End: "Alors, ton score sur trois ? Dis-nous en commentaire comment on dit ça chez toi !" then "Abonne-toi ! Partage la vidéo à un ami ! Et enregistre-la. Mardi prochain, trois nouveaux mots." then "Moi, le Raconteur, je ne fais que raconter !".
- Deliver like `quiz-congo-video`: speech block (only the spoken words), TikTok description (credit CC BY / CC BY-SA photo authors), cover prompt; sources and doubts under it. Wait for Dieuvit's "go".
- The speech lives in ONE place: the `SEG` list at the top of `gen.py` (one entry per beat). `python3 gen.py --script` writes `audio/script.txt` for the TTS.

## 3. Pronunciation of the native words (default: Dieuvit's own voice)
Gemini TTS often mispronounces Lingala and Kituba (tones, *ɔ*, *ɛ*, *mb*, *nt*).
- **Default (propose it every time)**: Dieuvit records the native words and example sentences with his own voice (phone, quiet room, one file per word, a short silence before and after). We splice them into the Gemini voice at the right places (ffmpeg `atrim` + `concat`, `loudnorm` to the same level, 20 ms fades), then run Whisper again on the full voice to get the timings.
- If he cannot record: generate with Gemini, then **check the word itself by ear** (and send him the short extract) before building. Whisper cannot judge Lingala; only a human ear can.
- `gen.py` aligns the script on Whisper's `mots.json` with difflib: native words that Whisper mistranscribes are interpolated between their neighbours. Read the alignment report printed by `gen.py` (recognised words / interpolated words) and check the interpolated ones on the snapshots.

## 4. The look (different from Vrai ou Faux 242)
- **Set**: dark green (#03170c / #0a3a1f), horizontal tricolour light sweeps (green, yellow, red) instead of spotlights, floating letters of our languages (ɛ, ɔ, mb, nz, ng, á...) drifting slowly. HUD: "LE MOT DE CHEZ NOUS" pill + three bookmark tabs 1 / 2 / 3 (green, yellow, red) that rise when their word starts.
- **Central object: the giant dictionary** (always on screen, it transforms instead of being replaced): parchment page with a spine shadow, page edges and a hanging tricolour bookmark ribbon. Recto = dictionary entry: language badge (LINGALA green, KITUBA yellow, FRANÇAIS DE BRAZZA red), the headword in big serif (Noto Serif 900, it has the tones and ɔ/ɛ) typed letter by letter with a red caret, the pronunciation / part of speech line, a big "?" watermark that sways until the word is typed, then options A/B/C sliding in on the voice.
- **Countdown**: a big split-flap tile 3, 2, 1 above the book (in the host text area, empty during the countdown) + a tricolour fuse at the bottom of the page burning with a spark. Wooden tick sound.
- **Answer**: red pencil strike-through on the wrong options (sound `rature`), yellow highlighter on the right one, rubber stamp "C'EST ÇA !" (sound `tampon-livre`) with a small book shake and tricolour ink splashes, `bonne-reponse` chime.
- **Parole d'ancien** (verso, after a page turn): red ribbon "PAROLE D'ANCIEN 👴🏾", a REAL photo glued on the page with torn edges and a slow zoom, the example sentence typed word by word (serif italic), the translation in green, the source in small italic at the bottom. The photo can switch on a key word (ngembo: fruit bats, then the stadium).
- **Host words**: typed word by word (typewriter steps) in the top area (y 280 to 560), key words in yellow, lines leaving to the left (paper block style).
- **Transitions**: page turn around the spine (signature "a shape that becomes another"), the book closing on its green leather cover with the gold title (title moment) and reopening, a fast riffle of pages before word 3 (star gesture, once), the last page torn off before the ending, one white flash. Camera always pushing in.
- **Ending**: copied from `quiz-vrai-ou-faux` (profile photo in the rotating tricolour ring, + that becomes ✓, S'abonner / Partager / Enregistrer tapped by the brown hand 👆🏾 exactly on each word, flying share arrows, signature). Before it: big "?/3" score and a typed comment bubble ("Chez nous à Pointe-Noire, on dit…").

## 5. Photos
- Real photos only, to illustrate the usage (markets, river, streets of Brazza, the animal, the dish, the stadium). Wikimedia Commons API with a generic User-Agent (no personal data), 2 s pause between calls (429 otherwise), download `Special:FilePath/<file>?width=1400`. Write licence + author in `assets/img/CREDITS.md`; credit CC BY / CC BY-SA authors in the TikTok description.
- People and animals can be cut out with rembg (`~/.venvs/rembg/bin/python`, `new_session("u2net")`), but here the photo is "glued on the page", so the full photo is usually better. Check every photo on a contact sheet.
- No free photo: generate with Flow / Nano Banana (rules of `visual-ad-campaign-director`). **Never draw a photo by code.** Never the Olympic rings.

## 6. Build, check, render
1. Video folder `~/Videos/<name>/` with `assets/img`, `assets/fonts/NotoColorEmoji.ttf` (copy from `~/Videos/quiz-ep7-v2/assets/fonts`), `hyperframes.json`, `package.json` (copy from the prototype), `assets/img/profil.jpg` (from `assets/` of this skill).
2. Copy `modele/gen.py`, edit `SEG` (speech) and `ITEMS` (word, size of the headword, options, right answer, photo, example, source). Long headword: split it on two lines with `|` (ex: `KUDIA|NTANGU`, 128 px); one line max ≈ 6 to 7 letters at 150 to 210 px (the page text must stay under x 860).
3. `python3 gen.py --script` -> TTS (Bodi, lively) -> splice Dieuvit's recorded words -> Whisper `mots.json` (see video-plan-continu). Prototype without voice: `python3 modele/faux_mots.py` writes fake plausible timings (NEVER for a real render).
4. `python3 gen.py` (prints the alignment report and TOTAL), `npx -y hyperframes lint` (0 errors; the only accepted warning is "file too large").
5. Sounds: one folder `sfx/` in the video folder = the sounds of `video-plan-continu/assets/sfx` + `sfx/` of this skill (`tic-bois`, `bonne-reponse`, `tampon-livre`, `rature`, made with ffmpeg). Music: an African track of `video-plan-continu/assets/musique` (not house-vibez, which is Vrai ou Faux's). `modele/mix.py`: `python3 mix.py ../sfx bgm.wav <TOTAL> 0.13 0`.
6. Snapshots (each word: typed word, options, countdown, stamp, parole d'ancien; title cover; riffle; ending). On a shared VPS: `flock /tmp/hf-snap.lock npx -y hyperframes snapshot --at ... --no-end -o snaps`. Then render with `--workers 3 --no-low-memory-mode` as a background task, Whisper check of the final mix (every French sentence present) and listen to the native words.
7. Delivery: 720p for a quick look; "version optimale" 1080p two-pass about 2800 kb/s (< 50 MB) via `hermes send --to "telegram:Dieuvit Haïdide" "MEDIA:<path>"` only after his OK.
8. After publishing: mark the 3 words "utilisé ép. N" in `references/banque-mots.md` and add one line in `projects/le-raconteur/about.md` of the second brain.

## Known pitfalls (seen on the prototype)
- A `url("data:...")` background inside a `style="..."` attribute breaks the tag (lint error "unclosed tag"): put paper / leather textures in the CSS (`page_css`, `#tranche`).
- Several split-flap boards on the same element repaint each other ("0" shows up): use one board per digit (3, 2, 1) stacked and shown in turn, alphabet "0123".
- Combining accents (yɔ̌) must stay attached to their letter when typing letter by letter (`graphemes()`).
- Popin followed too soon by an exit on the same element: lint "overlapping tweens"; keep at least 0.4 s between them (`max(...)` in the code).
- The page under the turning page must already be visible (z order in `ORDRE`); the turned page is hidden at the end of the turn.
