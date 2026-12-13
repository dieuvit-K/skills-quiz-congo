# Bibliothèque commune : lecture du fichier quiz, découpage de la voix en sections et en parties.
import json, re, unicodedata

NOMBRES = ["zéro", "un", "deux", "trois", "quatre", "cinq", "six", "sept", "huit", "neuf", "dix", "onze", "douze",
           "treize", "quatorze", "quinze", "seize", "dix-sept", "dix-huit", "dix-neuf", "vingt", "vingt et un",
           "vingt-deux", "vingt-trois", "vingt-quatre", "vingt-cinq", "vingt-six", "vingt-sept", "vingt-huit",
           "vingt-neuf", "trente"]
LETTRES = "ABCD"
STYLE = "Lis en français comme un animateur de jeu télé, dynamique, avec le sourire et de courtes pauses"


def ev(x):
    """Un champ peut être un texte (même chose à l'écran et à la voix) ou {"ecran":..., "voix":...}."""
    if x is None: return None, None
    if isinstance(x, str): return x, x
    return x.get("ecran", x.get("voix")), x.get("voix", x.get("ecran"))


def charger(path):
    return json.load(open(path, encoding="utf-8"))


def sections(Q):
    """Liste ordonnée de (id_section, [(id_partie, texte_voix, texte_ecran)])."""
    ep = Q["episode"]
    S = []
    acc_e, acc_v = ev(Q["accroche"]["question"])
    S.append(("intro", [
        ("accroche", acc_v, acc_e),
        ("piege", "Attention, piège !", None),
        ("bienvenue", f"Bienvenue dans l'épisode {NOMBRES[ep]} du Quiz cent pour cent Congo.", None),
        ("cinq", "Cinq questions, de plus en plus dures.", None),
        ("comptez", "Comptez vos points,", None),
        ("triche", "et surtout... ne trichez pas !", None),
    ]))
    for n, q in enumerate(Q["questions"], 1):
        parts = [("annonce", q["annonce"], q["annonce"])]
        qe, qv = ev(q["question"])
        parts.append(("question", qv, qe))
        for k, c in enumerate(q["choix"]):
            ce, cv = ev(c)
            parts.append((f"opt{k}", f"{LETTRES[k]} : {cv}.", ce))
        re_, rv = ev(q.get("relance"))
        if rv: parts.append(("relance", rv, re_))
        S.append((f"q{n}", parts))
        rp = [("bonne", "La bonne réponse est...", None), ("lettre", q["reponse_voix"], None)]
        for k, phr in enumerate(q.get("explication", [])):
            rp.append((f"ex{k}", phr, None))
        S.append((f"r{n}", rp))
    S.append(("fin", [
        ("voila", "Et voilà ! Alors, combien sur cinq ?", None),
        ("t5", "Cinq sur cinq ? Vous êtes incollable !", None),
        ("t34", "Trois ou quatre ? Bien joué !", None),
        ("t3", "Moins de trois ? Pas de panique, on apprend ensemble.", None),
        ("comment", "Écris ton score en commentaire, et défie un ami avec ce quiz !", None),
        ("titre", "Quiz cent pour cent Congo : ton pays, tes connaissances, ton défi !", None),
        ("raconteur", "Moi, le Raconteur, je ne fais que raconter !", None),
    ]))
    return S


# morceaux envoyés à Gemini (3 demandes par vidéo : le quota gratuit est de 10 par jour)
MORCEAUX = [["intro", "q1", "r1", "q2"], ["r2", "q3", "r3", "q4"], ["r4", "q5", "r5", "fin"]]


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", s)


def jetons(texte):
    """Découpe en jetons comparables (espaces, tirets, apostrophes)."""
    out = []
    for w in re.split(r"[\s\-'’]+", texte):
        nw = norm(w)
        if nw: out.append(nw)
    return out
