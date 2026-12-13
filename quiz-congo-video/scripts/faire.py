# UNE SEULE COMMANDE pour un épisode du Quiz 100 % Congo.
#   python faire.py <quiz.json> <dossier_video> [--jusqua verif] [--de rendu] [--brouillon] [--forcer]
# Étapes : dossier -> voix -> image -> son -> image (avec le son) -> verif (lint + planche) -> rendu -> mesure
#   --jusqua verif : s'arrête après la planche de contrôle (la regarder avant le rendu)
#   --de rendu     : reprend au rendu
#   --livrer       : copie la vidéo finie dans Téléchargements (sans écraser)
#   --brouillon    : pas de demande Gemini, voix muette et temps estimés (pour tester la mise en page)
import json, os, shutil, subprocess, sys, time, glob
SK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SK)
from quiz_lib import charger, sections, jetons
ETAPES = ["dossier", "voix", "image", "son", "verif", "rendu", "mesure"]
args = sys.argv[1:]
QUIZ, HERE = os.path.abspath(args[0]), os.path.abspath(args[1])
opt = lambda k, d=None: args[args.index(k) + 1] if k in args else d
DE, JUSQUA, BROUILLON = opt("--de", "dossier"), opt("--jusqua", "mesure"), "--brouillon" in args
Q = charger(QUIZ); EP = Q["episode"]
NOM = f"quiz-congo-ep{EP}"
PY = sys.executable
def run(cmd, **kw):
    print(">", " ".join(str(c) for c in cmd[:4]), "...", flush=True)
    subprocess.run(cmd, check=True, shell=(os.name == "nt" and cmd[0] == "npx"), **kw)
def npx(*a): run(["npx", "-y", "hyperframes", *a], cwd=HERE)
def faire(e): return ETAPES.index(DE) <= ETAPES.index(e) <= ETAPES.index(JUSQUA)
t_start = time.time()
if faire("dossier") or faire("voix"):   # jamais deux fois la même question
    r = subprocess.run([PY, os.path.join(SK, "questions.py"), "verif", QUIZ])
    if r.returncode and "--forcer" not in args:
        sys.exit("ARRÊT : remplacer les questions déjà posées (ou --forcer si Dieuvit le demande).")

if faire("dossier"):
    os.makedirs(os.path.join(HERE, "audio"), exist_ok=True); os.makedirs(os.path.join(HERE, "assets"), exist_ok=True)
    json.dump({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
               "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
               "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
               "media": {"autoProxy": True}, "authoringSkill": "hyperframes"},
              open(os.path.join(HERE, "hyperframes.json"), "w"), indent=2)
    open(os.path.join(HERE, "package.json"), "w").write(f'{{ "name": "{NOM}", "private": true, "type": "module" }}\n')
    if os.path.abspath(QUIZ) != os.path.join(HERE, "quiz.json"): shutil.copy(QUIZ, os.path.join(HERE, "quiz.json"))

if faire("voix"):
    if BROUILLON:   # temps estimés : 0,33 s par mot, voix muette
        S = sections(Q); clips = {}
        for s, parts in S:
            t, P = 0.0, {}
            for pid, voix, _ in parts:
                n = len(jetons(voix)); P[pid] = {"t0": round(t, 3), "t1": round(t + n * 0.33, 3), "mots": [round(t + k * 0.33, 3) for k in range(n)]}
                t += n * 0.33 + 0.3
            clips[s] = {"dur": round(t, 3), "parts": P}
        t, cd = 0.30, {}
        for s, _ in S:
            if s.startswith("q"): t += 0.55 if s == "q1" else 1.0
            elif s.startswith("r"):
                n = int(s[1:]); t += 0.30; cd[str(n)] = {"t0": round(t, 3), "dur": float(Q["questions"][n-1].get("rebours", 3))}; t += cd[str(n)]["dur"] + 0.2
            elif s == "fin": t += 3.0
            clips[s]["t0"] = round(t, 3); t += clips[s]["dur"]
        total = round(t + 2.6, 2)
        json.dump({"total": total, "clips": clips, "cd": cd}, open(os.path.join(HERE, "audio", "timeline.json"), "w", encoding="utf-8"), indent=1)
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", str(total), os.path.join(HERE, "audio", "voix.wav")])
        print("VOIX BROUILLON :", total, "s")
    else:
        run([PY, os.path.join(SK, "voix.py"), QUIZ, HERE])

if faire("image"):
    run([PY, os.path.join(SK, "gen_quiz.py"), QUIZ, HERE])
if faire("son"):
    run([PY, os.path.join(SK, "mix.py"), QUIZ, HERE])
    run([PY, os.path.join(SK, "gen_quiz.py"), QUIZ, HERE])     # réécrit la page avec le son

if faire("verif"):
    npx("lint")
    TL = json.load(open(os.path.join(HERE, "audio", "timeline.json"), encoding="utf-8"))
    C = TL["clips"]; ab = lambda s, p: C[s]["t0"] + C[s]["parts"][p]["t1"]
    at = [ab("intro", "accroche"), ab("intro", "bienvenue"), ab("intro", "cinq")]
    for n in range(1, 6):
        at += [ab(f"q{n}", "opt3") + 0.3, TL["cd"][str(n)]["t0"] + TL["cd"][str(n)]["dur"] - 0.4, C[f"r{n}"]["t0"] + C[f"r{n}"]["parts"]["lettre"]["t0"] + 0.5,
               C[f"r{n}"]["t0"] + C[f"r{n}"]["dur"] - 0.3]
    at += [ab("fin", "t3"), ab("fin", "comment"), TL["total"] - 0.5]
    snap = os.path.join(HERE, "snaps"); shutil.rmtree(snap, ignore_errors=True)
    npx("snapshot", "--at", ",".join(f"{x:.2f}" for x in at), "--no-end", "-o", "snaps")
    imgs = sorted(glob.glob(os.path.join(snap, "frame-*.png")))
    lst = os.path.join(snap, "liste.txt")
    open(lst, "w").write("".join(f"file '{p.replace(os.sep, '/')}'\n" for p in imgs))
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-vf", "scale=270:480,tile=9x3:padding=6:color=white", "-frames:v", "1",
         os.path.join(HERE, "planche.jpg")])
    print("PLANCHE :", os.path.join(HERE, "planche.jpg"), f"({len(imgs)} images)")

if faire("rendu"):
    npx("render", "-o", NOM + ".mp4", "--quality", "high", "--fps", "30", "--workers", "2")
if faire("mesure"):
    r = subprocess.run("npx -y hyperframes measure events " + NOM + ".mp4", cwd=HERE, shell=True, capture_output=True, text=True)
    out = r.stdout[r.stdout.find("{"):]
    open(os.path.join(HERE, "mesure.json"), "w", encoding="utf-8").write(out)
    try:
        m = json.loads(out); holds = [e for e in m.get("events", []) if e.get("type") == "hold" and e.get("seconds", 0) > 1.0]
        print("MESURE : images figées > 1 s :", len(holds), "| plus longue :", m["holds"]["longest_s"], "s |", [round(e["t"], 1) for e in holds][:12])
    except Exception as e:
        print("MESURE : lecture impossible", e)
    if "--livrer" in args:   # copie dans Téléchargements, sans jamais écraser une vidéo déjà livrée
        base = os.path.join(os.path.expanduser("~"), "Downloads", f"quiz_100_congo_ep{EP}_9x16")
        dl, k = base + ".mp4", 2
        while os.path.exists(dl): dl, k = f"{base}-v{k}.mp4", k + 1
        shutil.copy(os.path.join(HERE, NOM + ".mp4"), dl); print("COPIE :", dl)
print(f"FINI en {int(time.time()-t_start)} s")
