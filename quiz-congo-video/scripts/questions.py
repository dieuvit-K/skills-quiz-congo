# Base des questions déjà posées (partagée par le Second cerveau).
#   python questions.py liste
#   python questions.py verif <quiz.json>     (code 1 si une question a déjà été posée)
#   python questions.py ajouter <quiz.json>   (note les 5 questions, puis commit et push du cerveau)
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quiz_lib import charger, ev, norm, jetons

REL = "projects/le-raconteur/quiz-questions.json"
VIDES = set("le la les l un une des du de d a au aux en et est sont quel quelle quels quelles comment combien qui que quoi "
            "dans par pour sur avec son sa ses ce cette il elle t on y t-il porte appelle s se congo republique".split())


def cerveau():
    for p in [os.environ.get("SECOND_CERVEAU"), r"H:\Second cerveau", os.path.expanduser("~/second-cerveau"),
              os.path.expanduser("~/Second cerveau")]:
        if p and os.path.isdir(os.path.join(p, ".git")): return p
    sys.exit("Second cerveau introuvable. Le cloner (gh repo clone dieuvit-K/second-cerveau) ou définir SECOND_CERVEAU.")


def git(*a): return subprocess.run(["git", "-C", cerveau(), *a], capture_output=True, text=True)


def lire():
    if git("pull", "--rebase", "--autostash", "-q").returncode: print("ATTENTION : cerveau non mis à jour (git pull a échoué).")
    p = os.path.join(cerveau(), REL)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []


def du_quiz(path):
    Q = charger(path)
    return [{"episode": Q["episode"], "question": ev(q["question"])[0], "reponse": ev(q["choix"][q["bonne"]])[0]}
            for q in Q["questions"]]


def mots(s): return {m for m in jetons(s) if m not in {norm(v) for v in VIDES}}


def comparer(n, base):
    """Retourne (doublons, a_verifier) pour la question n face à la base."""
    dbl, voir = [], []
    for a in base:
        if a["episode"] == n["episode"]: continue
        x, y = mots(n["question"]), mots(a["question"])
        score = len(x & y) / len(x | y) if x | y else 0.0
        meme_rep = norm(n["reponse"]) == norm(a["reponse"])
        if norm(n["question"]) == norm(a["question"]) or score >= 0.6 or (meme_rep and score >= 0.25): dbl.append(a)
        elif meme_rep or score >= 0.4: voir.append(a)
    return dbl, voir


def verif(path):
    base, mauvais = lire(), 0
    for i, n in enumerate(du_quiz(path), 1):
        dbl, voir = comparer(n, base)
        for a in dbl: print(f"DÉJÀ POSÉE  Q{i} « {n['question']} » = ép. {a['episode']} « {a['question']} » ({a['reponse']})")
        for a in voir: print(f"À VÉRIFIER  Q{i} « {n['question']} » proche de l'ép. {a['episode']} « {a['question']} » ({a['reponse']})")
        mauvais += bool(dbl)
    print(f"{len(base)} questions en base, {mauvais} déjà posée(s) dans ce quiz.")
    return mauvais


def ajouter(path):
    base, neuves = lire(), du_quiz(path)
    ep = neuves[0]["episode"]
    base = sorted([a for a in base if a["episode"] != ep] + neuves, key=lambda a: a["episode"])
    ecrire(base)
    git("add", REL)
    git("commit", "-q", "-m", f"Quiz Congo : questions de l'épisode {ep}", "--", REL)
    ok = git("pull", "--rebase", "--autostash", "-q").returncode == 0 and git("push", "-q").returncode == 0
    print(f"Épisode {ep} noté ({len(base)} questions)." + ("" if ok else " ATTENTION : push à refaire."))


def ecrire(base):
    lignes = ",\n".join(" " + json.dumps(a, ensure_ascii=False) for a in base)
    open(os.path.join(cerveau(), REL), "w", encoding="utf-8", newline="\n").write("[\n" + lignes + "\n]\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cmd = sys.argv[1] if len(sys.argv) > 1 else "liste"
    if cmd == "liste":
        for a in lire(): print(f"ép. {a['episode']} · {a['question']} → {a['reponse']}")
    elif cmd == "verif": sys.exit(1 if verif(sys.argv[2]) else 0)
    elif cmd == "ajouter": ajouter(sys.argv[2])
    else: sys.exit("Commandes : liste | verif <quiz.json> | ajouter <quiz.json>")
