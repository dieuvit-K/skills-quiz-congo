# La Survie du dimanche · « La Survie 242 » (Le Raconteur, @leraconteur242) · modèle du skill quiz-survie-242
# Concept : récap de la semaine, 10 questions, 3 cœurs (vert, jaune, rouge), 5 paliers Touriste -> Légende du 242.
# Demande visuelle de Dieuvit : « on se déplace vers l'avant, palier par palier... comme tu montes, petit à petit ».
# Donc : une TOUR aux couleurs du Congo, la caméra monte toujours (marche à chaque question, grande montée à
# chaque palier), altimètre à gauche, chaque étage plus grand, plus lumineux, plus intense ; sommet = vraie photo.
#
# Casting (pack-animations) : A mots qui tombent + flou (questions) / bannière qui claque (paliers) · B sortie vers le
# haut + flou · C montée d'étage (étirement + traits de vitesse, nouveau), cœur qui se fend, iris rouge (quitte ou
# double), éclair blanc (sommet) · D compte à rebours géant + mèche, compteur 0 -> 15, palettes 1940, 0 -> 220 m
# · E la tour (pas de cadre) · F étages qui s'allument un par un · G pastilles, tuiles de lettres, chute des mauvaises
# réponses, main 👆🏾 · H vert #009543 / jaune #fcd116 / rouge #dc241f sur nuit verte.
#
# Usage :
#   python3 gen.py --script      -> écrit audio/script.txt (le speech à donner à la voix)
#   python3 gen.py --faux-mots   -> écrit un audio/mots.json factice (prototype sans voix)
#   python3 gen.py               -> lit audio/mots.json (Whisper) et écrit index.html, compositions/film.html, audio/sfx.json,
#                                   audio/musique.json (volume + filtre de la musique par palier, lu par mix.py)
import json, math, os, re, sys, unicodedata, difflib
HERE = os.path.dirname(os.path.abspath(__file__))
SK = os.path.expanduser("~/.claude/skills/video-plan-continu")
sys.path.insert(0, SK + "/scripts")
from gestes import Film

# =====================================================================================================
# 1. LES DONNÉES DE L'ÉPISODE (seul bloc à changer d'une semaine à l'autre)
# Balises : *mot* = couleur d'accent · [mots] = dits par la voix, pas écrits à l'écran ·
#           {affiché|dit par la voix} = on écrit l'un, la voix dit l'autre (chiffres)
# Types : vf (vrai ou faux), qcm (2 ou 3 choix), lieu (photo floue à deviner), mot (mot à compléter, tuiles)
# Visuels : ("photo", fichier, légende) · ("flou", fichier, légende) · ("cut", fichier) · ("drapeau",) ·
#           ("carte", "?") · ("calendrier", jour, mois) | réponse : ("photo", fichier, légende) · ("net",) ·
#           ("armoiries", fichier) · ("calendrier", jour, mois) · ("compteur", valeur, suffixe) · ("palettes", "1940") ·
#           ("profondeur", 220)
# =====================================================================================================
EPISODE = "La Survie 242 · épisode 1 · la grande finale (v2, posée)"
INTRO = [
    ("hook",    "*Trois* *erreurs…* et tu es *éliminé* !"),
    ("finale",  "Mesdames et messieurs, *bonsoir* ! Bienvenue dans la grande *finale* de la semaine… la [Survie !]"),
    ("recap",   "Cette semaine, on t'a posé {*40|quarante} *questions.* Ce soir, on a gardé les {*10|dix} plus *redoutables.*"),
    ("recap2",  "Les *Diables* *rouges,* les *départements,* le *lac* *Télé…* tout *revient* !"),
    ("regles",  "Le principe est simple. Tu as *trois* *cœurs.* À chaque erreur… *crac* ! Tu perds un cœur. Trois erreurs, et c'est *fini* pour toi."),
    ("paliers", "{*5|Cinq} *paliers* t'attendent : de *Touriste…* jusqu'à *Légende* du {*242.|deux cent quarante-deux.}"),
    ("defi",    "Tu as suivi toute la *semaine* ? Alors *prouve-le* ! Que la *finale* commence !"),
]
RECAP_IMAGES = ["themopele.png", "brazza-air.jpg", "likouala.jpg"]   # Diables rouges, départements, lac Télé
PALIERS = [
    dict(nom="Touriste",       annonce="[Premier palier : Touriste.] On *s'échauffe* !"),
    dict(nom="Visiteur",       annonce="*Bravo,* tu es toujours là ! On *monte…* [Palier Visiteur !]"),
    dict(nom="Habitué",        annonce="Ça devient *sérieux.* [Palier Habitué !]"),
    dict(nom="Mwana Mboka",    annonce="*Stop* ! Il te reste combien de *cœurs* ? Écris-le en *commentaire* ! On monte *encore…* [Palier Mwana Mboka !]"),
    dict(nom="Légende du 242", annonce="Toujours debout ? *Respect* ! [Dernier palier… Légende du deux cent quarante-deux !]"),
]
QD = "Et maintenant… la dernière *question.* *Quitte* ou *double* ! Une erreur ici, et tu perds *deux* *cœurs.*"
CD = "Trois, deux, un…"
QUESTIONS = [
    dict(p=0, type="qcm", src="ép. 4", q="[Question numéro un.] Le *surnom* de notre équipe nationale de football : les *Diables* *rouges…* ou les *Léopards&nbsp;?*",
         choix=["Diables rouges", "Léopards"], dits=["Diables", "Léopards"], bon=0, cd=CD, rep="Les *Diables* *rouges* !",
         fait="Les *Léopards,* c'est l'équipe d'en *face,* à *Kinshasa.*", vq=("cut", "themopele.png"), vr=("photo", "kin.jpg", "Kinshasa, juste en face")),
    dict(p=0, type="vf", src="ép. 7", q="[Question numéro deux. Vrai ou faux :] le Congo fête son *indépendance* le {30|trente} *juin.*",
         bon="F", cd=CD, rep="*Faux* !", fait="Chez nous, c'est le {15|quinze} *août.* Le {30|trente} juin, c'est *Kinshasa.*",
         vq=("calendrier", "30", "JUIN"), vr=("calendrier", "15", "AOÛT")),
    dict(p=1, type="qcm", src="ép. 2", q="[Question numéro trois.] Quelle ville est la *capitale* *économique* du Congo : *Pointe-Noire…* ou *Dolisie&nbsp;?*",
         choix=["Pointe-Noire", "Dolisie"], dits=["Pointe-Noire", "Dolisie"], bon=0, cd=CD, rep="*Pointe-Noire* !", fait="Le grand *port* sur l'*Atlantique.*",
         vq=("photo", "pn10.jpg", "Pointe-Noire · Côte sauvage"), vr=None),
    dict(p=1, type="mot", src="ép. 5", q="[Question numéro quatre.] Complète notre *devise* nationale : *Unité…* *Travail…* et ?", mot=("", "PROGRÈS"),
         cd=CD, rep="*Progrès* !", fait="", vq=("cut", "armoiries.png"), vr=None),
    dict(p=2, type="qcm", src="ép. 3", q="[Question numéro cinq.] Combien de *départements* compte le Congo aujourd'hui : {12,|douze,} {15|quinze} ou {18&nbsp;?|dix-huit ?}",
         choix=["12", "15", "18"], dits=["douze", "quinze", "dix-huit"], bon=1, cd=CD, rep="*Quinze* !", fait="Depuis la *réforme* de {2024.|deux mille vingt-quatre.}",
         vq=("carte", ""), vr=("compteur", 15, "départements")),
    dict(p=2, type="qcm", src="ép. 6", q="[Question numéro six.] Combien d'*arrondissements* compte *Brazzaville* : {7…|sept…} ou {9&nbsp;?|neuf ?}",
         choix=["7", "9"], dits=["sept", "neuf"], bon=1, cd=CD, rep="*Neuf* !", fait="Avec *Madibou* et *Djiri.*",
         vq=("photo", "brazza-air.jpg", "Brazzaville vue du ciel"), vr=("compteur", 9, "arrondissements")),
    dict(p=3, type="lieu", src="ép. 6", q="[Question numéro sept. Devine la ville :] la ligne de l'*équateur* la traverse en plein *cœur.*",
         cd=CD, rep="*Makoua* !", fait="Dans la *Cuvette.*", vq=("flou", "makoua.jpg", "Makoua · Cuvette"), vr=("net",)),
    dict(p=3, type="qcm", src="ép. 1", q="[Question numéro huit.] Notre franc *CFA* a un *code* international : {XAF…|X, A, F…} ou {XOF&nbsp;?|X, O, F ?}",
         choix=["XAF", "XOF"], dits=["A", "O"], bon=0, cd=CD, rep="{*XAF&nbsp;!|X, A, F !}", fait="Le franc CFA d'*Afrique* *centrale.*",
         vq=("photo", "beac.jpg", "BEAC · la banque du franc CFA"), vr=("palettes", "XAF")),
    dict(p=4, type="qcm", src="ép. 2", q="[Question numéro neuf.] Qui fut le premier *président* du Congo : *Fulbert* *Youlou…* ou *Alphonse* *Massamba-Débat&nbsp;?*",
         choix=["Youlou", "Massamba-Débat"], dits=["Fulbert", "Alphonse"], bon=0, cd=CD,
         rep="L'abbé Fulbert *Youlou* !", fait="De {1960|mille neuf cent soixante} à {1963.|mille neuf cent soixante-trois.}", vq=("cut", "youlou.png"), vr=("palettes", "1960")),
    dict(p=4, type="qcm", src="ép. 6", qd=True, q="[Question numéro dix.] Le *lac* *Télé,* [le lac du mystérieux Mokélé-Mbembé… il se trouve] dans quel *département* : la *Likouala…* ou la *Sangha&nbsp;?*",
         choix=["Likouala", "Sangha"], dits=["Likouala", "Sangha"], bon=0, cd=CD, rep="La *Likouala* !", fait="",
         vq=("photo", "likouala.jpg", "La Likouala · forêt inondée"), vr=None),
]
FIN = [
    ("bilan", "Alors ? Il te reste combien de *cœurs* ? Ou tu es tombé à quel *palier* ? Écris-le en *commentaire* !"),
    ("cta",   "Abonne-toi, partage à un ami, et enregistre pour rejouer. Dimanche prochain, nouvelle *finale* !"),
    ("sig",   "Moi, le Raconteur, je ne fais que raconter !"),
]
SOMMET = ("tour.jpg", "Brazzaville · tour Nabemba")    # vraie photo du sommet (vue sur le fleuve)
COMMENTAIRE_EXEMPLE = "2 cœurs · Légende ! Brazza"

# =====================================================================================================
# 2. TEXTE -> JETONS (voix / écran) et minutage
# =====================================================================================================
VO = 0.25
TOK = []          # dict(v=mot dit, d=html écran ou None, ac=accent, g=groupe [..] ou None)
SEGS = []         # dict(id, kind, toks=[indices], **data)
def norm(s):
    s = unicodedata.normalize("NFD", s.lower().replace("œ", "oe"))
    return "".join(c for c in s if c.isalnum())
def parse(txt):
    out, g = [], 0
    for m in re.finditer(r"\[([^\]]*)\]|\{([^|}]*)\|([^}]*)\}|(\S+)", txt):
        if m.group(1) is not None:
            g += 1
            for w in m.group(1).split(): out.append(dict(v=w, d=None, ac=False, g=g))
        elif m.group(2) is not None:
            vs = m.group(3).split()
            ac = m.group(2).startswith("*")
            out.append(dict(v=vs[0], d=m.group(2).strip("*"), ac=ac, g=None))
            for w in vs[1:]: out.append(dict(v=w, d=None, ac=False, g=None))
        else:
            w = m.group(4); ac = w.startswith("*")
            w = w.replace("*", "")
            if not norm(w.replace("&nbsp;", "")) and out:        # ponctuation seule : collée au mot d'avant
                p = out[-1]; p["v"] += " " + w
                if p["d"] is not None: p["d"] += "&nbsp;" + w
                continue
            out.append(dict(v=w.replace("&nbsp;", " "), d=w, ac=ac, g=None))
    return out
def seg(sid, txt, kind, **data):
    toks = parse(txt) if txt else []
    i0 = len(TOK); TOK.extend(toks)
    SEGS.append(dict(id=sid, kind=kind, toks=list(range(i0, len(TOK))), txt=txt, **data))
for sid, txt in INTRO: seg(sid, txt, "intro")
qn = 0
for p, pal in enumerate(PALIERS):
    seg(f"p{p}", pal["annonce"], "palier", p=p)
    for q in QUESTIONS:
        if q["p"] != p: continue
        qn += 1
        if q.get("qd"): seg("qd", QD, "qd", n=qn)
        seg(f"q{qn}", q["q"], "question", n=qn, Q=q)
        seg(f"c{qn}", q["cd"], "cd", n=qn)
        seg(f"r{qn}", (q["rep"] + " " + q["fait"]).strip(), "rep", n=qn)
for sid, txt in FIN: seg(sid, txt, "fin")
NQ = qn
S = {s["id"]: s for s in SEGS}

def voix_txt():
    lignes = []
    for s in SEGS:
        if s["kind"] == "rep": lignes[-1] += " " + " ".join(TOK[i]["v"] for i in s["toks"]); continue
        line = " ".join(TOK[i]["v"] for i in s["toks"])
        if s["kind"] == "cd": lignes[-1] += " " + line
        else: lignes.append(line)
    return "\n".join(lignes)

if "--script" in sys.argv:
    os.makedirs(os.path.join(HERE, "audio"), exist_ok=True)
    open(os.path.join(HERE, "audio", "script.txt"), "w", encoding="utf-8").write(voix_txt() + "\n")
    print(voix_txt()); print(len(TOK), "mots"); sys.exit(0)

if "--faux-mots" in sys.argv:          # minutage plausible (Bodi x1,10 : environ 3,2 mots/s avec les pauses)
    W, t = [], 0.0
    for s in SEGS:
        t += 0.12
        for i in s["toks"]:
            w = TOK[i]["v"]
            if s["kind"] == "cd": d = 0.34
            else: d = 0.05 + 0.036 * len(norm(w))
            W.append(dict(mot=w, debut=round(t, 2), fin=round(t + d, 2))); t += d + 0.01
            if s["kind"] == "cd": t += 0.16
            if w.endswith((",",)): t += 0.08
            if w.endswith((":", ";")): t += 0.1
            if w.endswith((".", "!")): t += 0.2
            if w.endswith(("?", "…")): t += 0.28
    json.dump(W, open(os.path.join(HERE, "audio", "mots.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("mots factices :", len(W), "fin", round(t, 2)); sys.exit(0)

# alignement du script sur les mots de Whisper (les mots ratés sont interpolés)
WH = json.load(open(os.path.join(HERE, "audio", "mots.json"), encoding="utf-8"))
# normalisation des mots Whisper (chiffres, sigles épelés, élisions coupées) pour mieux s'aligner sur le script
NUMS = {"1": "un", "2": "deux", "3": "trois", "5": "cinq", "7": "sept", "9": "neuf", "10": "dix", "12": "douze", "15": "quinze",
        "18": "dix-huit", "30": "trente", "40": "quarante", "242": "deux cent quarante-deux", "de": "deux",
        "xaf": "x a f", "xof": "x o f", "2024": "deux mille vingt-quatre", "1960": "mille neuf cent soixante", "1963": "mille neuf cent soixante-trois"}
_M = []
for x in WH:
    m = x["mot"]
    if _M and (m.startswith("'") or m.startswith("-")) and len(m) > 1:
        _M[-1] = dict(_M[-1], mot=_M[-1]["mot"] + m, fin=x["fin"]); continue
    _M.append(dict(x))
_W = []
for x in _M:
    m = x["mot"]; k = norm(m)
    if k in NUMS and (k != "de" or m.endswith(",")):
        parts = NUMS[k].split(); d = (x["fin"] - x["debut"]) / len(parts)
        for j, pp in enumerate(parts): _W.append(dict(mot=pp, debut=round(x["debut"] + j * d, 3), fin=round(x["debut"] + (j + 1) * d, 3)))
        continue
    _W.append(x)
WH = _W
a = [norm(x["v"]) for x in TOK]; b = [norm(x["mot"]) for x in WH]
TT = [None] * len(TOK)
for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
    for k in range(blk.size): TT[blk.a + k] = WH[blk.b + k]["debut"]
known = [i for i, x in enumerate(TT) if x is not None]
for i in range(len(TT)):
    if TT[i] is None:
        lo = max([k for k in known if k < i], default=None); hi = min([k for k in known if k > i], default=None)
        if lo is None: TT[i] = TT[hi] - 0.3 * (hi - i)
        elif hi is None: TT[i] = TT[lo] + 0.3 * (i - lo)
        else: TT[i] = TT[lo] + (TT[hi] - TT[lo]) * (i - lo) / (hi - lo)
manques = sum(1 for x in a if x) - sum(1 for i in known if a[i])
if "--debug" in sys.argv: print("NON ALIGNÉS:", " | ".join(f"{TOK[i]['v']}@{TT[i]:.1f}" for i in range(len(TT)) if i not in set(known)))
def t(i): return round(TT[i] + VO, 3)
if "--pauses" in sys.argv:      # insère des silences : réflexion après la question, suspense avant la réponse, respiration après
    import subprocess
    ins = []
    for k, sg in enumerate(SEGS):
        if sg["kind"] == "cd": ins.append((TT[sg["toks"][0]] - 0.12, 1.2))
        if sg["kind"] == "rep":
            ins.append((TT[sg["toks"][0]] - 0.1, 0.3))
            if k + 1 < len(SEGS): ins.append((TT[SEGS[k + 1]["toks"][0]] - 0.1, 0.6))
    ins.sort()
    src = os.path.join(HERE, "audio", "voix-bodi.wav"); parts = []; f = []; prev = 0.0
    for j, (tt_, d) in enumerate(ins):
        f.append(f"[0]atrim={prev:.3f}:{tt_:.3f},asetpts=PTS-STARTPTS[a{j}]"); f.append(f"anullsrc=r=44100:cl=mono,atrim=0:{d}[z{j}]")
        parts += [f"[a{j}]", f"[z{j}]"]; prev = tt_
    f.append(f"[0]atrim={prev:.3f},asetpts=PTS-STARTPTS[a{len(ins)}]"); parts.append(f"[a{len(ins)}]")
    f.append("".join(parts) + f"concat=n={len(parts)}:v=0:a=1[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", ";".join(f), "-map", "[o]", "-ar", "44100", "-ac", "1",
                    os.path.join(HERE, "audio", "voix-pauses.wav")], check=True)
    print("silences insérés :", len(ins), "total", round(sum(d for _, d in ins), 1), "s"); sys.exit(0)

def t0(sid): return t(S[sid]["toks"][0])
def tfin(sid):
    k = SEGS.index(S[sid])
    return t0(SEGS[k + 1]["id"]) if k + 1 < len(SEGS) else t(S[sid]["toks"][-1]) + 2.0
def trouve(sid, mot, apres=0):
    for i in S[sid]["toks"][apres:]:
        if norm(TOK[i]["v"]) == norm(mot): return t(i)
    return None
FIN_VOIX = round(WH[-1]["fin"] + VO, 2)
TOTAL = round(FIN_VOIX + 2.2, 2)

# =====================================================================================================
# 3. PLATEAU : la tour
# =====================================================================================================
NUIT, NUIT2 = "#03170c", "#0a3a1f"
VERT, JAUNE, ROUGE, BLANC = "#009543", "#fcd116", "#dc241f", "#ffffff"
VERTV, OR = "#1fc463", JAUNE
CP = [VERTV, "#7ee08a", JAUNE, "#ff5148", "#ffd84a"]          # couleur de chaque palier
L, CW = 180, 730                                                # colonne de contenu (rail à gauche)
F = Film(total=TOTAL, fond=NUIT, police="Barlow Condensed")
EMO = "font-family:'Noto Color Emoji'"
IMG = "assets/img/"
H = []
F.style(f"""
  @font-face {{ font-family:'Noto Color Emoji'; src:url('assets/fonts/NotoColorEmoji.ttf') format('truetype'); }}
  .ln {{ position:absolute; left:{L}px; width:{CW}px; font-weight:800; line-height:1.0; white-space:nowrap; color:{BLANC};
         text-shadow:0 6px 24px rgba(0,0,0,.6); z-index:20; }}
  .ln .m {{ display:inline-block; margin-right:.22em; opacity:0; }}
  .ac {{ color:{OR}; }}
  .grp {{ position:absolute; left:0; top:0; width:1080px; height:1920px; }}
  .emo {{ {EMO}; position:absolute; line-height:1; text-align:center; }}
  .pill {{ position:absolute; white-space:nowrap; font-weight:800; border-radius:60px; padding:10px 34px; }}
  .hid {{ opacity:0; }}
  .ph {{ position:absolute; overflow:hidden; border-radius:36px; box-shadow:0 30px 60px rgba(0,0,0,.55); }}
  .ph img {{ position:absolute; left:0; top:0; width:100%; height:100%; object-fit:cover; }}
  .cut {{ position:absolute; filter:drop-shadow(0 24px 40px rgba(0,0,0,.6)); }}
  .sec {{ position:absolute; left:0; width:1080px; height:1920px; overflow:hidden; }}
  .tuile {{ position:absolute; width:64px; height:90px; border-radius:12px; background:#fff; color:{NUIT}; font-size:66px; font-weight:800;
           text-align:center; line-height:90px; box-shadow:0 8px 0 rgba(0,0,0,.35); }}
""")
SH = 1920; NS = 7                                  # 7 sections : rue, 5 paliers, sommet
def ysec(s): return (NS - 1 - s) * SH              # position de la section s dans le monde
H.append('<div id="cam" style="position:absolute;inset:0;transform-origin:540px 960px">')
H.append('<div id="push" style="position:absolute;inset:0;transform-origin:540px 1000px">')
H.append('<div id="asc" style="position:absolute;inset:0;transform-origin:540px 960px">')
H.append(f'<div id="monde" style="position:absolute;left:0;top:{-(NS-1)*SH}px;width:1080px;height:{NS*SH}px">')
FONDS = [("#010a05", "#03170c"), ("#03170c", "#0a3a1f"), ("#0a3a1f", "#0f5a2f"), ("#1d3a06", "#4a5a08"),
         ("#2a0906", "#6a1610"), ("#2a2000", "#7a5a00"), ("#0b2a4a", "#e9a13b")]
for s in range(NS):
    c1, c2 = FONDS[s]
    y = ysec(s)
    out = [f'<div class="sec" id="sec{s}" style="top:{y}px;background:linear-gradient(180deg,{c1} 0%,{c2} 78%,{c1} 100%)">']
    if 1 <= s <= 5:
        lv = s - 1; col = CP[lv]
        out.append(f'<div style="position:absolute;left:0;width:1080px;top:280px;text-align:center;font-size:1150px;font-weight:800;line-height:1;color:{col};opacity:{.05+.015*lv:.3f}">{s}</div>')
        for k, x in enumerate((150, 1000)):            # piliers lumineux
            out.append(f'<div style="position:absolute;left:{x-6}px;top:0;width:12px;height:1920px;background:linear-gradient(180deg,transparent,{col} 30%,{col} 70%,transparent);opacity:{.25+.12*lv:.2f};box-shadow:0 0 {20+10*lv}px {col}"></div>')
        for k in range(lv + 1):                          # projecteurs : un de plus à chaque palier
            x = 540 + (k - lv / 2) * 230
            cc = (VERTV, JAUNE, ROUGE)[k % 3]
            rgb = {"#1fc463": "31,196,99", JAUNE: "252,209,22", ROUGE: "220,36,31"}[cc]
            out.append(f'<div class="spot{s}" id="sp{s}_{k}" style="position:absolute;left:{x-260:.0f}px;top:-100px;width:520px;height:1700px;transform-origin:50% 0;opacity:{.16+.03*lv:.2f};mix-blend-mode:screen">'
                       f'<div style="margin:0 auto;width:70px;height:0;border-bottom:1700px solid rgba({rgb},{1 if lv!=2 else .6});border-left:225px solid transparent;border-right:225px solid transparent;'
                       f'-webkit-mask-image:linear-gradient(180deg,#000,transparent 85%);mask-image:linear-gradient(180deg,#000,transparent 85%);margin-left:0"></div></div>')
        for k in range(6 + 3 * lv):                      # étincelles qui montent (plus nombreuses en haut)
            bx = 200 + (k * 337) % 780; by = 300 + (k * 521) % 1200; r = 10 + (k * 7) % 22
            cc = (VERTV, JAUNE, ROUGE)[k % 3]
            out.append(f'<div class="bk{s}" style="position:absolute;left:{bx}px;top:{by}px;width:{r}px;height:{r}px;border-radius:50%;background:{cc};opacity:{.22+.06*lv:.2f};box-shadow:0 0 18px {cc}"></div>')
        # plateforme de l'étage : plus large à chaque palier, dessus quadrillé qui avance
        w = 620 + 115 * lv
        out.append(f'<div style="position:absolute;left:{540-w/2-60:.0f}px;top:1500px;width:{w+120:.0f}px;height:150px;clip-path:polygon(8% 0,92% 0,100% 100%,0 100%);overflow:hidden;background:linear-gradient(180deg,{c2},#000)">'
                   f'<div class="solg" style="position:absolute;left:0;top:-240px;width:100%;height:600px;background-image:linear-gradient({col}66 3px,transparent 3px),linear-gradient(90deg,{col}66 3px,transparent 3px);background-size:80px 60px"></div></div>')
        out.append(f'<div style="position:absolute;left:{540-w/2-60:.0f}px;top:1645px;width:{w+120:.0f}px;height:26px;background:linear-gradient(90deg,{VERT} 33%,{JAUNE} 33% 66%,{ROUGE} 66%);box-shadow:0 0 {30+12*lv}px {col}"></div>')
        out.append(f'<div style="position:absolute;left:0;top:1671px;width:1080px;height:249px;background:linear-gradient(180deg,#000c,transparent)"></div>')
        # plafond : la dalle de l'étage du dessus, avec son panneau
        out.append(f'<div style="position:absolute;left:0;top:0;width:1080px;height:60px;background:linear-gradient(180deg,#000,{c1});border-bottom:8px solid {CP[min(lv+1,4)]}"></div>')
    if s == 0:   # la rue, au pied de la tour
        out.append(f'<div style="position:absolute;left:0;top:1560px;width:1080px;height:360px;background:linear-gradient(180deg,#0a1f12,#000)"></div>')
        out.append(f'<div style="position:absolute;left:140px;top:300px;width:800px;height:1260px;border:6px solid {VERT}55;border-bottom:none;border-radius:30px 30px 0 0"></div>')
        out.append(f'<div style="position:absolute;left:0;top:0;width:1080px;height:60px;background:#000;border-bottom:8px solid {CP[0]}"></div>')
    if s == 6:   # le sommet : la vraie photo (vue sur Brazzaville)
        out.append(f'<div id="somP" style="position:absolute;left:-40px;top:260px;width:1160px;height:1400px;opacity:.95">'
                   f'<img id="somI" src="{IMG}{SOMMET[0]}" style="width:100%;height:100%;object-fit:cover;object-position:50% 40%"></div>'
                   f'<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(3,23,12,.9) 0%,rgba(3,23,12,.15) 30%,rgba(3,23,12,.2) 60%,rgba(3,23,12,.95) 92%)"></div>')
        for k in range(12):
            out.append(f'<div class="rai" style="position:absolute;left:530px;top:560px;width:20px;height:1400px;transform-origin:50% 0;transform:rotate({k*30}deg);'
                       f'background:linear-gradient(180deg,rgba(252,209,22,.35),transparent 70%)"></div>')
    out.append('</div>')
    H.append("".join(out))
# traits de vitesse (pendant les montées)
for k in range(16):
    x = 170 + (k * 61) % 860; h = 300 + (k * 97) % 500
    H.append(f'<div class="vit" style="position:absolute;left:{x}px;top:{-(k*150)%1900}px;width:{4+k%3*2}px;height:{h}px;border-radius:4px;'
             f'background:linear-gradient(180deg,transparent,{(VERTV,JAUNE,"#fff")[k%3]},transparent);opacity:0;z-index:30"></div>')
H.append('</div>')            # fin #monde
H.append('</div>')            # fin #asc (le #cam reste ouvert : le texte bouge avec la caméra)

# ---------------------------------------------------------------- HUD
COEUR = "M12 21.4C5.6 16.5 1.5 12.6 1.5 8.1 1.5 4.9 4 2.5 7 2.5c2 0 3.8 1 5 2.7 1.2-1.7 3-2.7 5-2.7 3 0 5.5 2.4 5.5 5.6 0 4.5-4.1 8.4-10.5 13.3z"
def coeur_svg(col, w, extra=""):
    return f'<svg width="{w}" height="{w}" viewBox="0 0 24 24" {extra}><path d="{COEUR}" fill="{col}" stroke="#fff" stroke-width="1.1"/></svg>'
H.append(f'<div id="hudT" class="pill" style="left:40px;top:150px;font-size:46px;color:#fff;border:4px solid {JAUNE};background:rgba(3,23,12,.7);z-index:40;opacity:0">'
         f'LA <span style="color:{JAUNE}">SURVIE</span> <span style="color:#ff5148">242</span></div>')
for k, col in enumerate((VERTV, JAUNE, ROUGE)):
    H.append(f'<div id="hc{k}" style="position:absolute;left:{700+k*100}px;top:140px;width:96px;height:96px;z-index:40;opacity:0">{coeur_svg(col, 96)}</div>')
H.append(f'<div id="hudR" class="pill" style="left:700px;top:330px;font-size:40px;background:{ROUGE};color:#fff;z-index:41;opacity:0">Raté&nbsp;? −1 <span style="{EMO}">❤️</span></div>')
col = "".join(f'<div style="height:64px;line-height:64px">{n}</div>' for n in range(1, NQ + 1))
H.append(f'<div id="hudN" style="position:absolute;left:820px;top:250px;height:64px;display:flex;align-items:center;font-weight:800;font-size:54px;color:#fff;z-index:40;opacity:0">'
         f'<span style="color:{OR}">Q</span>&nbsp;<div style="height:64px;overflow:hidden;width:56px;text-align:right"><div id="hudCol">{col}</div></div><div style="color:{OR}">/{NQ}</div></div>')
# bannière du palier en cours (toujours visible)
H.append(f'<div id="hudP" class="pill" style="left:{L}px;top:262px;font-size:40px;background:{CP[0]};color:{NUIT};z-index:40;opacity:0"><span id="hudPt">PALIER 1 · TOURISTE</span></div>')
for p, pal in enumerate(PALIERS):
    H.append(f'<div id="hudP{p}" class="pill" style="left:{L}px;top:262px;font-size:40px;background:{CP[p]};color:{NUIT};z-index:41;opacity:0">PALIER {p+1} · {pal["nom"].upper().replace("242","242")}</div>')
H[-len(PALIERS)-1] = ""          # la pastille générique n'est pas utilisée (une par palier)
# altimètre (rail à gauche)
RY = [1500, 1235, 970, 705, 440]
H.append(f'<div id="rail" style="position:absolute;left:0;top:0;width:170px;height:1920px;z-index:40;opacity:0">'
         f'<div style="position:absolute;left:78px;top:{RY[4]}px;width:14px;height:{RY[0]-RY[4]}px;border-radius:7px;background:rgba(255,255,255,.18)"></div>'
         f'<div id="railF" style="position:absolute;left:78px;top:{RY[4]}px;width:14px;height:{RY[0]-RY[4]}px;border-radius:7px;transform-origin:50% 100%;'
         f'background:linear-gradient(0deg,{VERTV},{JAUNE} 55%,{ROUGE});box-shadow:0 0 18px {JAUNE}"></div>' +
         "".join(f'<div id="rg{i}" style="position:absolute;left:{85-34}px;top:{RY[i]-34}px;width:68px;height:68px;border-radius:50%;background:{NUIT};border:6px solid {CP[i]}88;'
                 f'color:#fff;font-size:40px;font-weight:800;text-align:center;line-height:56px">{i+1}</div>'
                 f'<div id="rl{i}" style="position:absolute;left:0;width:170px;top:{RY[i]+40}px;text-align:center;font-size:25px;font-weight:800;color:#fff;opacity:.45;letter-spacing:.03em;white-space:nowrap">{PALIERS[i]["nom"].upper().replace("LÉGENDE DU 242","LÉGENDE")}</div>'
                 for i in range(5)) +
         f'<div id="railM" style="position:absolute;left:{85-60}px;top:{RY[0]-60}px;width:120px;height:120px;border-radius:50%;border:5px solid {JAUNE};box-shadow:0 0 30px {JAUNE}"></div>'
         f'<div style="position:absolute;left:58px;top:{RY[4]-110}px;font-size:56px;{EMO}">👑</div></div>')

# ================================================================== 4. TEXTE (mots sur la voix)
ENT = []
def wrap(words, size, maxw):
    lines, cur, w = [], [], 0
    for wd in words:
        txt = re.sub("<[^>]+>", "", wd[0]).replace("&nbsp;", " ")
        cw = (len(txt) * 0.43 + 0.22) * size
        if cur and w + cw > maxw: lines.append(cur); cur, w = [], 0
        cur.append(wd); w += cw
    if cur: lines.append(cur)
    return lines
def bloc(bid, idxs, size=92, top=400, left=L, maxw=CW, lh=1.12, align="left"):
    words = [(TOK[i]["d"], t(i), TOK[i]["ac"]) for i in idxs if TOK[i]["d"]]
    if not words: return 0
    lines = wrap(words, size, maxw)
    out = [f'<div class="grp" id="{bid}" style="z-index:20">']
    for li, ln in enumerate(lines):
        sp = []
        for k, (d, tt, ac) in enumerate(ln):
            wid = f"{bid}l{li}w{k}"
            sp.append(f'<span class="m{" ac" if ac else ""}" id="{wid}">{d}</span>')
            ENT.append((f"#{wid}", tt))
        out.append(f'<div class="ln" style="left:{left}px;width:{maxw}px;top:{top + li*size*lh:.0f}px;font-size:{size}px;text-align:{align}">{"".join(sp)}</div>')
    out.append('</div>'); H.append("".join(out))
    return len(lines)
def sortie(sel, tt):
    F.A(f'tl.to("{sel}",{{opacity:0,y:-80,filter:"blur(10px)",duration:0.26,ease:"power2.in"}},{tt:.3f});')
def popin(sel, tt, son="pop", vol=0.22, y=40, s0=0.4):
    F.A(f'tl.fromTo("{sel}",{{opacity:0,scale:{s0},y:{y},filter:"blur(10px)"}},{{opacity:1,scale:1,y:0,filter:"blur(0px)",duration:0.34,ease:"back.out(2)",immediateRender:false}},{tt:.3f});')
    F.A(f'tl.set("{sel}",{{filter:"none"}},{tt+0.35:.3f});')
    if son: F.S(son, tt, vol)
def fade_out(sel, tt, d=0.28):
    F.A(f'tl.to("{sel}",{{opacity:0,scale:0.92,filter:"blur(10px)",duration:{d}}},{tt:.3f});')
def slam(sel, tt, s0=2.2, son="impact-bass-1", vol=0.28):
    F.A(f'tl.fromTo("{sel}",{{opacity:0,scale:{s0},filter:"blur(14px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.3,ease:"back.out(1.8)",immediateRender:false}},{tt-0.06:.3f});')
    F.A(f'tl.set("{sel}",{{filter:"none"}},{tt+0.28:.3f});')
    if son: F.S(son, tt, vol)
def photo(pid, src, left, top, w, h, pos="50% 50%", flou=0):
    f = f"filter:blur({flou}px);" if flou else ""
    return (f'<div class="ph" id="{pid}" style="left:{left}px;top:{top}px;width:{w}px;height:{h}px;opacity:0">'
            f'<img id="{pid}i" src="{IMG}{src}" style="object-position:{pos};{f}"></div>')
def photo_in(pid, tt, duree_kb=4.0, son="whoosh-short"):
    """La photo monte d'une marche (de bas en haut, flou de vitesse), puis zoom lent."""
    F.A(f'tl.fromTo("#{pid}",{{opacity:0,y:260,scaleY:1.18,filter:"blur(12px)"}},{{opacity:1,y:0,scaleY:1,filter:"blur(0px)",duration:0.42,ease:"power3.out",immediateRender:false}},{tt-0.05:.3f});')
    F.A(f'tl.set("#{pid}",{{filter:"none"}},{tt+0.4:.3f});')
    F.A(f'tl.fromTo("#{pid}i",{{scale:1.0}},{{scale:1.12,x:-16,duration:{duree_kb:.2f},ease:"none",immediateRender:false}},{tt+0.4:.3f});')
    if son: F.S(son, tt, 0.25)

def pousse(tt, f):
    F.A(f'tl.fromTo("#push",{{scale:1}},{{scale:{1+f:.3f},duration:0.15,ease:"power2.out",yoyo:true,repeat:1,immediateRender:false}},{tt:.3f});')

# ================================================================== 5. LA MONTÉE (caméra qui monte)
VUE = {"y": 0.0}
MONTEES = []
def monter(tt, vers_y, duree=1.3, grande=True):
    """La caméra monte : le monde descend (lent-rapide-lent), étirement vertical + traits de vitesse."""
    F.A(f'tl.to("#monde",{{y:{vers_y:.0f},duration:{duree:.2f},ease:"power3.inOut",overwrite:"auto"}},{tt:.3f});')
    if grande:
        F.A(f'tl.to("#asc",{{scaleY:1.22,duration:{duree/2:.2f},ease:"power2.in"}},{tt:.3f});tl.to("#asc",{{scaleY:1,duration:{duree/2:.2f},ease:"power2.out"}},{tt+duree/2:.3f});')
        F.A(f'tl.fromTo(".vit",{{opacity:0,y:-600}},{{opacity:0.85,y:900,duration:{duree*0.8:.2f},ease:"power1.in",immediateRender:false}},{tt+duree*0.1:.3f});')
        F.A(f'tl.to(".vit",{{opacity:0,duration:0.2}},{tt+duree*0.92:.3f});')
        F.S("montee", tt, 0.3); F.S("whoosh-tunnel", tt + 0.15, 0.3)
    else:
        F.S("whoosh-short", tt + 0.1, 0.22)
    VUE["y"] = vers_y; MONTEES.append(tt)

# ================================================================== 6. INTRO (accroche dès la 1re image)
th = t0("hook")
# image 1 : trois grands cœurs déjà là, qui battent
H.append('<div class="grp" id="hk" style="z-index:25">' + "".join(
    f'<div id="hk{k}" style="position:absolute;left:{150+k*270}px;top:880px;width:240px;height:240px">{coeur_svg(c, 240)}</div>'
    for k, c in enumerate((VERTV, JAUNE, ROUGE))) + '</div>')
F.A('tl.set("#hk0,#hk1,#hk2",{opacity:1},0);')
F.A('tl.fromTo("#hk0,#hk1,#hk2",{scale:1},{scale:1.12,duration:0.14,ease:"power2.out",yoyo:true,repeat:5,stagger:0.05,immediateRender:false},0);')
F.S("battement", 0.02, 0.5); F.S("battement", 0.62, 0.45)
H.append(f'<div class="grp" id="hkT" style="z-index:24">'
         f'<div id="hkA" style="position:absolute;left:0;width:1080px;top:380px;text-align:center;font-size:190px;font-weight:800;color:#fff;line-height:1;opacity:0;text-shadow:0 10px 0 rgba(0,0,0,.4)">TROIS</div>'
         f'<div id="hkB" style="position:absolute;left:0;width:1080px;top:570px;text-align:center;font-size:150px;font-weight:800;color:{OR};line-height:1;opacity:0">ERREURS</div>'
         f'<div id="hkC" style="position:absolute;left:0;width:1080px;top:1250px;text-align:center;font-size:104px;font-weight:800;color:#fff;line-height:1;opacity:0">et tu es <span style="color:#ff3b30">ÉLIMINÉ&nbsp;!</span></div></div>')
it = S["hook"]["toks"]
slam("#hkA", min(t(it[0]), 0.3), 2.0, "impact-bass-1", 0.3)
slam("#hkB", t(it[1]), 1.8, "pop", 0.25)
slam("#hkC", t(it[2]), 1.6, None)
ttomb = t(it[5])
F.A(f'tl.to("#hk0,#hk1,#hk2",{{y:1300,rotation:(i)=>[-40,25,60][i],scaleY:1.3,filter:"blur(10px)",duration:0.6,ease:"power3.in",stagger:0.06}},{ttomb:.3f});')
F.S("whoosh-tunnel", ttomb + 0.1, 0.4); F.S("thump", ttomb + 0.6, 0.3)
F.impact_secousse("#cam", ttomb + 0.05, 12)
F.A(f'tl.to("#hkT",{{opacity:0,y:-120,filter:"blur(12px)",duration:0.3,ease:"power2.in"}},{t0("finale")-0.32:.3f});')
# la grande finale : logo LA SURVIE 242 qui claque
ft = S["finale"]["toks"]
bloc("fiT", ft, 80, top=180)
tsv = t([i for i in ft if TOK[i]["g"]][0])
H.append(f'<div class="grp" id="logo" style="z-index:26;opacity:0">'
         f'<div style="position:absolute;left:190px;top:920px;width:700px;height:467px;opacity:.3"><img src="{IMG}congo-brazzaville.svg" style="width:700px;height:467px;border-radius:24px"></div>'
         f'<div id="lg1" style="position:absolute;left:0;width:1080px;top:960px;text-align:center;font-size:110px;font-weight:800;color:#fff;letter-spacing:.1em">LA</div>'
         f'<div id="lg2" style="position:absolute;left:0;width:1080px;top:1060px;text-align:center;font-size:260px;font-weight:800;color:{OR};line-height:1;text-shadow:0 12px 0 rgba(0,0,0,.4)">SURVIE</div>'
         f'<div id="lg3" style="position:absolute;left:0;width:1080px;top:1320px;text-align:center;font-size:170px;font-weight:800;color:#ff3b30;line-height:1;text-shadow:0 0 40px #ff3b3088">242</div>'
         f'<div id="lg4" class="pill" style="left:300px;top:1520px;font-size:52px;background:#fff;color:{NUIT}">la grande finale</div></div>')
tfi = trouve("finale", "finale") or t(ft[3])
F.A(f'tl.fromTo("#push",{{scale:1}},{{scale:1.06,duration:0.25,ease:"power3.out",yoyo:true,repeat:1,immediateRender:false}},{tfi:.3f});'); F.S("impact-bass-1", tfi, 0.22)
F.A(f'tl.set("#logo",{{opacity:1}},{tsv-0.1:.3f});')
for k, sel in enumerate(("#lg1", "#lg2", "#lg3", "#lg4")):
    F.A(f'tl.fromTo("{sel}",{{opacity:0,scale:{2.2 if k==1 else 1.5},filter:"blur(14px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.32,ease:"back.out(2)",immediateRender:false}},{tsv-0.08+k*0.12:.3f});')
F.A(f'tl.set("#lg1,#lg2,#lg3,#lg4",{{filter:"none"}},{tsv+0.6:.3f});')
F.A(f'tl.to("#lg2",{{scale:1.06,duration:0.35,yoyo:true,repeat:1,ease:"sine.inOut"}},{tsv+0.6:.3f});')
F.S("impact-bass-2", tsv, 0.35); F.S("sparkle", tsv + 0.3, 0.2)
F.A(f'tl.fromTo("#push",{{scale:1}},{{scale:1.12,duration:0.2,ease:"power4.in",immediateRender:false}},{tsv-0.15:.3f});tl.to("#push",{{scale:1,duration:0.5,ease:"back.out(2)"}},{tsv+0.05:.3f});'); F.S("whoosh-short", tsv - 0.1, 0.35)
sortie("#fiT", t0("recap") - 0.3)
F.A(f'tl.to("#logo",{{opacity:0,y:-300,scale:0.5,filter:"blur(12px)",duration:0.35,ease:"power2.in"}},{t0("recap")-0.3:.3f});')
# récap 1 : 7 épisodes, 40 questions, les 10 plus redoutables (chiffres géants qui claquent)
rt = S["recap"]["toks"]
bloc("rcT", rt, 92, top=400)
nums = [i for i in rt if TOK[i]["d"] and TOK[i]["d"][0].isdigit()]
NX = [(260, "40", JAUNE), (640, "10", ROUGE)]
H.append('<div class="grp" id="rcN" style="z-index:19">' + "".join(
    f'<div id="rcn{k}" style="position:absolute;left:{x-40}px;top:1150px;width:{200 if len(v)>1 else 160}px;text-align:center;font-size:230px;font-weight:800;color:{c};line-height:1;opacity:0;text-shadow:0 0 50px {c}88, 0 10px 0 rgba(0,0,0,.4)">{v}</div>'
    f'<div id="rcl{k}" class="pill" style="left:{x-40}px;top:1410px;font-size:40px;background:rgba(0,0,0,.5);color:#fff;opacity:0">{("questions","gardées")[k]}</div>'
    for k, (x, v, c) in enumerate(NX)) + '</div>')
for k, i in enumerate(nums[:2]):
    slam(f"#rcn{k}", t(i) - 0.04, 2.4, "impact-bass-1" if k == 1 else "pop", 0.28)
    popin(f"#rcl{k}", t(i) + 0.25, None)
if len(nums) >= 2:
    F.A(f'tl.to("#rcn0",{{opacity:0.35,scale:0.85,duration:0.3}},{t(nums[1])-0.1:.3f});')
    F.A(f'tl.to("#rcn1",{{scale:1.12,duration:0.25,yoyo:true,repeat:3}},{t(nums[1])+0.4:.3f});')
    pousse(t(nums[1]), 0.03)
sortie("#rcT", t0("recap2") - 0.3)
F.A(f'tl.to("#rcN",{{opacity:0,y:-200,scale:0.8,filter:"blur(12px)",duration:0.35,ease:"power2.in"}},{t0("recap2")-0.3:.3f});')
# récap 2 : un médaillon photo par thème, tamponné « ✓ VU »
rt2 = S["recap2"]["toks"]
bloc("rc2T", rt2, 84, top=380)
def premier(sid, mot):
    for i in S[sid]["toks"]:
        if norm(TOK[i]["v"]) == norm(mot): return i
    return S[sid]["toks"][0]
groupes = [premier("recap2", "Diables"), premier("recap2", "quinze"), premier("recap2", "lac")]
MX = [(140, 900), (400, 1140), (660, 900)]
H.append('<div class="grp" id="rcM" style="z-index:19">' + "".join(
    f'<div id="rcm{k}" style="position:absolute;left:{x}px;top:{y}px;width:280px;height:280px;border-radius:50%;overflow:hidden;opacity:0;'
    f'border:8px solid {(VERTV,JAUNE,ROUGE)[k]};background:{NUIT2};box-shadow:0 20px 40px rgba(0,0,0,.5)">'
    f'<img src="{IMG}{RECAP_IMAGES[k]}" style="width:100%;height:100%;object-fit:{"contain" if RECAP_IMAGES[k].endswith(".png") else "cover"};object-position:50% 20%"></div>'
    f'<div id="rcv{k}" class="pill" style="left:{x+170}px;top:{y+220}px;font-size:40px;background:{VERT};color:#fff;opacity:0">✓ VU</div>'
    for k, (x, y) in enumerate(MX)) + '</div>')
for k, i in enumerate(groupes):
    F.A(f'tl.fromTo("#rcm{k}",{{opacity:0,y:300,scale:0.5,rotation:{(-1)**k*20}}},{{opacity:1,y:0,scale:1,rotation:0,duration:0.4,ease:"back.out(1.7)",immediateRender:false}},{t(i)-0.05:.3f});')
    F.S("pop", t(i), 0.24)
tvu = trouve("recap2", "revient") or t(rt2[-1])
for k in range(3):
    popin(f"#rcv{k}", tvu - 0.25 + k * 0.1, "click" if k == 0 else None, 0.3)
F.A(f'tl.to("#rcm0,#rcm1,#rcm2",{{y:-20,duration:0.3,yoyo:true,repeat:1,stagger:0.08}},{tvu:.3f});')
sortie("#rc2T", t0("regles") - 0.3)
F.A(f'tl.to("#rcM",{{opacity:0,y:-200,scale:0.8,filter:"blur(12px)",duration:0.35,ease:"power2.in"}},{t0("regles")-0.3:.3f});')
# les 5 paliers : l'altimètre apparaît, les barreaux s'allument du bas vers le haut
pt = S["paliers"]["toks"]
bloc("plT", pt, 96, top=420)
tpl = t(pt[0])
F.A(f'tl.fromTo("#rail",{{opacity:0,x:-160}},{{opacity:1,x:0,duration:0.4,ease:"power3.out",immediateRender:false}},{tpl-0.1:.3f});'); F.S("whoosh-short", tpl - 0.1, 0.3)
ttou = trouve("paliers", "Touriste…") or trouve("paliers", "Touriste") or tpl + 0.8
tleg = trouve("paliers", "Légende") or ttou + 1.0
for i in range(5):
    tt_ = ttou + (tleg - ttou) * i / 4
    F.A(f'tl.to("#rg{i}",{{scale:1.35,duration:0.15,yoyo:true,repeat:1,ease:"power2.out"}},{tt_:.3f});')
    F.A(f'tl.to("#rl{i}",{{opacity:1,duration:0.2}},{tt_:.3f});')
    F.S("click-soft", tt_, 0.2)
F.A(f'tl.fromTo("#railF",{{scaleY:0.001}},{{scaleY:1,duration:{max(0.6,tleg-ttou):.2f},ease:"power2.inOut",immediateRender:false}},{ttou:.3f});')
F.A(f'tl.to("#railF",{{scaleY:0.001,duration:0.4,ease:"power2.in"}},{t0("defi")-0.1:.3f});')
sortie("#plT", t0("defi") - 0.3)
F.A(f'tl.fromTo("#hudT",{{opacity:0,y:-80}},{{opacity:1,y:0,duration:0.35,ease:"back.out(2)",immediateRender:false}},{t0("regles")-0.2:.3f});')
# règles : trois cœurs dans le HUD, puis démonstration « crac » : un grand cœur se fend
gt = S["regles"]["toks"]
bloc("rgT", gt, 80, top=400)
tcoe = trouve("regles", "trois") or t(gt[2])
tune = trouve("regles", "une") or t(gt[4])
for k in range(3):
    F.A(f'tl.fromTo("#hc{k}",{{opacity:0,x:{-300+k*-100},y:800,scale:3,filter:"blur(10px)"}},{{opacity:1,x:0,y:0,scale:1,filter:"blur(0px)",duration:0.5,ease:"power3.out",immediateRender:false}},{tcoe-0.1+k*0.1:.3f});')
    F.S("pop", tcoe + k * 0.1 + 0.3, 0.22)
F.A(f'tl.set("#hc0,#hc1,#hc2",{{filter:"none"}},{tcoe+0.8:.3f});')
tcr = trouve("regles", "crac") or t(gt[4])
ZL = "0 0,50% 0,44% 22%,57% 40%,44% 58%,56% 76%,50% 100%,0 100%"
ZR = "50% 0,100% 0,100% 100%,50% 100%,56% 76%,44% 58%,57% 40%,44% 22%"
H.append(f'<div class="grp" id="cr" style="z-index:27">'
         f'<div id="crL" style="position:absolute;left:290px;top:1000px;width:500px;height:500px;clip-path:polygon({ZL});opacity:0">{coeur_svg("#ff2d2d", 500)}</div>'
         f'<div id="crR" style="position:absolute;left:290px;top:1000px;width:500px;height:500px;clip-path:polygon({ZR});opacity:0">{coeur_svg("#ff2d2d", 500)}</div>'
         f'<svg style="position:absolute;left:290px;top:1000px" width="500" height="500"><polyline id="crZ" points="250,40 220,130 285,210 220,290 280,380 250,470" fill="none" stroke="#fff" stroke-width="12" stroke-linejoin="round" '
         f'pathLength="100" stroke-dasharray="100" stroke-dashoffset="100" opacity="0"/></svg>'
         f'<div id="crM" class="pill" style="left:420px;top:1540px;font-size:90px;background:#fff;color:{ROUGE};opacity:0">−1</div></div>'
         f'<div id="flR" style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 50%, rgba(220,36,31,0) 30%, rgba(220,36,31,.85) 100%);opacity:0;z-index:28"></div>')
popin("#crL,#crR", tune - 0.1, "battement", 0.5, 0, 0.6)
F.A(f'tl.to("#crL,#crR",{{scale:1.08,duration:0.12,yoyo:true,repeat:1}},{tcr-0.35:.3f});')
F.A(f'tl.set("#crZ",{{opacity:1}},{tcr-0.06:.3f});tl.to("#crZ",{{strokeDashoffset:0,duration:0.14,ease:"power4.in"}},{tcr-0.06:.3f});')
F.A(f'tl.to("#crL",{{x:-200,y:900,rotation:-28,opacity:0,filter:"blur(8px)",duration:0.75,ease:"power2.in"}},{tcr+0.12:.3f});')
F.A(f'tl.to("#crR",{{x:200,y:920,rotation:30,opacity:0,filter:"blur(8px)",duration:0.75,ease:"power2.in"}},{tcr+0.12:.3f});')
F.A(f'tl.to("#crZ",{{opacity:0,duration:0.1}},{tcr+0.12:.3f});')
F.A(f'tl.fromTo("#flR",{{opacity:0}},{{opacity:1,duration:0.08,immediateRender:false}},{tcr:.3f});tl.to("#flR",{{opacity:0,duration:0.6,ease:"power2.out"}},{tcr+0.1:.3f});')
F.S("craquement", tcr, 0.55); F.S("impact-bass-2", tcr + 0.02, 0.3)
F.impact_secousse("#cam", tcr, 18)
slam("#crM", tcr + 0.25, 2.0, None)
F.A(f'tl.to("#hc2",{{x:-8,duration:0.05,yoyo:true,repeat:5}},{tcr:.3f});')
fade_out("#crM", t0("paliers") - 0.3); sortie("#rgT", t0("paliers") - 0.3)


# défi : « Tu as suivi toute la semaine ? Alors prouve-le ! »
dt = S["defi"]["toks"]
bloc("dfT", dt, 110, top=600)
tpr = trouve("defi", "prouve-le") or t(dt[-1])
F.A(f'tl.to("#dfT",{{scale:1.08,duration:0.2,yoyo:true,repeat:1}},{tpr:.3f});'); F.S("impact-bass-2", tpr, 0.3)
F.impact_secousse("#cam", tpr + 0.03, 10)
sortie("#dfT", t0("p0") - 0.3)
tsv = tsv; tcr = tcr

# ================================================================== 7. PALIERS : la montée d'étage
def palier(p):
    sg = S[f"p{p}"]; tk = sg["toks"]
    grp = [i for i in tk if TOK[i]["g"]]
    gl = TOK[grp[-1]]["g"] if grp else None
    tb = t([i for i in tk if TOK[i]["g"] == gl][0]) if grp else t(tk[0])        # bannière : sur « Palier ... »
    tm = trouve(sg["id"], "monte") or trouve(sg["id"], "monte !")
    tst = (tm - 0.05) if tm else tb - 1.1
    dur = max(1.1, min(1.6, tb - tst + 0.25))
    monter(tst, (p + 1) * SH, dur)
    bloc(f"pa{p}", tk, 84, top=420)
    # bannière géante PALIER n · NOM
    H.append(f'<div class="grp" id="pb{p}" style="z-index:26;opacity:0">'
             f'<div id="pb{p}a" style="position:absolute;left:0;width:1080px;top:960px;text-align:center;font-size:90px;font-weight:800;color:#fff;letter-spacing:.2em">PALIER {p+1}</div>'
             f'<div id="pb{p}b" style="position:absolute;left:0;width:1080px;top:1070px;text-align:center;font-size:{150 if len(PALIERS[p]["nom"])<10 else 124}px;font-weight:800;color:{CP[p]};line-height:1.05;'
             f'text-shadow:0 0 50px {CP[p]}aa, 0 10px 0 rgba(0,0,0,.4);white-space:nowrap">{PALIERS[p]["nom"].upper()}</div>'
             f'<div id="pb{p}c" style="position:absolute;left:290px;top:1290px;width:500px;height:16px;border-radius:8px;background:linear-gradient(90deg,{VERT} 33%,{JAUNE} 33% 66%,{ROUGE} 66%)"></div></div>')
    F.A(f'tl.set("#pb{p}",{{opacity:1}},{tb-0.1:.3f});')
    slam(f"#pb{p}a", tb, 1.6, None)
    F.A(f'tl.fromTo("#pb{p}b",{{opacity:0,y:-400,scaleY:1.5,filter:"blur(14px)"}},{{opacity:1,y:0,scaleY:1,filter:"blur(0px)",duration:0.36,ease:"back.out(1.6)",immediateRender:false}},{tb+0.06:.3f});')
    F.A(f'tl.set("#pb{p}b",{{filter:"none"}},{tb+0.45:.3f});')
    F.A(f'tl.fromTo("#pb{p}c",{{scaleX:0}},{{scaleX:1,duration:0.4,ease:"power3.out",immediateRender:false}},{tb+0.2:.3f});')
    F.S("niveau", tb + 0.05, 0.32); F.S("impact-bass-1", tb + 0.1, 0.25)
    F.A(f'tl.to("#pb{p}b",{{scale:1.05,duration:0.4,ease:"sine.inOut",yoyo:true,repeat:1}},{tb+0.5:.3f});')
    # éclairage du nouvel étage : les projecteurs s'allument
    F.A(f'tl.fromTo(".spot{p+1}",{{opacity:0}},{{opacity:{.22+.05*p:.2f},duration:0.12,stagger:0.08,immediateRender:false}},{tb-0.25:.3f});')
    # altimètre et HUD
    F.A(f'tl.set("#rail",{{opacity:1}},{tb-0.6:.3f});')
    F.A(f'tl.to("#railF",{{scaleY:{p/4:.3f},duration:{dur:.2f},ease:"power3.inOut"}},{tst:.3f});')
    F.A(f'tl.to("#railM",{{y:{RY[p]-RY[0]},duration:{dur:.2f},ease:"power3.inOut"}},{tst:.3f});')
    F.A(f'tl.to("#rg{p}",{{backgroundColor:"{CP[p]}",borderColor:"#fff",color:"{NUIT}",scale:1.25,duration:0.25,ease:"back.out(3)"}},{tb:.3f});')
    F.A(f'tl.to("#rl{p}",{{opacity:1,color:"{CP[p]}",scale:1.12,duration:0.25}},{tb:.3f});')
    if p > 0:
        F.A(f'tl.to("#rg{p-1}",{{scale:1,duration:0.25}},{tb:.3f});tl.to("#rl{p-1}",{{opacity:.75,color:"#fff",scale:1,duration:0.25}},{tb:.3f});')
        F.A(f'tl.to("#hudP{p-1}",{{opacity:0,y:-40,duration:0.2}},{tb:.3f});')
    F.A(f'tl.fromTo("#hudP{p}",{{opacity:0,y:40}},{{opacity:1,y:0,duration:0.3,ease:"back.out(2)",immediateRender:false}},{tb+0.15:.3f});')
    # commentaire (« dis-le en commentaire »)
    tco = trouve(sg["id"], "commentaire")
    if tco:
        H.append(f'<div id="pc{p}" class="pill" style="left:{L+40}px;top:640px;font-size:60px;background:#fff;color:{NUIT};opacity:0;z-index:27"><span style="{EMO}">💬</span> 2 cœurs · Brazza</div>')
        popin(f"#pc{p}", tco, "click", 0.35); F.A(f'tl.to("#pc{p}",{{scale:1.06,duration:0.25,yoyo:true,repeat:1}},{tco+0.4:.3f});')
        F.A(f'tl.to("#hc0,#hc1,#hc2",{{y:-16,duration:0.18,yoyo:true,repeat:3,stagger:0.08}},{t(tk[0]):.3f});')
        fade_out(f"#pc{p}", tb - 0.3)
    fin = tfin(sg["id"]) - 0.3
    sortie(f"#pa{p}", fin)
    F.A(f'tl.to("#pb{p}",{{opacity:0,y:-200,filter:"blur(12px)",duration:0.3,ease:"power2.in"}},{fin:.3f});')
    return tb

# ================================================================== 8. LES QUESTIONS
CHIP = {"vf": "VRAI OU FAUX", "qcm": "QUESTION", "lieu": "DEVINE LE LIEU", "mot": "LE MOT"}
VY, VHt = 790, 500
CY = 1330                        # zone des choix
CX = 540
def carte_congo(sid, w=520):
    C = SK + "/assets/cartes/"
    g = [f for f in json.load(open(C + "geo/ne_10m_admin_0_countries.geojson"))["features"] if f["properties"]["ADM0_A3"] == "COG"][0]["geometry"]
    rs = g["coordinates"] if g["type"] == "Polygon" else [r for pp in g["coordinates"] for r in pp]
    rs = [r for r in rs if all(10 <= x <= 20 and -6 <= y <= 4 for x, y in r)]
    xs = [x for r in rs for x, _ in r]; ys = [y for r in rs for _, y in r]
    k = 46.0; cx, cy = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2
    f = lambda x, y: (590 + (x-cx)*k, 1030 - (y-cy)*k)
    d = "".join("M" + "L".join("%.1f,%.1f" % f(x, y) for x, y in r) + "Z" for r in rs)
    return d, f
QEL = {}
qi = 0
for sg in SEGS:
    if sg["kind"] == "palier": palier(sg["p"])
    if sg["kind"] != "question": continue
    n = sg["n"]; q = sg["Q"]; p = f"q{n}"
    tk = sg["toks"]; tq = t(tk[0])
    cd = S[f"c{n}"]["toks"]; rp = S[f"r{n}"]["toks"]
    ta = t(rp[0]); fin = tfin(f"r{n}") - 0.32
    if n == NQ: fin = t0("bilan") - 0.32
    # marche intermédiaire (petite montée) entre deux questions d'un même palier
    prev = [s for s in SEGS[:SEGS.index(sg)] if s["kind"] in ("question", "palier")]
    if prev and prev[-1]["kind"] == "question":
        monter(tq - 0.55, VUE["y"] + 140, 0.7, grande=False)
    # compteur Q n/10
    F.A(f'tl.to("#hudN",{{opacity:1,duration:0.3}},{tq-0.3:.3f});')
    if n > 1:
        F.A(f'tl.to("#hudCol",{{y:{-(n-1)*64},filter:"blur(5px)",duration:0.4,ease:"back.out(1.6)"}},{tq-0.25:.3f});tl.to("#hudCol",{{filter:"blur(0px)",duration:0.12}},{tq+0.15:.3f});')
        F.S("click", tq - 0.1, 0.22)
    else:
        F.A('tl.set("#hudCol",{y:0},0);')
    # étiquette du format
    H.append(f'<div id="{p}h" class="pill" style="left:{L}px;top:332px;font-size:46px;background:rgba(0,0,0,.45);color:{OR};border:3px solid {OR};opacity:0;z-index:21;letter-spacing:.06em">{CHIP[q["type"]]}</div>')
    F.A(f'tl.fromTo("#{p}h",{{opacity:0,x:-120,filter:"blur(8px)"}},{{opacity:1,x:0,filter:"blur(0px)",duration:0.3,ease:"power3.out",immediateRender:false}},{tq-0.08:.3f});tl.set("#{p}h",{{filter:"none"}},{tq+0.3:.3f});')
    nl = bloc(f"{p}q", tk, 88 if len(tk) < 12 else 80, top=420)
    # ---------------- visuel de la question
    v = q["vq"]; vh = []
    if v[0] in ("photo", "flou"):
        vh.append(photo(f"{p}v", v[1], 175, VY, 880, VHt, flou=26 if v[0] == "flou" else 0))
        if v[0] == "flou":
            vh.append(f'<div id="{p}vq" style="position:absolute;left:520px;top:{VY+130}px;width:200px;height:240px;font-size:220px;font-weight:800;color:#fff;text-align:center;line-height:240px;text-shadow:0 10px 40px rgba(0,0,0,.8);opacity:0">?</div>')
        vh.append(f'<div class="pill hid" id="{p}vl" style="left:{L+20}px;top:{VY+VHt-50}px;font-size:46px;background:{VERT};color:#fff">{v[2]}</div>')
    elif v[0] == "cut":
        vh.append(f'<img class="cut" id="{p}v" src="{IMG}{v[1]}" style="left:{300}px;top:{VY-20}px;height:{VHt+40}px;opacity:0">')
    elif v[0] == "drapeau":
        vh.append(f'<div id="{p}v" style="position:absolute;left:240px;top:{VY+40}px;width:600px;height:400px;opacity:0;filter:drop-shadow(0 20px 30px rgba(0,0,0,.5))"><img src="{IMG}congo-brazzaville.svg" style="width:600px;height:400px;border-radius:16px"></div>'
                  + "".join(f'<div class="emo" id="{p}n{k}" style="left:{260+k*200}px;top:{VY+60}px;width:120px;font-size:100px;opacity:0">🎵</div>' for k in range(3)))
    elif v[0] == "carte":
        d, fp = carte_congo(p)
        bx, by = fp(15.28, -4.27)
        vh.append(f'<svg width="1080" height="1920" style="position:absolute;left:0;top:0"><path id="{p}v" d="{d}" fill="{VERT}" stroke="#fff" stroke-width="5" stroke-linejoin="round" style="opacity:0"/></svg>')
        if v[1]:
            vh.append(f'<div id="{p}vp" style="position:absolute;left:{bx-34:.0f}px;top:{by-92:.0f}px;width:68px;height:68px;border-radius:50% 50% 50% 0;transform:rotate(-45deg);background:{ROUGE};box-shadow:0 10px 24px rgba(0,0,0,.5);opacity:0"></div>'
                      f'<div class="pill hid" id="{p}vl" style="left:{bx+40:.0f}px;top:{by-110:.0f}px;font-size:56px;background:{JAUNE};color:{NUIT}">{v[1]}</div>')
    elif v[0] == "calendrier":
        vh.append(f'<div id="{p}v" style="position:absolute;left:375px;top:{VY+20}px;width:330px;height:420px;border-radius:30px;background:#fff;overflow:hidden;box-shadow:0 30px 60px rgba(0,0,0,.5);opacity:0;transform-origin:50% 0">'
                  f'<div id="{p}vm" style="height:100px;background:#8a8fa8;color:#fff;font-size:62px;font-weight:800;text-align:center;line-height:100px">{v[2]}</div>'
                  f'<div id="{p}vj" style="font-size:230px;font-weight:800;color:{NUIT};text-align:center;line-height:310px">{v[1]}</div></div>')
    H.append(f'<div class="grp" id="{p}g" style="z-index:18">{"".join(vh)}</div>')
    tv = tq + 0.3
    if v[0] in ("photo", "flou"):
        photo_in(f"{p}v", tv, duree_kb=max(1.0, ta - tv))
        if v[0] == "flou":
            popin(f"#{p}vq", tv + 0.45, None); F.A(f'tl.to("#{p}vq",{{rotation:12,duration:0.3,yoyo:true,repeat:{max(1,int((ta-tv)/0.3)-2)}}},{tv+0.8:.3f});')
        else:
            popin(f"#{p}vl", tv + 0.5, None)
    elif v[0] == "cut":
        F.A(f'tl.fromTo("#{p}v",{{opacity:0,y:400,scaleY:1.2,filter:"blur(12px)"}},{{opacity:1,y:0,scaleY:1,filter:"blur(0px)",duration:0.45,ease:"back.out(1.4)",immediateRender:false}},{tv:.3f});tl.set("#{p}v",{{filter:"none"}},{tv+0.45:.3f});')
        F.S("whoosh-short", tv, 0.25)
        F.A(f'tl.to("#{p}v",{{y:-14,duration:0.6,ease:"sine.inOut",yoyo:true,repeat:{max(1,int((ta-tv)/0.6))}}},{tv+0.45:.3f});')
    elif v[0] == "drapeau":
        F.A(f'tl.fromTo("#{p}v",{{opacity:0,scaleX:0}},{{opacity:1,scaleX:1,duration:0.5,ease:"power3.out",immediateRender:false}},{tv:.3f});'); F.S("drapeau-papiers-vent", tv, 0.3)
        F.A(f'tl.to("#{p}v",{{skewY:3,rotation:-2,duration:0.5,ease:"sine.inOut",yoyo:true,repeat:{max(1,int((ta-tv)/0.5))}}},{tv+0.5:.3f});')
        for k in range(3):
            F.A(f'tl.fromTo("#{p}n{k}",{{opacity:0,y:120}},{{opacity:1,y:-60,duration:1.2,ease:"sine.out",immediateRender:false}},{tv+0.3+k*0.35:.3f});')
    elif v[0] == "carte":
        F.A(f'tl.fromTo("#{p}v",{{opacity:0,scale:0.4,transformOrigin:"590px 1030px"}},{{opacity:1,scale:1,duration:0.55,ease:"power3.out",immediateRender:false}},{tv:.3f});'); F.S("whoosh-short", tv, 0.25)
        if v[1]:
            F.A(f'tl.fromTo("#{p}vp",{{opacity:0,y:-200}},{{opacity:1,y:0,duration:0.45,ease:"bounce.out",immediateRender:false}},{tv+0.35:.3f});'); F.S("pop", tv + 0.5, 0.22)
            popin(f"#{p}vl", tv + 0.6, None)
    elif v[0] == "calendrier":
        F.A(f'tl.fromTo("#{p}v",{{opacity:0,rotationX:-90}},{{opacity:1,rotationX:0,duration:0.5,ease:"back.out(1.5)",immediateRender:false}},{tv:.3f});'); F.S("page-tourne", tv, 0.3)
    # ---------------- les choix
    ch = []
    if q["type"] == "vf":
        for k, (lab, g1, g2, sh) in enumerate((("VRAI", "#2ee07f", "#00863c", "#00552a"), ("FAUX", "#ff5a50", "#b3150f", "#760c08"))):
            ch.append(f'<div id="{p}c{k}" style="position:absolute;left:{L+k*380}px;top:{CY}px;width:350px;height:140px;border-radius:30px;background:linear-gradient(180deg,{g1},{g2});'
                      f'box-shadow:0 12px 0 {sh},0 20px 40px rgba(0,0,0,.5);color:#fff;font-size:92px;font-weight:800;text-align:center;line-height:140px;opacity:0">{lab}</div>')
        bon = 0 if q["bon"] == "V" else 1; nch = 2
    elif q["type"] == "qcm":
        nch = len(q["choix"]); w = (CW + 30) // nch - 30
        for k, c in enumerate(q["choix"]):
            fs = min(64, int(w / (len(c) * 0.5 + 1.6)))
            ch.append(f'<div id="{p}c{k}" style="position:absolute;left:{L+k*(w+30)}px;top:{CY}px;width:{w}px;height:140px;border-radius:30px;background:rgba(3,23,12,.8);border:5px solid {CP[q["p"]]};'
                      f'color:#fff;font-size:{fs}px;font-weight:800;text-align:center;line-height:130px;opacity:0;white-space:nowrap">'
                      f'<span style="color:{OR};font-size:{int(fs*0.8)}px">{"ABC"[k]}&nbsp;</span>{c}</div>')
        bon = q["bon"]
    elif q["type"] == "mot":
        pre, mot = q["mot"]
        tw = min(64, int((CW - (len(pre) * 50 + 30 if pre else 0)) / len(mot)) - 8); st = tw + 6
        x0 = L + (CW - (len(pre) * 50 + (30 if pre else 0) + len(mot) * st)) // 2
        if pre: ch.append(f'<div id="{p}mp" style="position:absolute;left:{x0}px;top:{CY+20}px;font-size:90px;font-weight:800;color:{OR};opacity:0">{pre}</div>'); x0 += len(pre) * 50 + 30
        for k, c in enumerate(mot):
            ch.append(f'<div class="tuile" id="{p}t{k}" style="left:{x0+k*st}px;top:{CY+20}px;width:{tw}px;font-size:{int(tw*1.0)}px;opacity:0"><span id="{p}tl{k}" style="opacity:0">{c}</span></div>')
        nch = 0; bon = None
    else:
        nch = 0; bon = None
    # mèche du compte à rebours (le long du plancher)
    ch.append(f'<div id="{p}f" style="position:absolute;left:{L}px;top:{CY+175}px;width:{CW}px;height:14px;border-radius:7px;transform-origin:0 50%;opacity:0;'
              f'background:linear-gradient(90deg,{VERT},{JAUNE},{ROUGE});box-shadow:0 0 20px {JAUNE}"></div>')
    H.append(f'<div class="grp" id="{p}k" style="z-index:21">{"".join(ch)}</div>')
    if q["type"] == "vf":
        for k in range(2): popin(f"#{p}c{k}", tq + 0.3 + k * 0.12, "pop" if k == 0 else None, 0.22, 120)
    elif q["type"] == "qcm":
        dits = q.get("dits") or q["choix"]
        for k in range(nch):
            tc = trouve(sg["id"], dits[k]) or trouve(sg["id"], dits[k] + ",") or (tq + 0.5 + k * 0.3)
            for i in tk:
                if norm(TOK[i]["v"]) == norm(dits[k]): tc = t(i); break
            popin(f"#{p}c{k}", tc - 0.05, "pop", 0.22, 120)
    elif q["type"] == "mot":
        tl0 = t(tk[-1])
        if q["mot"][0]: popin(f"#{p}mp", tl0 - 0.1, None)
        for k in range(len(q["mot"][1])):
            F.A(f'tl.fromTo("#{p}t{k}",{{opacity:0,y:-160,rotation:{(-1)**k*15}}},{{opacity:1,y:0,rotation:0,duration:0.32,ease:"back.out(2)",immediateRender:false}},{tl0+k*0.05:.3f});')
        F.sons_en_rafale("click-soft", tl0, min(6, len(q["mot"][1])), 0.06, 0.25, 0.12)
    # ---------------- compte à rebours : chiffres géants + mèche + battement de cœur
    t_cd = [t(i) for i in cd]
    nums = {"cinq": 5, "quatre": 4, "trois": 3, "deux": 2, "un": 1}
    F.A(f'tl.to("#{p}g",{{opacity:0.3,duration:0.25}},{t_cd[0]-0.25:.3f});')
    F.A(f'tl.fromTo("#{p}f",{{opacity:1,scaleX:1}},{{opacity:1,scaleX:0,duration:{ta-t_cd[0]+0.1:.2f},ease:"none",immediateRender:false}},{t_cd[0]-0.1:.3f});')
    H.append(f'<div class="grp" id="{p}d" style="z-index:24">' + "".join(
        f'<div id="{p}d{k}" style="position:absolute;left:0;width:1080px;top:{VY+20}px;text-align:center;font-size:400px;font-weight:800;line-height:1;opacity:0;'
        f'color:{(ROUGE if nums.get(norm(TOK[i]["v"]),0)==1 else "#fff")};text-shadow:0 0 60px rgba(0,0,0,.7)">{nums.get(norm(TOK[i]["v"]), "")}</div>'
        for k, i in enumerate(cd)) + '</div>')
    for k, tc in enumerate(t_cd):
        F.A(f'tl.fromTo("#{p}d{k}",{{opacity:0,scale:2.4,filter:"blur(14px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.22,ease:"power4.out",immediateRender:false}},{tc-0.05:.3f});')
        tn = t_cd[k + 1] if k + 1 < len(t_cd) else ta
        F.A(f'tl.to("#{p}d{k}",{{opacity:0,scale:0.5,filter:"blur(8px)",duration:0.16}},{tn-0.14:.3f});')
        F.S("battement", tc, 0.42 + 0.03 * q["p"]); F.S("tic-chrono", tc, 0.3)
        pousse(tc, 0.015 + 0.004 * q["p"])
    # ---------------- la réponse
    F.A(f'tl.to("#{p}g",{{opacity:1,duration:0.2}},{ta-0.05:.3f});')
    if nch:
        good = f"#{p}c{bon}"
        bads = [f"#{p}c{k}" for k in range(nch) if k != bon]
        F.A(f'tl.to("{good}",{{scale:1.12,backgroundColor:"#1fc463",borderColor:"#fff",boxShadow:"0 0 60px #1fc463",duration:0.18,ease:"back.out(3)"}},{ta-0.04:.3f});')
        F.A(f'tl.to("{good}",{{scale:1.04,duration:0.3}},{ta+0.2:.3f});')
        for k, b in enumerate(bads):   # les mauvaises réponses tombent dans le vide
            F.A(f'tl.to("{b}",{{y:900,rotation:{(-1)**k*35},opacity:0.2,scaleY:1.3,filter:"blur(8px)",duration:0.7,ease:"power3.in"}},{ta+0.05+k*0.08:.3f});')
        F.S("whoosh-short", ta + 0.25, 0.22)
    if q["type"] == "vf":
        mot_, colr = ("VRAI&nbsp;!", "#1fc463") if q["bon"] == "V" else ("FAUX&nbsp;!", "#ff3b30")
        H.append(f'<div id="{p}s" style="position:absolute;left:{L-60}px;width:{CW+120}px;top:{VY+80}px;text-align:center;font-size:250px;font-weight:800;color:{colr};line-height:1;'
                 f'transform:rotate(-5deg);text-shadow:0 0 40px {colr}88, 0 10px 0 rgba(0,0,0,.35);opacity:0;z-index:25">{mot_}</div>')
        slam(f"#{p}s", ta, 2.3, None)
        te = t(rp[1]) if len(rp) > 1 else ta + 0.8
        F.A(f'tl.to("#{p}s",{{y:420,scale:0.45,rotation:0,opacity:0,filter:"blur(10px)",duration:0.4,ease:"power3.in"}},{te-0.25:.3f});')
    if q["type"] == "lieu":
        F.A(f'tl.to("#{p}vi",{{filter:"blur(0px)",duration:0.35,ease:"power2.out"}},{ta-0.08:.3f});tl.set("#{p}vi",{{filter:"none"}},{ta+0.3:.3f});')
        F.A(f'tl.to("#{p}vq",{{opacity:0,scale:2.5,duration:0.2}},{ta-0.08:.3f});')
        slam(f"#{p}vl", ta + 0.05, 1.8, None)
        F.A(f'tl.to("#{p}v",{{scale:1.04,duration:0.15,yoyo:true,repeat:1}},{ta:.3f});')
        F.eclair_blanc(ta) if n == 3 else None
    if q["type"] == "mot":
        for k in range(len(q["mot"][1])):
            F.A(f'tl.to("#{p}t{k}",{{rotationY:360,backgroundColor:"{JAUNE}",duration:0.4,ease:"power2.out"}},{ta-0.05+k*0.06:.3f});')
            F.A(f'tl.to("#{p}tl{k}",{{opacity:1,duration:0.05}},{ta+0.12+k*0.06:.3f});')
        F.sons_en_rafale("click", ta, min(6, len(q["mot"][1])), 0.06, 0.32, 0.16)
        F.A(f'tl.to("#{p}k",{{y:-14,duration:0.25,yoyo:true,repeat:3}},{ta+0.6:.3f});')
    F.S("ding-vrai" if (q["type"] != "vf" or q["bon"] == "V") else "buzzer-faux", ta, 0.45)
    for k in range(9):        # éclats tricolores
        a = k / 9 * 2 * math.pi; c = (VERTV, JAUNE, ROUGE)[k % 3]
        H.append(f'<div id="{p}z{k}" style="position:absolute;left:{CX-14}px;top:{VY+230}px;width:28px;height:28px;border-radius:{"50%" if k%2 else "4px"};background:{c};opacity:0;z-index:25"></div>')
        F.A(f'tl.fromTo("#{p}z{k}",{{opacity:1,x:0,y:0,scale:1}},{{opacity:0,x:{math.cos(a)*420:.0f},y:{math.sin(a)*320:.0f},scale:0.4,rotation:200,duration:0.8,ease:"power3.out",immediateRender:false}},{ta:.3f});')
    pousse(ta + 0.04, 0.03)
    # rappel des cœurs : « Raté ? −1 ❤ »
    F.A(f'tl.to("#hc0,#hc1,#hc2",{{rotation:(i)=>[-10,10,-10][i],duration:0.08,yoyo:true,repeat:3,stagger:0.03}},{ta+0.35:.3f});')
    F.A(f'tl.fromTo("#hudR",{{opacity:0,scale:0.5,y:-20}},{{opacity:1,scale:1,y:0,duration:0.25,ease:"back.out(2.5)",immediateRender:false}},{ta+0.35:.3f});tl.to("#hudR",{{opacity:0,y:-20,duration:0.2}},{ta+1.5:.3f});')
    F.A(f'tl.to("#hudN",{{opacity:0,duration:0.15}},{ta+0.3:.3f});tl.to("#hudN",{{opacity:1,duration:0.15}},{ta+1.75:.3f});')
    F.S("thump", ta + 0.4, 0.18)
    # explication
    sortie(f"#{p}q", ta - 0.3)
    bloc(f"{p}x", rp, 92, top=420)
    # ---------------- visuel de la réponse
    r = q.get("vr")
    tr = t(rp[1]) if len(rp) > 1 else ta + 0.3
    if r and r[0] == "photo":
        H.append(f'<div class="grp" id="{p}R" style="z-index:19">{photo(f"{p}rp", r[1], 175, VY, 880, VHt)}'
                 f'<div class="pill hid" id="{p}rl" style="left:{L+20}px;top:{VY+VHt-50}px;font-size:46px;background:{JAUNE};color:{NUIT}">{r[2]}</div></div>')
        F.A(f'tl.to("#{p}g",{{opacity:0,duration:0.2}},{tr-0.2:.3f});')
        photo_in(f"{p}rp", tr, 3.0); popin(f"#{p}rl", tr + 0.4, None)
        fade_out(f"#{p}R", fin)
    elif r and r[0] == "calendrier":
        F.A(f'tl.to("#{p}v",{{rotationX:90,duration:0.2,ease:"power2.in"}},{tr-0.1:.3f});')
        H.append(f'<div class="grp" id="{p}R" style="z-index:19"><div id="{p}rc" style="position:absolute;left:375px;top:{VY+20}px;width:330px;height:420px;border-radius:30px;background:#fff;overflow:hidden;box-shadow:0 30px 60px rgba(0,0,0,.5);opacity:0;transform-origin:50% 0">'
                 f'<div style="height:100px;background:{VERT};color:#fff;font-size:62px;font-weight:800;text-align:center;line-height:100px">{r[2]}</div>'
                 f'<div style="font-size:230px;font-weight:800;color:{NUIT};text-align:center;line-height:310px">{r[1]}</div></div>'
                 f'<div style="position:absolute;left:300px;top:{VY+150}px;width:480px;height:480px;opacity:0" id="{p}rf"><img src="{IMG}congo-brazzaville.svg" style="position:absolute;left:30px;top:350px;width:120px;border-radius:8px"></div></div>')
        F.A(f'tl.fromTo("#{p}rc",{{opacity:1,rotationX:-90}},{{opacity:1,rotationX:0,duration:0.4,ease:"back.out(1.6)",immediateRender:false}},{tr+0.08:.3f});'); F.S("page-tourne", tr, 0.3)
        popin(f"#{p}rf", tr + 0.3, None)
        F.A(f'tl.to("#{p}rc",{{y:-12,duration:0.5,yoyo:true,repeat:2,ease:"sine.inOut"}},{tr+0.5:.3f});')
        fade_out(f"#{p}R", fin)
    elif r and r[0] == "armoiries":
        H.append(f'<div class="grp" id="{p}R" style="z-index:19">'
                 f'<div id="{p}rx" style="position:absolute;left:420px;top:{VY+60}px;width:320px;height:320px;opacity:0">'
                 f'<div style="position:absolute;left:-10px;top:145px;width:340px;height:30px;border-radius:15px;background:{ROUGE};transform:rotate(45deg)"></div>'
                 f'<div style="position:absolute;left:-10px;top:145px;width:340px;height:30px;border-radius:15px;background:{ROUGE};transform:rotate(-45deg)"></div></div>'
                 f'<div id="{p}rh" style="position:absolute;left:240px;top:{VY-60}px;width:640px;height:640px;border-radius:50%;background:radial-gradient(circle, rgba(252,209,22,.5), transparent 65%);opacity:0"></div>'
                 f'<img id="{p}ra" src="{IMG}{r[1]}" style="position:absolute;left:330px;top:{VY-10}px;width:460px;opacity:0;filter:drop-shadow(0 20px 30px rgba(0,0,0,.6))"></div>')
        F.A(f'tl.fromTo("#{p}rx",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:0.22,ease:"back.out(2)",immediateRender:false}},{ta+0.05:.3f});')
        F.A(f'tl.to("#{p}v,#{p}rx",{{opacity:0,y:700,rotation:25,filter:"blur(10px)",duration:0.5,ease:"power3.in"}},{tr-0.35:.3f});')
        popin(f"#{p}rh", tr - 0.1, None)
        F.A(f'tl.fromTo("#{p}ra",{{opacity:0,scale:0.3,rotation:-12}},{{opacity:1,scale:1,rotation:0,duration:0.5,ease:"back.out(1.8)",immediateRender:false}},{tr-0.05:.3f});'); F.S("impact-bass-1", tr, 0.28); F.S("sparkle", tr + 0.2, 0.22)
        F.A(f'tl.to("#{p}rh",{{rotation:180,duration:3,ease:"none"}},{tr:.3f});')
        fade_out(f"#{p}R", fin)
    elif r and r[0] == "compteur":
        H.append(f'<div class="grp" id="{p}R" style="z-index:22"><div id="{p}rn" style="position:absolute;left:0;width:1080px;top:{VY+80}px;text-align:center;font-size:300px;font-weight:800;color:{OR};line-height:1;opacity:0;text-shadow:0 10px 40px rgba(0,0,0,.8)"><span id="{p}rc">0</span></div>'
                 f'<div class="pill hid" id="{p}rl" style="left:360px;top:{VY+400}px;font-size:56px;background:#fff;color:{NUIT}">{r[2]}</div></div>')
        popin(f"#{p}rn", ta - 0.1, None); F.compteur(f"{p}rc", ta - 0.1, 0, r[1], 0.8); popin(f"#{p}rl", ta + 0.6, None)
        F.A(f'tl.to("#{p}v",{{fill:"{VERT}",opacity:0.5,duration:0.3}},{ta:.3f});')
        fade_out(f"#{p}R", fin)
    elif r and r[0] == "palettes":
        H.append(f'<div class="grp" id="{p}R" style="z-index:22">' + Film.palettes_html(f"{p}pb", len(r[1]), 540 - len(r[1]) * 72, VY + 140, w=130, h=200, fond_case="#021208", face="#0b4a26", texte=JAUNE) + '</div>')
        F.A(f'tl.set("#{p}R",{{opacity:0}},0);tl.set("#{p}R",{{opacity:1}},{ta-0.3:.3f});')
        F.A(f'tl.to("#{p}v",{{x:260,opacity:0.6,duration:0.4}},{ta-0.3:.3f});')
        F.palettes(f"{p}pb", r[1], ta - 0.25, alphabet=("0123456789" if r[1].isdigit() else "OXAF"))
        fade_out(f"#{p}R", fin)
    elif r and r[0] == "profondeur":
        H.append(f'<div class="grp" id="{p}R" style="z-index:22">'
                 f'<div id="{p}rw" style="position:absolute;left:220px;top:{VY}px;width:200px;height:500px;border-radius:24px;overflow:hidden;background:rgba(0,0,0,.4);border:4px solid rgba(255,255,255,.6);opacity:0">'
                 f'<div id="{p}rl2" style="position:absolute;left:0;top:0;width:100%;height:100%;background:linear-gradient(180deg,#3aa0ff,#0a2a8a 70%,#040c33);transform-origin:50% 0"></div></div>'
                 f'<div id="{p}rn" style="position:absolute;left:460px;top:{VY+120}px;font-size:200px;font-weight:800;color:#fff;line-height:1;opacity:0;white-space:nowrap;text-shadow:0 8px 30px rgba(0,0,0,.8)"><span id="{p}rc">0</span><span style="font-size:110px;color:{OR}"> m</span></div>'
                 f'<div class="pill hid" id="{p}rb" style="left:470px;top:{VY+360}px;font-size:56px;background:{JAUNE};color:{NUIT}">N°1 mondial</div></div>')
        F.A(f'tl.to("#{p}v",{{opacity:0.4,duration:0.3}},{tr-0.3:.3f});tl.to("#{p}vl",{{opacity:0,duration:0.2}},{tr-0.3:.3f});')
        popin(f"#{p}rw", tr - 0.1, None); F.A(f'tl.fromTo("#{p}rl2",{{scaleY:0.05}},{{scaleY:1,duration:1.2,ease:"power3.out",immediateRender:false}},{tr:.3f});')
        popin(f"#{p}rn", tr, None); F.compteur(f"{p}rc", tr, 0, r[1], 1.2); popin(f"#{p}rb", tr + 1.2)
        fade_out(f"#{p}R", fin)
    F.A(f'tl.to("#{p}h",{{opacity:0,y:-30,duration:0.2}},{fin:.3f});')
    fade_out(f"#{p}g", fin); fade_out(f"#{p}k", fin)
    sortie(f"#{p}x", fin)
    QEL[n] = dict(tq=tq, ta=ta, fin=fin, cd=t_cd)

# ================================================================== 9. QUITTE OU DOUBLE
sq = S["qd"]; qt = sq["toks"]; tqd = t(qt[0])
bloc("qdT", qt, 96, top=420)
H.append(f'<div id="qdV" style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 55%, rgba(120,0,0,.25) 20%, rgba(60,0,0,.85) 100%);opacity:0;z-index:17"></div>')
H.append(f'<div class="grp" id="qdS" style="z-index:26;opacity:0">'
         f'<div id="qdA" style="position:absolute;left:0;width:1080px;top:820px;text-align:center;font-size:150px;font-weight:800;color:#fff;line-height:1;text-shadow:0 0 50px {ROUGE}">QUITTE</div>'
         f'<div id="qdB" style="position:absolute;left:0;width:1080px;top:960px;text-align:center;font-size:90px;font-weight:800;color:{OR};line-height:1">OU</div>'
         f'<div id="qdC" style="position:absolute;left:0;width:1080px;top:1060px;text-align:center;font-size:190px;font-weight:800;color:#ff3b30;line-height:1;text-shadow:0 0 60px #ff3b30">DOUBLE</div>'
         f'<div id="qdX" class="pill" style="left:400px;top:1290px;font-size:70px;background:#fff;color:{ROUGE};opacity:0">−2 <span style="{EMO}">💔</span></div></div>')
F.iris(tqd - 0.9, "#ff3b30", "#2a0906", cx=540, cy=1000)
F.A(f'tl.to("#qdV",{{opacity:1,duration:0.4}},{tqd-0.1:.3f});')
tqa = trouve("qd", "quitte") or t(qt[2])
F.A(f'tl.set("#qdS",{{opacity:1}},{tqa-0.1:.3f});')
slam("#qdA", tqa, 2.4, "impact-bass-2", 0.35); slam("#qdB", tqa + 0.2, 1.6, None); slam("#qdC", trouve("qd", "double") or tqa + 0.4, 2.6, "impact-bass-1", 0.3)
F.impact_secousse("#cam", (trouve("qd", "double") or tqa + 0.4) + 0.05, 16)
tdc = trouve("qd", "deux") or t(qt[-2])
popin("#qdX", tdc, "craquement", 0.4)
F.A(f'tl.to("#hc1,#hc2",{{scale:1.35,filter:"drop-shadow(0 0 30px #ff0000)",duration:0.2,yoyo:true,repeat:5}},{tdc:.3f});')
F.S("roulement-tambour", tqd + 0.2, 0.3)
F.A(f'tl.to("#qdS",{{opacity:0,y:-250,scale:0.6,filter:"blur(12px)",duration:0.3,ease:"power2.in"}},{tfin("qd")-0.3:.3f});')
sortie("#qdT", tfin("qd") - 0.3)
# pendant la dernière question : le rouge reste, les projecteurs convergent
QL = QEL[NQ]
F.A(f'tl.to("#qdV",{{opacity:0.55,duration:0.3}},{QL["tq"]:.3f});tl.to("#qdV",{{opacity:1,duration:0.3}},{QL["cd"][0]-0.2:.3f});tl.to("#qdV",{{opacity:0,duration:0.4}},{QL["ta"]:.3f});')
F.A(f'tl.to(".spot5",{{rotation:0,duration:0.5,ease:"power2.inOut",overwrite:"auto"}},{QL["cd"][0]-0.3:.3f});')

# ================================================================== 10. SOMMET + BILAN
tb0 = t0("bilan")
F.S("riser", tb0 - 1.4, 0.25)
monter(tb0 - 0.9, 6 * SH, 1.5)
F.eclair_blanc(tb0 + 0.55)
F.A(f'tl.to("#railF",{{scaleY:1,duration:0.8,ease:"power3.out"}},{tb0-0.6:.3f});tl.to("#railM",{{y:{RY[4]-RY[0]-110},duration:0.8,ease:"power3.out"}},{tb0-0.6:.3f});')
F.A(f'tl.to("#rg4",{{scale:1,duration:0.2}},{tb0:.3f});')
F.A(f'tl.fromTo("#somI",{{scale:1.25}},{{scale:1.05,duration:{TOTAL-tb0:.2f},ease:"power1.out",immediateRender:false}},{tb0-0.9:.3f});')
F.A(f'tl.fromTo(".rai",{{rotation:(i)=>i*30}},{{rotation:(i)=>i*30+60,duration:{TOTAL-tb0+1:.2f},ease:"none",immediateRender:false}},{tb0-1:.3f});')
bt = S["bilan"]["toks"]
bloc("blT", bt, 88, top=380)
H.append(f'<div class="pill hid" id="blS" style="left:{L+20}px;top:760px;font-size:46px;background:{NUIT};color:#fff;border:3px solid {OR}">{SOMMET[1]}</div>')
popin("#blS", tb0 + 0.7, None); fade_out("#blS", tb0 + 2.4)
# l'escalier des 5 paliers (du plus petit au plus grand)
esc = []
for i in range(5):
    w = 150 + 0; x = 175 + i * 160; hgt = 120 + i * 95; y = 1560 - hgt
    esc.append(f'<div id="es{i}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hgt}px;border-radius:18px 18px 0 0;background:linear-gradient(180deg,{CP[i]},{CP[i]}55);opacity:0;'
               f'box-shadow:0 0 30px {CP[i]}66;transform-origin:50% 100%"><div style="position:absolute;left:0;width:{w}px;top:-62px;text-align:center;font-size:{30 if i<4 else 28}px;font-weight:800;color:#fff;line-height:1.05;white-space:normal">{PALIERS[i]["nom"].replace(" du 242","<br>du 242")}</div>'
               f'<div style="position:absolute;left:0;width:{w}px;top:16px;text-align:center;font-size:64px;font-weight:800;color:{NUIT}">{i+1}</div></div>')
H.append(f'<div class="grp" id="esc" style="z-index:21">{"".join(esc)}'
         f'<div class="emo hid" id="esK" style="left:{175+4*160+15}px;top:{1560-500-190}px;width:120px;font-size:110px">👑</div>'
         f'<div id="esR" class="pill" style="left:{L}px;top:1600px;font-size:34px;background:rgba(0,0,0,.6);color:#fff;opacity:0">3<sup>e</sup> cœur perdu = ton palier · encore un cœur = <span style="color:{OR}">LÉGENDE</span></div></div>')
tes = t(bt[2]) if len(bt) > 2 else tb0 + 0.8
for i in range(5):
    F.A(f'tl.fromTo("#es{i}",{{opacity:0,scaleY:0}},{{opacity:1,scaleY:1,duration:0.35,ease:"back.out(1.6)",immediateRender:false}},{tes+i*0.14:.3f});')
F.sons_en_rafale("pop", tes, 5, 0.14, 0.3, 0.18)
popin("#esK", tes + 0.8, "sparkle", 0.25); F.A(f'tl.to("#esK",{{y:-20,duration:0.4,yoyo:true,repeat:5,ease:"sine.inOut"}},{tes+1.2:.3f});')
popin("#esR", tes + 0.9, None)
tcm = trouve("bilan", "commentaire") or t(bt[-1])
H.append(f'<div id="blC" class="pill" style="left:{L+40}px;top:760px;font-size:60px;background:#fff;color:{NUIT};opacity:0;z-index:27"><span style="{EMO}">💬</span> {COMMENTAIRE_EXEMPLE}</div>')
popin("#blC", tcm - 0.1, "click", 0.35); F.A(f'tl.to("#blC",{{scale:1.06,duration:0.25,yoyo:true,repeat:1}},{tcm+0.4:.3f});')
F.A(f'tl.to("#es3",{{scale:1.08,filter:"brightness(1.5)",duration:0.25,yoyo:true,repeat:1}},{tcm+0.2:.3f});')
tc0 = t0("cta")
TAV = min(tc0 - 0.1, tcm + 0.35)          # la photo de profil arrive juste avant « Abonne-toi »
sortie("#blT", TAV - 0.3)
F.A(f'tl.to("#esc,#blC",{{opacity:0,y:-120,filter:"blur(12px)",duration:0.32,ease:"power2.in"}},{TAV-0.3:.3f});')
F.A(f'tl.to("#rail,#hudP4,#hc0,#hc1,#hc2,#hudN",{{opacity:0,duration:0.3}},{tc0-0.32:.3f});')
F.A(f'tl.to("#somP",{{opacity:0.45,duration:0.5}},{tc0-0.3:.3f});')

# ================================================================== 11. FIN APPROUVÉE (photo de profil, boutons, main, signature)
ct = S["cta"]["toks"]
bloc("f2", ct, 84, top=300, left=90, maxw=900)
def tmot(sid, mot): return trouve(sid, mot) or trouve(sid, mot + ",")
AX, AY, AR = 540, 1040, 190
H.append(f'<div class="grp" id="av" style="z-index:30">'
         f'<div id="avR" style="position:absolute;left:{AX-AR-22}px;top:{AY-AR-22}px;width:{2*AR+44}px;height:{2*AR+44}px;border-radius:50%;'
         f'background:conic-gradient({VERT} 0 33%, {JAUNE} 0 66%, {ROUGE} 0 100%);opacity:0"></div>'
         f'<div id="avP" style="position:absolute;left:{AX-AR}px;top:{AY-AR}px;width:{2*AR}px;height:{2*AR}px;border-radius:50%;overflow:hidden;border:8px solid {NUIT};opacity:0">'
         f'<img src="{IMG}profil.jpg" style="width:100%;height:100%;object-fit:cover"></div>'
         f'<div id="avN" style="position:absolute;left:0;width:1080px;top:{AY+AR+40}px;text-align:center;font-size:64px;font-weight:800;color:#fff;opacity:0">@leraconteur242</div>'
         f'<div id="avPlus" style="position:absolute;left:{AX-55}px;top:{AY+AR-60}px;width:110px;height:110px;border-radius:50%;background:{ROUGE};color:#fff;font-size:96px;font-weight:800;text-align:center;line-height:104px;opacity:0;border:6px solid #fff">+</div>'
         f'<div id="avOk" style="position:absolute;left:{AX-55}px;top:{AY+AR-60}px;width:110px;height:110px;border-radius:50%;background:{VERTV};color:#fff;font-size:80px;font-weight:800;text-align:center;line-height:104px;opacity:0;border:6px solid #fff">✓</div>'
         '</div>')
ICON_SHARE = '<svg width="96" height="96" viewBox="0 0 24 24"><path d="M14 4l7 7-7 7v-4c-5 0-8.5 1.6-11 5 1-5 4-10 11-11V4z" fill="#fff"/></svg>'
ICON_SAVE = '<svg width="90" height="90" viewBox="0 0 24 24"><path id="svB" d="M6 3h12v18l-6-4-6 4z" fill="none" stroke="#fff" stroke-width="2.4" stroke-linejoin="round"/></svg>'
ICON_SUB = '<svg width="96" height="96" viewBox="0 0 24 24"><circle cx="10" cy="8" r="4" fill="#fff"/><path d="M2 21c0-4.4 3.6-7 8-7s8 2.6 8 7z" fill="#fff"/><path d="M19 7v6M16 10h6" stroke="#fff" stroke-width="2.4"/></svg>'
T_ABO = max(tmot("cta", "Abonne-toi") or t(ct[0]), TAV + 0.75); T_PAR = max(tmot("cta", "partage") or 0, T_ABO + 0.5); T_ENR = max(tmot("cta", "enregistre") or 0, T_PAR + 0.5)
BTN = [("cS", "S’abonner", ICON_SUB, ROUGE, 110, T_ABO), ("cP", "Partager", ICON_SHARE, "#1d9bf0", 410, T_PAR), ("cE", "Enregistrer", ICON_SAVE, "#d9a400", 710, T_ENR)]
for bid, lab, ico, colr, x, tt in BTN:
    H.append(f'<div id="{bid}" style="position:absolute;left:{x}px;top:1395px;width:260px;height:250px;opacity:0;z-index:30;text-align:center">'
             f'<div id="{bid}c" style="margin:0 auto;width:170px;height:170px;border-radius:50%;background:rgba(255,255,255,.14);border:5px solid rgba(255,255,255,.5);display:flex;align-items:center;justify-content:center">{ico}</div>'
             f'<div style="font-size:50px;font-weight:800;color:#fff;margin-top:10px;white-space:nowrap">{lab}</div></div>')
H.append(f'<div class="emo hid" id="hand" style="left:0;top:0;width:150px;font-size:130px;z-index:35">👆🏾</div>')
tdim = tmot("cta", "Dimanche") or T_ENR + 1.0
H.append(f'<div id="fE" class="pill" style="left:230px;top:690px;font-size:52px;background:{JAUNE};color:{NUIT};opacity:0;z-index:30">Dimanche prochain · nouvelle Survie</div>')
ta0 = TAV
F.A(f'tl.fromTo("#avR",{{opacity:0,scale:0.2,rotation:-180}},{{opacity:1,scale:1,rotation:0,duration:0.6,ease:"back.out(1.6)",immediateRender:false}},{ta0:.3f});')
F.A(f'tl.fromTo("#avP",{{opacity:0,scale:0.2}},{{opacity:1,scale:1,duration:0.55,ease:"back.out(1.8)",immediateRender:false}},{ta0+0.05:.3f});')
F.A(f'tl.to("#avR",{{rotation:360,duration:{TOTAL-ta0:.2f},ease:"none"}},{ta0+0.6:.3f});')
popin("#avN", ta0 + 0.3, None); popin("#avPlus", ta0 + 0.4, "pop", 0.3)
F.S("whoosh", ta0, 0.35)
for k, (bid, lab, ico, colr, x, tt) in enumerate(BTN):
    popin(f"#{bid}", ta0 + 0.2 + k * 0.1, None)
def tape(bid, x, tt, colr):
    hx, hy = x + 130 - 40, 1500
    F.A(f'tl.to("#hand",{{opacity:1,x:{hx},y:{hy},duration:0.35,ease:"power3.out"}},{tt-0.4:.3f});')
    F.A(f'tl.to("#hand",{{scale:0.82,duration:0.08}},{tt-0.04:.3f});tl.to("#hand",{{scale:1,duration:0.2,ease:"back.out(3)"}},{tt+0.06:.3f});')
    F.A(f'tl.to("#{bid}c",{{backgroundColor:"{colr}",borderColor:"#fff",scale:1.15,duration:0.15}},{tt:.3f});tl.to("#{bid}c",{{scale:1,duration:0.3,ease:"back.out(3)"}},{tt+0.15:.3f});')
    F.S("click", tt, 0.4)
    for k in range(6):
        a = -math.pi / 2 + (k - 2.5) * 0.45; c = (VERTV, JAUNE, ROUGE)[k % 3]
        H.append(f'<div id="{bid}k{k}" style="position:absolute;left:{x+130-12}px;top:1450px;width:24px;height:24px;border-radius:50%;background:{c};opacity:0;z-index:31"></div>')
        F.A(f'tl.fromTo("#{bid}k{k}",{{opacity:1,x:0,y:0}},{{opacity:0,x:{math.cos(a)*170:.0f},y:{math.sin(a)*170:.0f},duration:0.6,ease:"power3.out",immediateRender:false}},{tt:.3f});')
F.A('tl.set("#hand",{x:540,y:1900},0);')
tape("cS", 110, T_ABO, ROUGE)
F.A(f'tl.to("#avPlus",{{rotation:90,opacity:0,scale:0.4,duration:0.2}},{T_ABO+0.05:.3f});')
F.A(f'tl.fromTo("#avOk",{{opacity:0,scale:0.4,rotation:-90}},{{opacity:1,scale:1,rotation:0,duration:0.3,ease:"back.out(2.5)",immediateRender:false}},{T_ABO+0.15:.3f});'); F.S("ding-vrai", T_ABO + 0.15, 0.3)
tape("cP", 410, T_PAR, "#1d9bf0")
for k in range(3):
    H.append(f'<div id="shr{k}" style="position:absolute;left:500px;top:1440px;opacity:0;z-index:31">{ICON_SHARE}</div>')
    F.A(f'tl.fromTo("#shr{k}",{{opacity:1,x:0,y:0,scale:0.6}},{{opacity:0,x:{(k-1)*260},y:-420,scale:1.1,duration:0.9,ease:"power2.out",immediateRender:false}},{T_PAR+0.1+k*0.08:.3f});')
F.S("whoosh-short", T_PAR + 0.1, 0.3)
tape("cE", 710, T_ENR, "#d9a400")
F.A(f'tl.to("#svB",{{attr:{{fill:"#fff"}},duration:0.15}},{T_ENR:.3f});'); F.S("sparkle", T_ENR + 0.1, 0.25)
F.A(f'tl.to("#hand",{{opacity:0,y:1900,duration:0.4,ease:"power2.in"}},{T_ENR+0.5:.3f});')
popin("#fE", tdim, "pop", 0.3)
F.A(f'tl.to("#fE",{{scale:1.05,duration:0.3,yoyo:true,repeat:2}},{tdim+0.4:.3f});')
tsig = t0("sig"); sgt = S["sig"]["toks"]
sortie("#f2", tsig - 0.45)
F.A(f'tl.to("#cS,#cP,#cE,#fE,#avN,#avOk",{{opacity:0,y:-60,filter:"blur(10px)",duration:0.3}},{tsig-0.45:.3f});')
F.A(f'tl.to("#av",{{y:-490,scale:0.62,transformOrigin:"540px 1040px",duration:0.6,ease:"power3.inOut"}},{tsig-0.45:.3f});')
H.append(f'<div class="grp" id="sig" style="z-index:32">'
         f'<div id="sg1" style="position:absolute;left:0;width:1080px;top:880px;text-align:center;font-size:96px;font-weight:700;color:#fff;opacity:0">Moi, le Raconteur,</div>'
         f'<div id="sg2" style="position:absolute;left:0;width:1080px;top:1010px;text-align:center;font-size:128px;font-weight:800;color:{JAUNE};line-height:1.05;opacity:0">je ne fais que<br>raconter&nbsp;!</div>'
         f'<div id="sg3" style="position:absolute;left:300px;top:1330px;width:480px;height:14px;border-radius:7px;background:linear-gradient(90deg,{VERT} 33%,{JAUNE} 33% 66%,{ROUGE} 66%);opacity:0"></div></div>')
tsg2 = t(sgt[3]) if len(sgt) > 3 else tsig + 0.8
F.A(f'tl.fromTo("#sg1",{{opacity:0,y:-60,filter:"blur(10px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.34,ease:"back.out(1.6)",immediateRender:false}},{tsig-0.05:.3f});')
F.A(f'tl.fromTo("#sg2",{{opacity:0,scale:1.6,filter:"blur(14px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.36,ease:"back.out(1.8)",immediateRender:false}},{tsg2-0.05:.3f});')
F.A(f'tl.set("#sg1,#sg2",{{filter:"none"}},{tsg2+0.4:.3f});')
F.A(f'tl.fromTo("#sg3",{{opacity:1,scaleX:0}},{{opacity:1,scaleX:1,duration:0.5,ease:"power3.out",immediateRender:false}},{tsg2+0.4:.3f});')
F.S("sparkle", tsg2 + 0.6, 0.3)
F.A(f'tl.fromTo("#sig",{{scale:1}},{{scale:1.06,duration:{TOTAL-tsig:.2f},ease:"none",immediateRender:false}},{tsig:.3f});')
F.A(f'tl.to("#hudT",{{opacity:0,duration:0.3}},{tsig-0.45:.3f});')

# ================================================================== 12. MOUVEMENTS CONTINUS
F.A(f'tl.set("#monde",{{y:0}},0);')
F.A(f'tl.set(".spot1,.spot2,.spot3,.spot4,.spot5",{{opacity:0}},0);')
F.A(f'tl.set("#railF",{{scaleY:0.001}},0);')
F.camera("#cam", 0, TOTAL, 1.0, 1.05, 0.4)
F.A(f'tl.fromTo(".solg",{{y:0}},{{y:60,duration:1,ease:"none",repeat:{int(TOTAL)},immediateRender:false}},0);')
for s in range(1, 6):
    lv = s - 1; per = 2.8 - 0.35 * lv
    F.A(f'tl.fromTo(".spot{s}",{{rotation:-16}},{{rotation:16,duration:{per:.2f},ease:"sine.inOut",yoyo:true,repeat:{int(TOTAL/per)},stagger:0.3,immediateRender:false}},0);')
    F.A(f'tl.fromTo(".bk{s}",{{y:0}},{{y:-{180+60*lv},duration:{3.5-0.4*lv:.2f},ease:"sine.inOut",yoyo:true,repeat:{int(TOTAL/(3.5-0.4*lv))},stagger:0.2,immediateRender:false}},0);')
F.A(f'tl.fromTo("#railM",{{scale:1}},{{scale:1.15,duration:0.6,ease:"sine.inOut",yoyo:true,repeat:{int(TOTAL/0.6)},immediateRender:false}},0);')
F.A(f'tl.fromTo("#hudT",{{scale:1}},{{scale:1.05,duration:1.2,ease:"sine.inOut",yoyo:true,repeat:{int(TOTAL/1.2)},immediateRender:false}},0);')
# toujours plus haut : entre deux montées, la caméra continue de grimper doucement (+40 px)

for sel, tt in ENT:
    F.A(f'tl.fromTo("{sel}",{{opacity:0,y:-60,filter:"blur(10px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.32,ease:"back.out(1.6)",immediateRender:false}},{tt-0.05:.3f});')
    F.A(f'tl.set("{sel}",{{filter:"none"}},{tt+0.3:.3f});')

H.append('</div></div>')      # fin #push, #cam
# intro claire (retour de Dieuvit : « les premières parties sont trop noires ») : plateau éclairé, drapeau, projecteurs
tib = t0("p0") - 0.4
beams = "".join(
    f'<div class="ib" id="ib{k}" style="position:absolute;left:{x}px;top:-200px;width:260px;height:2300px;transform-origin:50% 0;'
    f'background:linear-gradient(180deg,{c}cc,{c}22 70%,transparent);clip-path:polygon(40% 0,60% 0,100% 100%,0 100%);opacity:.38;mix-blend-mode:screen"></div>'
    for k, (x, c) in enumerate(((60, VERTV), (410, JAUNE), (760, ROUGE))))
_ihk = next(i for i, h in enumerate(H) if h and 'id="hk"' in h)
H.insert(_ihk, f'<div id="introBG" style="position:absolute;inset:0;z-index:2;overflow:hidden;'
         f'background:radial-gradient(ellipse at 50% 42%, #23a457 0%, #10703a 38%, #074422 72%, #042a15 100%)">'
         f'<img src="{IMG}congo-brazzaville.svg" id="ibF" style="position:absolute;left:-200px;top:520px;width:1480px;height:987px;opacity:.2;transform:rotate(-8deg)">'
         f'{beams}<div style="position:absolute;left:0;bottom:0;width:1080px;height:420px;background:linear-gradient(0deg,rgba(252,209,22,.35),transparent)"></div></div>')
F.A('tl.fromTo(".ib",{rotation:(i)=>[-18,0,18][i]},{rotation:(i)=>[14,-12,-16][i],duration:2.2,ease:"sine.inOut",yoyo:true,repeat:%d,immediateRender:false},0);' % max(1, int(tib / 2.2)))
F.A(f'tl.fromTo("#ibF",{{x:0,skewY:0}},{{x:-60,skewY:3,duration:3,ease:"sine.inOut",yoyo:true,repeat:{max(1,int(tib/3))},immediateRender:false}},0);')
F.A(f'tl.to("#introBG",{{opacity:0,duration:0.8,ease:"power2.in"}},{tib:.3f});')
# épisode 1 : petites poussées de caméra sur les passages mesurés trop calmes (mesure du 1er rendu)
for tt_ in (32.68, 33.33, 39.08, 39.73, 45.45, 48.18, 48.83, 49.48, 56.82, 57.47, 59.28, 59.93, 60.58, 62.35, 63.0, 63.65, 64.3, 73.25, 126.72, 142.75, 143.4):
    pousse(tt_, 0.025)
F.html("\n".join(h for h in H if h))

# musique : plus forte et plus « ouverte » à chaque palier, coupée net avant la réponse finale
mus = [[0.0, 0.09, 900]]
for p in range(5): mus.append([round(t0(f"p{p}"), 2), round(0.10 + 0.012 * p, 3), [1300, 2200, 4000, 8000, 20000][p]])
mus.append([round(QL["cd"][0] - 0.1, 2), 0.035, 20000]); mus.append([round(QL["ta"] - 0.05, 2), 0.16, 20000])
json.dump(mus, open(os.path.join(HERE, "audio", "musique.json"), "w"), indent=0)
print(F.ecrire(HERE, polices=("Barlow+Condensed:wght@600;700;800",)), "TOTAL", TOTAL, "mots", len(TOK), "non alignés", manques)
for s in SEGS:
    if s["kind"] in ("palier", "question", "qd") or s["id"] in ("hook", "bilan", "cta", "sig"):
        print(f'{s["id"]:>7} {t0(s["id"]):7.2f}')
# moments utiles pour les snapshots (python3 gen.py écrit audio/moments.json)
M = {"accroche": 0.9, "recap": round(tvu + 0.3, 2), "logo": round(tsv + 0.6, 2), "coeur_perdu": round(tcr + 0.25, 2)}
for p in range(5):
    tb_ = t0(f"p{p}")
    M[f"palier{p+1}_montee"] = round([m for m in MONTEES if m <= t([i for i in S[f"p{p}"]["toks"]][-1])][-1] + 0.55, 2)
for n, e in QEL.items():
    M[f"q{n}"] = round(e["cd"][0] - 0.3, 2); M[f"q{n}_chrono"] = round(e["cd"][-1] + 0.1, 2); M[f"q{n}_rep"] = round(e["ta"] + 0.9, 2)
M["quitte_ou_double"] = round((trouve("qd", "double") or tqd) + 0.5, 2)
M["sommet"] = round(tb0 + 1.0, 2); M["escalier"] = round(tcm + 0.6, 2); M["fin_boutons"] = round(T_ENR + 0.3, 2); M["signature"] = round(TOTAL - 0.4, 2)
json.dump(M, open(os.path.join(HERE, "audio", "moments.json"), "w"), indent=0)
