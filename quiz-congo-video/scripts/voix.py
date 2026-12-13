# Étape VOIX : 3 demandes Gemini -> Whisper -> alignement mot à mot -> sections coupées -> voix.wav + timeline.json
# Usage : python voix.py <quiz.json> <dossier_video>
import base64, difflib, json, os, subprocess, sys, time, urllib.error, urllib.request, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quiz_lib import charger, sections, MORCEAUX, STYLE, jetons

MODELES = ["gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts", "gemini-2.5-flash-preview-tts"]
TEMPO = 1.08


def tts(texte, voix, out):
    body = {"contents": [{"parts": [{"text": STYLE + " :\n\n" + texte}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voix}}}}}
    for modele in MODELES:
        for essai in range(3):
            req = urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/{modele}:generateContent",
                data=json.dumps(body).encode(),
                headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
            try:
                r = json.load(urllib.request.urlopen(req, timeout=400))
                data = base64.b64decode(r["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
                if data[:4] == b"RIFF":
                    open(out, "wb").write(data)
                else:
                    w = wave.open(out, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(data); w.close()
                print("  voix ok :", os.path.basename(out), "avec", modele, flush=True)
                return modele
            except urllib.error.HTTPError as e:
                msg = e.read().decode(errors="replace")
                if e.code == 429 and "per day" in msg:
                    print("  quota du jour atteint pour", modele, "-> modèle suivant", flush=True); break
                print("  erreur", e.code, "attente 40 s", flush=True); time.sleep(40)
            except Exception as e:
                print("  erreur", e, "attente 20 s", flush=True); time.sleep(20)
    raise SystemExit("ÉCHEC : aucune voix Gemini disponible (quota). Réessayer demain ou avec une autre clé.")


def aligner(script_tok, wh):
    """script_tok : jetons du texte. wh : [(jeton, debut, fin)]. Rend [(debut, fin)] pour chaque jeton du texte."""
    sm = difflib.SequenceMatcher(None, script_tok, [w[0] for w in wh], autojunk=False)
    T = [None] * len(script_tok)
    for a, b, size in sm.get_matching_blocks():
        for k in range(size): T[a + k] = (wh[b + k][1], wh[b + k][2])
    connus = [i for i, x in enumerate(T) if x]
    if not connus: raise SystemExit("ÉCHEC : la voix ne correspond pas au texte.")
    for i in range(len(T)):
        if T[i]: continue
        av = max([j for j in connus if j < i], default=None); ap = min([j for j in connus if j > i], default=None)
        if av is None: T[i] = (T[ap][0] - 0.3 * (ap - i), T[ap][0] - 0.3 * (ap - i) + 0.25)
        elif ap is None: T[i] = (T[av][1] + 0.3 * (i - av - 1), T[av][1] + 0.3 * (i - av))
        else:
            f = (i - av) / (ap - av); d = T[av][1] + (T[ap][0] - T[av][1]) * f
            T[i] = (d, d + 0.2)
    return T


def main(quiz, dossier):
    Q = charger(quiz)
    S = dict(sections(Q))
    au = os.path.join(dossier, "audio"); os.makedirs(os.path.join(au, "clips"), exist_ok=True)
    # 1. trois demandes (gardées si déjà faites)
    for i, ids in enumerate(MORCEAUX):
        out = os.path.join(au, f"morceau{i}.wav")
        if os.path.exists(out): continue
        texte = "\n\n".join(" ".join(p[1] for p in S[s]) for s in ids)
        tts(texte, Q.get("voix", "Bodi"), out)
    # 2. Whisper (modèle base : le PC a peu de mémoire)
    import whisper
    m = whisper.load_model("base")
    clips = {}
    for i, ids in enumerate(MORCEAUX):
        wav = os.path.join(au, f"morceau{i}.wav")
        r = m.transcribe(wav, language="fr", word_timestamps=True)
        wh = []
        for seg in r["segments"]:
            for w in seg["words"]:
                for tk in jetons(w["word"]): wh.append((tk, w["start"], w["end"]))
        # jetons du texte, avec leur section et partie
        tok, lieu = [], []
        for s in ids:
            for pid, voix, _ in S[s]:
                for tk in jetons(voix): tok.append(tk); lieu.append((s, pid))
        T = aligner(tok, wh)
        ok = sum(1 for a, b, n in difflib.SequenceMatcher(None, tok, [w[0] for w in wh], autojunk=False).get_matching_blocks() for _ in range(n))
        print(f"  morceau {i} : {ok}/{len(tok)} mots reconnus", flush=True)
        # 3. couper chaque section
        for s in ids:
            idx = [k for k, l in enumerate(lieu) if l[0] == s]
            a = max(0.0, T[idx[0]][0] - 0.08); b = T[idx[-1]][1] + 0.25
            nxt = idx[-1] + 1
            if nxt < len(T): b = min(b, (T[idx[-1]][1] + T[nxt][0]) / 2)
            out = os.path.join(au, "clips", s + ".wav")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", wav, "-af",
                            f"atempo={TEMPO},afade=t=in:d=0.02,afade=t=out:st={max(0,(b-a)/TEMPO-0.05):.3f}:d=0.05",
                            "-ar", "44100", "-ac", "1", out], check=True)
            parts = {}
            for k in idx:
                pid = lieu[k][1]
                t0, t1 = (T[k][0] - a) / TEMPO, (T[k][1] - a) / TEMPO
                p = parts.setdefault(pid, {"t0": t0, "t1": t1, "mots": []})
                p["t1"] = t1; p["mots"].append(round(t0, 3))
            clips[s] = {"dur": round((b - a) / TEMPO, 3), "parts": parts}
    # 4. assembler avec les pauses (comptes à rebours)
    ordre = ["intro"]
    for n in range(1, 6): ordre += [f"q{n}", f"r{n}"]
    ordre.append("fin")
    t, cd = 0.30, {}
    seq = []
    for s in ordre:
        if s.startswith("q"):
            t += 0.55 if s == "q1" else 1.0
        elif s.startswith("r"):
            n = int(s[1:]); t += 0.30
            cd[str(n)] = {"t0": round(t, 3), "dur": float(Q["questions"][n - 1].get("rebours", 3))}
            t += cd[str(n)]["dur"] + 0.20
        elif s == "fin":
            t += 3.0
        clips[s]["t0"] = round(t, 3); seq.append((s, t)); t += clips[s]["dur"]
    total = round(t + 2.6, 2)
    inp, f = [], []
    for i, (s, t0) in enumerate(seq):
        inp += ["-i", os.path.join(au, "clips", s + ".wav")]
        f.append(f"[{i}:a]aformat=sample_rates=44100:channel_layouts=mono,adelay={int(t0*1000)}:all=1[a{i}]")
    f.append("".join(f"[a{i}]" for i in range(len(seq))) + f"amix=inputs={len(seq)}:normalize=0:duration=longest,apad=whole_dur={total},atrim=0:{total}[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(f), "-map", "[o]", "-ar", "44100",
                    os.path.join(au, "voix.wav")], check=True)
    json.dump({"total": total, "clips": clips, "cd": cd}, open(os.path.join(au, "timeline.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"VOIX OK : {total} s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
