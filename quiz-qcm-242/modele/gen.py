# Quiz QCM 242 (Le Raconteur, jeudi) · générateur HyperFrames · prototype 2026-12-12
# Plateau télé : grand écran rond central (anneau tricolore + ampoules qui chassent), 4 pupitres A/B/C/D
# allumés sur la voix, chrono = les ampoules s'éteignent une à une, grand suspense (lumières coupées,
# roulement de tambour, pupitres qui clignotent, mauvaises réponses qui tombent une par une), joker 50/50,
# rangée de 6 jetons de score, fin avec la photo de profil DANS l'écran rond.
# Casting (pack video-plan-continu) : A mot qui monte d'en bas étiré + flou · B ligne écrasée au centre ·
# C zoom à travers l'écran rond (disque qui avale et rend l'écran), volets, éclair · D palettes (n° de
# question, années), compteur 0 -> 100 %, ampoules-chrono, podiums de score · E écran rond + pupitres ·
# F mur LED + projecteurs depuis le sol + brume · G +1 qui vole, X du joker, main 👆🏾 · H Congo sur vert nuit.
#
# POUR UN NOUVEL ÉPISODE : ne modifier que la partie « ÉPISODE » (textes = ce que dit la voix, repères
# automatiques dans audio/mots.json) et les photos dans assets/img/. Balises dans les textes :
#   *mot  = couleur d'accent       ^mot = instant de la révélation       ~A = le joker élimine le pupitre A
#   affiché=repère  (ex. 1966=mille : on affiche 1966, on cale sur le mot « mille » dit par la voix)
#   |     = retour à la ligne
import json, math, os, re, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
SK = os.path.expanduser("~/.claude/skills/video-plan-continu")
sys.path.insert(0, SK + "/scripts")
from gestes import Film

# ================================================================== ÉPISODE
EPISODE = "Ép. 1"          # affiché nulle part pour l'instant (titre dans la description TikTok)
SUIVANT = "jeudi"          # « Le prochain quiz arrive jeudi »
NIV = 6                    # nombre de questions (5 à 8)
HOOK = "Tu le vois tous les jours… mais tu ne l'as *jamais regardé !"
QS = [
    dict(niv="PIÈGE", pre=[], q="Sur le *drapeau du Congo, en haut à *gauche, il y a quelle *couleur ?",
         ch=["Jaune", "Rouge", "Vert", "Bleu"], bon="C", cd=3,
         sus="On coupe les *lumières… | Roulement de *tambour… | La bonne réponse…", rep="c'est la ^*C ! *Vert !",
         ex=["Un triangle *vert en haut, une bande *jaune en diagonale, du *rouge en bas."],
         vq=dict(k="drapeau"), va=dict(k="drapeau")),
    dict(niv="FACILE", pre=[("Question deux, *facile… | normalement !", "num")],
         q="Le *saka-saka, on le prépare avec quelles *feuilles ?",
         ch=["Patate douce", "Manioc", "Oseille", "Bananier"], bon="B", cd=3,
         rep="^*B !", ex=["Les feuilles de *manioc, pilées puis bouillies.", "À Kinshasa, on dit *pondu !"],
         vq=dict(k="photo", src="saka-plat.jpg", pos="50% 60%", cap="saka-saka"),
         va=dict(k="photo", src="saka-mortier.jpg", pos="50% 45%", cap="feuilles de manioc pilées")),
    dict(niv="MOYEN", pre=[("Question *trois !", "num")],
         q="Alain *Mabanckou, prix Renaudot, notre star de la littérature. | Il est né dans quelle *ville ?",
         ch=["Brazzaville", "Dolisie", "Pointe-Noire", "Paris"], bon="C", cd=3,
         rep="^*C !", ex=["*Pointe-Noire, en *1966=mille.", "Le *Renaudot, il l'a eu en *2006=deux !"],
         vq=dict(k="cut", src="mabanckou.png", cap="Alain Mabanckou"),
         va=dict(k="photo", src="pn03.jpg", pos="50% 55%", cap="Pointe-Noire", an="1966", an_mot="mille")),
    dict(niv="MOYEN", pre=[("*Stop ! | Tu es à combien sur *trois ?", "score"), ("Écris-le en *commentaire ! | Maintenant… ça *chauffe !", "feu"),
                           ("Question *quatre !", "num")],
         q="La Constitution donne deux *langues nationales au Congo. | Lesquelles ?",
         ch=["Lingala et swahili", "Lingala et kituba", "Kikongo et sango", "Téké et lingala"], bon="B", cd=3,
         joker="Tu hésites ? | *Joker *50-50=cinquante-cinquante ! | On enlève la ~A… et la ~C !",
         rep="^*B !", ex=["*Lingala et *kituba.", "Le français, lui, c'est la langue *officielle."],
         vq=dict(k="photo", src="tota21.jpg", pos="50% 55%", cap="marché Total, Brazzaville"),
         va=dict(k="photo", src="tota11.jpg", pos="50% 55%", cap="lingala · kituba")),
    dict(niv="DIFFICILE", pre=[("Les *tontons, | réveillez-vous !", "tontons"), ("Question *cinq !", "num")],
         q="La *rumba congolaise est entrée au patrimoine de l'*UNESCO en quelle année ?",
         ch=["2015=deux", "2019=deux", "2021=deux", "2023=deux"], bon="C", cd=5,
         rep="^*C !", ex=["*2021=deux, ensemble avec *Kinshasa.", "Deux rives, une seule *rumba !"],
         vq=dict(k="photo", src="bantous.jpg", pos="50% 45%", cap="les Bantous de la Capitale"),
         va=dict(k="photo", src="danse-rumba.jpg", pos="50% 50%", cap="rumba congolaise", an="2021", an_mot="deux")),
    dict(niv="EXPERT", pre=[("*Dernière question ! | Pas de *Google !", "google")],
         q="En *1974=mille, un club de Brazzaville devient *champion d'Afrique. | Lequel ?",
         ch=["Diables Noirs", "Étoile du Congo", "Inter Club", "le CARA"], bon="D", cd=5,
         sus="On éteint *tout… | Les quatre clubs *tremblent… | Le champion d'Afrique…", rep="c'est le ^*CARA ! | Réponse *D !",
         ex=["Contre les Égyptiens de *Ghazl *El *Mahallah !"],
         vq=dict(k="photo", src="stade.jpg", pos="50% 62%", cap="Brazzaville"),
         va=dict(k="photo", src="stade2.jpg", pos="50% 50%", cap="champion d'Afrique des clubs", an="1974", an_mot="contre")),
]
SCORE = ["Alors, ton *score ?"]
NIVEAUX = [("6/6", "champion du Congo", "six", "champion"), ("4 ou 5", "très fort", "quatre", "très"), ("moins de 4", "regarde les autres épisodes", "moins", "regarde")]
CTA = "Écris ton *score et ta *ville en commentaire !"
# ================================================================== FIN DE LA PARTIE ÉPISODE

VO = 0.25
W = json.load(open(os.path.join(HERE, "audio", "mots.json"), encoding="utf-8"))
def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))
WN = [norm(w["mot"]) for w in W]
def T(i): return round(W[i]["debut"] + VO, 3)
CUR = [0]
MANQUE = []
def cherche(mot, fenetre=14, avance=True):
    """Next spoken word matching `mot` from the cursor. Not found: warning + time just after the previous word."""
    n = norm(mot)
    for i in range(CUR[0], min(len(W), CUR[0] + fenetre)):
        if n and (WN[i] == n or (len(n) > 3 and WN[i].startswith(n)) or (len(WN[i]) > 3 and n.startswith(WN[i]))):
            if avance: CUR[0] = i + 1
            return T(i)
    MANQUE.append(f"{mot} (vers « {W[min(CUR[0], len(W)-1)]['mot']} »)")
    return T(max(0, CUR[0] - 1)) + 0.3

NUIT, NUIT2 = "#03170c", "#0a3a1f"
VERT, JAUNE, ROUGE, BLANC = "#009543", "#fcd116", "#dc241f", "#ffffff"
VERTV = "#1fc463"
OR = JAUNE
EMO = "font-family:'Noto Color Emoji'"
IMG = "assets/img/"
SCX, SCY, SR = 540, 600, 232          # écran rond
TXT_TOP = 872                         # zone de texte (sous l'écran)
PX, PW, PH = 80, 840, 104             # pupitres
PY = [1152, 1270, 1388, 1506]
LET = "ABCD"
COLL = {"A": VERT, "B": JAUNE, "C": ROUGE, "D": f"conic-gradient({VERT} 0 33%,{JAUNE} 0 66%,{ROUGE} 0)"}
TXTL = {"A": "#fff", "B": NUIT, "C": "#fff", "D": "#fff"}
NBULB = 28

# durée : fin de la voix + 1,2 s
TOTAL = round(W[-1]["fin"] + VO + 1.4, 2)
F = Film(total=TOTAL, fond=NUIT, police="Barlow Condensed")
F.style(f"""
  @font-face {{ font-family:'Noto Color Emoji'; src:url('assets/fonts/NotoColorEmoji.ttf') format('truetype'); }}
  .ln {{ position:absolute; left:70px; width:940px; font-weight:800; line-height:1.0; white-space:nowrap; color:{BLANC};
         text-align:center; text-shadow:0 6px 24px rgba(0,0,0,.6); z-index:10; }}
  .ln .m {{ display:inline-block; margin:0 .11em; opacity:0; transform-origin:50% 100%; }}
  .ac {{ color:{OR}; }}
  .grp {{ position:absolute; left:0; top:0; width:1080px; height:1920px; }}
  .emo {{ {EMO}; position:absolute; line-height:1; text-align:center; }}
  .pill {{ position:absolute; white-space:nowrap; font-weight:800; border-radius:60px; padding:8px 30px; }}
  .hid {{ opacity:0; }}
  .pan {{ position:absolute; left:{PX}px; width:{PW}px; height:{PH}px; border-radius:26px; opacity:0; z-index:12;
          background:linear-gradient(180deg, rgba(14,74,40,.95), rgba(3,23,12,.97)); border:4px solid rgba(255,255,255,.22);
          box-shadow:0 14px 34px rgba(0,0,0,.55); overflow:hidden; }}
  .pan .pg {{ position:absolute; inset:0; background:linear-gradient(180deg,#2ee07f,#00863c); opacity:0; }}
  .pan .pf {{ position:absolute; inset:0; background:#fff; opacity:0; }}
  .pan .pb {{ position:absolute; left:14px; top:12px; width:72px; height:72px; border-radius:50%; font-size:54px; font-weight:800;
             text-align:center; line-height:72px; text-shadow:0 2px 6px rgba(0,0,0,.6); box-shadow:0 0 0 4px rgba(255,255,255,.35); }}
  .pan .pt {{ position:absolute; left:112px; top:0; height:{PH-8}px; line-height:{PH-8}px; font-size:60px; font-weight:800; color:#fff; white-space:nowrap; }}
  .pan .ps {{ position:absolute; top:-20px; left:-260px; width:160px; height:150px; background:linear-gradient(100deg,transparent,rgba(255,255,255,.55),transparent); transform:skewX(-20deg); }}
  .ph {{ position:absolute; overflow:hidden; }}
  .ph img {{ position:absolute; left:0; top:0; width:100%; height:100%; object-fit:cover; }}
  .cut {{ position:absolute; filter:drop-shadow(0 24px 40px rgba(0,0,0,.6)); }}
  .jw {{ position:absolute; top:258px; width:52px; height:52px; border-radius:50%; border:4px solid rgba(252,209,22,.55); background:rgba(3,23,12,.7);
         color:{NUIT}; font-size:34px; font-weight:800; text-align:center; line-height:44px; z-index:11; }}
""")
H = []

# ================================================================== PLATEAU
H.append('<div id="cam" style="position:absolute;inset:0;transform-origin:540px 900px">')
H.append('<div id="push" style="position:absolute;inset:0;transform-origin:540px 900px">')
H.append(f'<div id="bg" style="position:absolute;inset:-60px;background:radial-gradient(ellipse at 50% 30%, #0f5a2f 0%, {NUIT2} 42%, {NUIT} 80%)"></div>')
# mur LED derrière l'écran : colonnes verticales + vague de lumière qui passe
cols = "".join(f'<div style="position:absolute;left:{k*96}px;top:0;width:70px;height:1100px;border-radius:12px;'
               f'background:linear-gradient(180deg, rgba(31,196,99,.0), rgba(31,196,99,.16) 30%, rgba(252,209,22,.10) 70%, rgba(31,196,99,0))"></div>' for k in range(12))
H.append(f'<div id="led" style="position:absolute;left:-20px;top:150px;width:1120px;height:1100px;z-index:1;opacity:.9">{cols}'
         f'<div id="ledW" style="position:absolute;left:-500px;top:0;width:500px;height:1100px;background:radial-gradient(ellipse at 50% 45%, rgba(252,209,22,.35), transparent 65%);mix-blend-mode:screen"></div></div>')
# sol brillant + halo sous les pupitres
H.append(f'<div style="position:absolute;left:-100px;top:1080px;width:1280px;height:700px;border-radius:50%;background:radial-gradient(ellipse at 50% 40%, rgba(31,196,99,.28), rgba(3,23,12,0) 65%);z-index:1"></div>')
H.append('<div id="sol" style="position:absolute;left:-200px;top:1640px;width:1480px;height:400px;z-index:1;opacity:.5;'
         'background:repeating-linear-gradient(90deg, rgba(252,209,22,.25) 0 4px, transparent 4px 120px);transform:perspective(500px) rotateX(60deg);transform-origin:50% 0"></div>')
# projecteurs qui montent du sol (vert, jaune, rouge, blanc)
for k, (x, rot, col) in enumerate(((60, 20, "31,196,99"), (360, 8, "252,209,22"), (720, -8, "220,36,31"), (1020, -20, "255,255,255"))):
    H.append(f'<div class="spot" id="spot{k}" style="position:absolute;left:{x-230}px;top:40px;width:460px;height:1880px;transform-origin:50% 100%;transform:rotate({rot}deg);'
             f'background:linear-gradient(to top, rgba({col},.30), rgba({col},.06) 70%, transparent);clip-path:polygon(0 0,100% 0,56% 100%,44% 100%);filter:blur(8px);z-index:2;mix-blend-mode:screen"></div>')
# brume
for k, (x, y, r) in enumerate(((150, 420, 160), (930, 380, 140), (240, 1100, 120), (860, 1050, 150), (540, 1750, 200))):
    H.append(f'<div id="hz{k}" style="position:absolute;left:{x-r}px;top:{y-r}px;width:{2*r}px;height:{2*r}px;border-radius:50%;background:{(VERTV, JAUNE, ROUGE)[k%3]};opacity:.14;filter:blur(30px);z-index:2"></div>')

# l'écran rond : anneau tricolore + fond noir + contenus (un calque par question)
H.append(f'<div id="scrR" style="position:absolute;left:{SCX-SR-30}px;top:{SCY-SR-30}px;width:{2*SR+60}px;height:{2*SR+60}px;border-radius:50%;z-index:5;'
         f'background:conic-gradient({VERT} 0 33.3%, {JAUNE} 0 66.6%, {ROUGE} 0);box-shadow:0 0 60px rgba(252,209,22,.35), 0 30px 60px rgba(0,0,0,.6)"></div>')
H.append(f'<div id="scr" style="position:absolute;left:{SCX-SR}px;top:{SCY-SR}px;width:{2*SR}px;height:{2*SR}px;border-radius:50%;overflow:hidden;z-index:5;'
         f'background:radial-gradient(circle at 50% 35%, #0e2a1a, #010a05 75%);box-shadow:inset 0 0 50px rgba(0,0,0,.9)">')
SCR_CONTENT_AT = len(H)       # les contenus de l'écran sont insérés ici
H.append('</div>')
# ampoules autour de l'écran (deux groupes qui chassent)
be, bo = [], []
for i in range(NBULB):
    a = -math.pi / 2 + i / NBULB * 2 * math.pi
    x, y = SCX + math.cos(a) * (SR + 58), SCY + math.sin(a) * (SR + 58)
    (be if i % 2 == 0 else bo).append(f'<div id="bl{i}" class="blk" style="position:absolute;left:{x-13:.0f}px;top:{y-13:.0f}px;width:26px;height:26px;border-radius:50%;'
                                      f'background:#fff3a0;box-shadow:0 0 0 4px {JAUNE}, 0 0 18px 6px rgba(252,209,22,.75)"></div>')
H.append(f'<div id="bulbs" style="position:absolute;inset:0;z-index:6"><div id="bE" class="grp">{"".join(be)}</div><div id="bO" class="grp">{"".join(bo)}</div></div>')
# voile pour « on coupe les lumières »
H.append(f'<div id="voile" style="position:absolute;inset:-60px;background:#000;opacity:0;z-index:7"></div>')
H.append(f'<div id="pinceau" style="position:absolute;left:290px;top:-100px;width:500px;height:1800px;transform-origin:50% 0;opacity:0;z-index:8;'
         f'background:linear-gradient(to bottom, rgba(255,255,255,.35), rgba(255,255,255,.08) 75%, transparent);clip-path:polygon(44% 0,56% 0,100% 100%,0 100%);filter:blur(6px);mix-blend-mode:screen"></div>')

# HUD : titre, n° de question en palette, jetons de score, joker
H.append(f'<div id="hudT" class="pill" style="left:70px;top:150px;font-size:44px;color:#fff;border:4px solid {JAUNE};background:rgba(3,23,12,.7);z-index:11">'
         f'QUIZ <span style="color:{JAUNE}">100&nbsp;%</span> <span style="color:{VERTV}">CON</span><span style="color:{JAUNE}">G</span><span style="color:#ff5148">O</span></div>')
H.append(f'<div id="hudQ" style="position:absolute;left:720px;top:146px;display:flex;align-items:center;gap:10px;font-weight:800;font-size:64px;color:#fff;z-index:11">'
         f'<div>Q</div><div style="position:relative;width:64px;height:92px;border-radius:12px;background:#0b4a26;perspective:400px">'
         + "".join(f'<div id="hq{k}" style="position:absolute;left:0;top:0;width:64px;height:92px;line-height:92px;text-align:center;color:{JAUNE};opacity:{1 if k == 0 else 0}">{k if k else "·"}</div>' for k in range(NIV + 1)) + '</div>'
         f'<div style="color:{OR}">/{NIV}</div></div>')
for k in range(NIV):
    H.append(f'<div class="jw" id="jw{k}" style="left:{80+k*70}px">{k+1}</div>')
JKX, JKY = 880, 250
H.append(f'<div id="jkH" style="position:absolute;left:{JKX}px;top:{JKY}px;width:68px;height:68px;border-radius:50%;z-index:11;'
         f'background:radial-gradient(circle at 35% 30%, #fff6b0, {JAUNE} 45%, #b8920a);color:{NUIT};font-size:22px;font-weight:800;text-align:center;line-height:68px;'
         f'box-shadow:0 0 0 4px {ROUGE}, 0 0 24px rgba(252,209,22,.7);transform-origin:50% 50%">50:50</div>')
H.append(f'<div id="jkX" style="position:absolute;left:{JKX-6}px;top:{JKY+30}px;width:80px;height:8px;border-radius:4px;background:{ROUGE};transform:rotate(-35deg);opacity:0;z-index:11"></div>')

SCRC = []        # contenus de l'écran (insérés plus tard dans #scr)

# ================================================================== TEXTE
ENT = []
PUNCT = {"!", "?", ":", ";", "…", "%"}
def parse(texte):
    """-> list of tokens (display, anchor, accent, mark) ; '|' for line breaks."""
    out = []
    for tok in texte.split():
        if tok == "|": out.append("|"); continue
        if tok in PUNCT and out and out[-1] != "|":
            d, a, ac, mk = out[-1]; out[-1] = (d + "&nbsp;" + tok, a, ac, mk); continue
        mk = None
        if tok.startswith("^"): mk, tok = "rev", tok[1:]
        if tok.startswith("~"): mk, tok = "elim:" + tok[1], tok[1:]
        ac = tok.startswith("*"); tok = tok.lstrip("*")
        d, _, a = tok.partition("=")
        out.append((d, a or d, ac, mk))
    return out
def wrap(toks, size, maxw=930):
    lines, cur, w = [], [], 0
    for tk in toks:
        if tk == "|":
            if cur: lines.append(cur)
            cur, w = [], 0; continue
        cw = (len(tk[0].replace("&nbsp;", " ")) * 0.43 + 0.22) * size
        if cur and w + cw > maxw: lines.append(cur); cur, w = [], 0
        cur.append(tk); w += cw
    if cur: lines.append(cur)
    return lines
def bloc(bid, texte, size=100, top=TXT_TOP, lh=1.08, z=10, fenetre=14):
    """Text block aligned on the voice. Returns (first word time, marks dict, number of lines)."""
    lines = wrap(parse(texte), size)
    out, marks, t0 = [f'<div class="grp" id="{bid}" style="z-index:{z}">'], {}, None
    for li, ln in enumerate(lines):
        sp = []
        for k, (d, a, ac, mk) in enumerate(ln):
            wid = f"{bid}l{li}w{k}"
            tt = cherche(a, fenetre if t0 is None else 14)
            if t0 is None: t0 = tt
            if mk: marks[mk] = tt
            sp.append(f'<span class="m{" ac" if ac else ""}" id="{wid}">{d}</span>')
            ENT.append((f"#{wid}", tt))
        out.append(f'<div class="ln" style="top:{top + li*size*lh:.0f}px;font-size:{size}px">{"".join(sp)}</div>')
    out.append('</div>')
    H.append("".join(out))
    return t0, marks, len(lines)
def sortie(bid, tt):
    F.A(f'tl.to("#{bid}",{{opacity:0,scaleY:0,transformOrigin:"540px {TXT_TOP+120}px",filter:"blur(8px)",duration:0.26,ease:"power2.in"}},{tt:.3f});')

# ================================================================== HELPERS (repris de quiz-vrai-ou-faux)
def popin(sel, tt, son="pop", vol=0.22, y=40):
    F.A(f'tl.fromTo("{sel}",{{opacity:0,scale:0.4,y:{y},filter:"blur(10px)"}},{{opacity:1,scale:1,y:0,filter:"blur(0px)",duration:0.34,ease:"back.out(2)",immediateRender:false}},{tt:.3f});')
    F.A(f'tl.set("{sel}",{{filter:"none"}},{tt+0.35:.3f});')
    if son: F.S(son, tt, vol)
def fade_out(sel, tt):
    F.A(f'tl.to("{sel}",{{opacity:0,scale:0.92,filter:"blur(10px)",duration:0.3}},{tt:.3f});')
def ecran_photo(pid, src, pos="50% 50%"):
    return (f'<div class="ph" id="{pid}" style="left:0;top:0;width:{2*SR}px;height:{2*SR}px;opacity:0">'
            f'<img id="{pid}i" src="{IMG}{src}" style="object-position:{pos}"></div>')
def ecran_in(pid, tt, duree_kb=4.0, son="whoosh-short"):
    """The photo opens from the centre of the round screen, then slow zoom (Ken Burns)."""
    F.A(f'tl.fromTo("#{pid}",{{opacity:1,clipPath:"circle(0% at 50% 50%)"}},{{opacity:1,clipPath:"circle(71% at 50% 50%)",duration:0.5,ease:"power3.out",immediateRender:false}},{tt-0.05:.3f});')
    F.A(f'tl.fromTo("#{pid}i",{{scale:1.3,filter:"blur(8px)"}},{{scale:1.0,filter:"blur(0px)",duration:0.55,ease:"power3.out",immediateRender:false}},{tt-0.05:.3f});')
    F.A(f'tl.to("#{pid}i",{{scale:1.14,x:-12,duration:{max(1.0, duree_kb):.2f},ease:"none"}},{tt+0.55:.3f});')
    F.A(f'tl.set("#{pid}i",{{filter:"none"}},{tt+0.55:.3f});')
    if son: F.S(son, tt, 0.25)
def legende(lid, texte, tt, couleur=VERT, coul_txt="#fff"):
    H.append(f'<div class="pill hid" id="{lid}" style="left:0;top:{SCY+SR-16}px;font-size:40px;background:{couleur};color:{coul_txt};z-index:9;'
             f'transform-origin:50% 50%;left:{SCX}px;translate:-50% 0">{texte}</div>')
    popin(f"#{lid}", tt, None)

# ================================================================== PUPITRES
def pupitres(n, ch):
    out = []
    for k, L in enumerate(LET):
        d = parse(ch[k])[0][0] if "=" in ch[k] else ch[k]
        out.append(f'<div class="pan" id="p{n}{L}" style="top:{PY[k]}px"><div class="pg" id="p{n}{L}g"></div><div class="pf" id="p{n}{L}f"></div>'
                   f'<div class="pb" style="background:{COLL[L]};color:{TXTL[L]}">{L}</div><div class="pt">{d}</div><div class="ps" id="p{n}{L}s"></div></div>')
    H.append(f'<div class="grp" id="pp{n}" style="z-index:12">{"".join(out)}</div>')
def pupitre_on(sel, tt):
    F.A(f'tl.fromTo("{sel}",{{opacity:0,y:70,scaleY:1.4,filter:"blur(10px)"}},{{opacity:1,y:0,scaleY:1,filter:"blur(0px)",duration:0.32,ease:"power3.out",immediateRender:false}},{tt-0.05:.3f});')
    F.A(f'tl.set("{sel}",{{filter:"none"}},{tt+0.3:.3f});')
    F.A(f'tl.fromTo("{sel}f",{{opacity:0.8}},{{opacity:0,duration:0.35,immediateRender:false}},{tt:.3f});')
    F.A(f'tl.fromTo("{sel}s",{{x:0}},{{x:1300,duration:0.6,ease:"power2.inOut",immediateRender:false}},{tt+0.05:.3f});')
    F.S("panneau-on", tt, 0.3)
def tombe(sel, tt, sens=1, son="elimine"):
    """A wrong answer falls away (rotation + speed blur)."""
    F.A(f'tl.to("{sel}",{{y:520,rotation:{9*sens},opacity:0,filter:"blur(8px)",duration:0.55,ease:"power3.in"}},{tt:.3f});')
    if son: F.S(son, tt + 0.05, 0.3)
def bonne(n, L, tt, k_jeton):
    sel = f"#p{n}{L}"
    F.A(f'tl.to("{sel}g",{{opacity:1,duration:0.15}},{tt-0.02:.3f});')
    F.A(f'tl.fromTo("{sel}",{{scale:1}},{{scale:1.07,duration:0.14,ease:"power2.out",yoyo:true,repeat:1,immediateRender:false}},{tt:.3f});')
    F.A(f'tl.to("{sel}",{{boxShadow:"0 0 0 6px #fff, 0 0 60px rgba(31,196,99,.9)",duration:0.2}},{tt:.3f});')
    F.A(f'tl.fromTo("{sel}s",{{x:0}},{{x:1300,duration:0.55,ease:"power2.inOut",immediateRender:false}},{tt+0.25:.3f});')
    F.S("bonne-reponse", tt, 0.4)
    # éclats tricolores
    k0 = PY[LET.index(L)] + PH // 2
    for k in range(10):
        a = k / 10 * 2 * math.pi; c = (VERTV, JAUNE, ROUGE)[k % 3]
        H.append(f'<div id="z{n}{k}" style="position:absolute;left:{540-12}px;top:{k0-12}px;width:24px;height:24px;border-radius:{"50%" if k%2 else "4px"};background:{c};opacity:0;z-index:13"></div>')
        F.A(f'tl.fromTo("#z{n}{k}",{{opacity:1,x:0,y:0}},{{opacity:0,x:{math.cos(a)*520:.0f},y:{math.sin(a)*240:.0f},rotation:220,duration:0.8,ease:"power3.out",immediateRender:false}},{tt:.3f});')
    # +1 qui vole vers le jeton
    jx, jy = 80 + k_jeton * 70 + 26, 284
    H.append(f'<div id="pl{n}" style="position:absolute;left:{540-60}px;top:{k0-45}px;width:120px;text-align:center;font-size:76px;font-weight:800;color:{JAUNE};opacity:0;z-index:14;text-shadow:0 0 20px rgba(252,209,22,.8)">+1</div>')
    F.A(f'tl.fromTo("#pl{n}",{{opacity:0,scale:0.4}},{{opacity:1,scale:1.2,duration:0.25,ease:"back.out(2)",immediateRender:false}},{tt+0.35:.3f});')
    F.A(f'tl.to("#pl{n}",{{x:{jx-540},y:{jy-k0},scale:0.4,filter:"blur(4px)",duration:0.55,ease:"power3.in"}},{tt+0.65:.3f});')
    F.A(f'tl.to("#pl{n}",{{opacity:0,duration:0.1}},{tt+1.18:.3f});')
    F.A(f'tl.to("#jw{k_jeton}",{{backgroundColor:"{VERTV}",borderColor:"#fff",color:"#fff",scale:1.3,duration:0.15}},{tt+1.18:.3f});tl.to("#jw{k_jeton}",{{scale:1,duration:0.3,ease:"back.out(3)"}},{tt+1.33:.3f});')
    F.S("click", tt + 1.18, 0.3)

# ================================================================== CHRONO (les ampoules s'éteignent)
def chrono(n, tcd, tfin, nombres):
    for i in range(NBULB):
        F.A(f'tl.to("#bl{i}",{{opacity:0.12,duration:0.12}},{tcd + (tfin - tcd) * i / NBULB:.3f});')
    for k, (txt, td) in enumerate(nombres):
        did = f"cd{n}_{k}"
        SCRC.append(f'<div id="{did}" style="position:absolute;left:0;top:{SR-170}px;width:{2*SR}px;text-align:center;font-size:330px;font-weight:800;line-height:1;'
                    f'color:{OR if k == len(nombres)-1 else "#fff"};opacity:0;text-shadow:0 0 40px rgba(0,0,0,.8)">{txt}</div>')
        nxt = nombres[k+1][1] if k + 1 < len(nombres) else tfin
        F.A(f'tl.fromTo("#{did}",{{opacity:0,scale:1.9,filter:"blur(12px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.26,ease:"back.out(2)",immediateRender:false}},{td-0.06:.3f});')
        F.A(f'tl.to("#{did}",{{opacity:0,scale:0.5,filter:"blur(8px)",duration:0.18}},{nxt-0.16:.3f});')
        F.S("tic-qcm", td, 0.45)
def rallume(tt):
    F.A(f'tl.to(".blk",{{opacity:1,duration:0.2}},{tt:.3f});')

# ================================================================== JETONS / SCÈNES SPÉCIALES DE L'ÉCRAN
def numero(n, niv, tt):
    """Question number on a split-flap board inside the screen + level pill."""
    bid = f"fq{n}"
    SCRC.append(f'<div id="{bid}w" style="position:absolute;left:0;top:0;width:{2*SR}px;height:{2*SR}px;opacity:0">'
                f'{Film.palettes_html(bid, 1, SR-95, SR-150, w=190, h=270, fond_case="#021208", face="#0b4a26", texte=JAUNE)}</div>')
    F.A(f'tl.set("#{bid}w",{{opacity:1}},{tt-0.05:.3f});')
    F.palettes(bid, str(n), tt)
    return f"#{bid}w"

# ================================================================== CONSTRUCTION
REP = []          # key times (printed at the end, for snapshots)
RUN = []          # (n, t_start, t_end, groups to hide)
t_first = None

# ---------- intro rapide : accroche sur la question 1 (le drapeau est déjà là à la 1re image)
CUR[0] = 0
for n, q in enumerate(QS, 1):
    g = []      # éléments à cacher à la fin de la question
    start = None
    # écran : visuel de la question
    vq, va = q["vq"], q["va"]
    # --- blocs d'avant-question (relances)
    blocs = []
    pre_vis = []
    if n == 1:
        t0, _, _ = bloc(f"h{n}", HOOK, 100, top=TXT_TOP, fenetre=6); blocs.append((f"h{n}", t0)); start = 0.0
    for k, (txt, vis) in enumerate(q["pre"]):
        bid = f"r{n}_{k}"
        t0, _, nl = bloc(bid, txt, 104, top=TXT_TOP + 10, fenetre=60 if k == 0 else 20)
        blocs.append((bid, t0))
        if start is None: start = t0
        if vis == "num":
            sel = numero(n, q["niv"], t0); g.append(sel); pre_vis.append((sel, len(blocs)))
        elif vis in ("score", "feu", "tontons", "google"):
            eid = f"e{n}_{k}"
            inner = {"score": f'<div style="position:absolute;left:0;top:{SR-150}px;width:{2*SR}px;text-align:center;font-size:240px;font-weight:800;color:#fff;line-height:1"><span style="color:{OR}">?</span><span style="font-size:150px">/3</span></div>',
                     "feu": f'<div class="emo" style="left:{SR-130}px;top:{SR-140}px;width:260px;font-size:250px">🔥</div>',
                     "tontons": f'<div class="emo" style="left:{SR-130}px;top:{SR-140}px;width:260px;font-size:250px">👴🏾</div>',
                     "google": f'<div class="emo" style="left:{SR-130}px;top:{SR-140}px;width:260px;font-size:230px">🔍</div>'
                               f'<div style="position:absolute;left:{SR-150}px;top:{SR-150}px;width:300px;height:300px;border-radius:50%;border:22px solid {ROUGE}"></div>'
                               f'<div style="position:absolute;left:{SR-160}px;top:{SR-11}px;width:320px;height:22px;background:{ROUGE};transform:rotate(-45deg)"></div>'}[vis]
            SCRC.append(f'<div id="{eid}" style="position:absolute;left:0;top:0;width:{2*SR}px;height:{2*SR}px;opacity:0">{inner}</div>')
            popin(f"#{eid}", t0, "impact-bass-1" if vis in ("score", "google") else "pop", 0.28)
            F.A(f'tl.to("#{eid}",{{rotation:8,duration:0.22,yoyo:true,repeat:5,ease:"sine.inOut"}},{t0+0.4:.3f});')
            g.append(f"#{eid}"); pre_vis.append((f"#{eid}", len(blocs)))
            if vis == "score":
                H.append(f'<div id="cm{n}" class="pill" style="left:200px;top:{PY[1]}px;font-size:66px;background:#fff;color:{NUIT};opacity:0;z-index:12;padding:20px 50px"><span style="{EMO}">💬</span> 2/3 · Brazza</div>')
                g.append(f"#cm{n}")
    # numéro dans le HUD + pilule de niveau + jetons rallumés
    tq_hud = blocs[0][1] if blocs else None
    # --- question
    tq0, _, nlq = bloc(f"q{n}", q["q"], 80 if len(q["q"]) > 60 else 88, top=TXT_TOP, fenetre=60)
    if start is None: start = tq0
    blocs.append((f"q{n}", tq0))
    th = (tq_hud or tq0) - 0.1 if n > 1 else 0.0
    F.A(f'tl.to("#hq{n-1}",{{rotationX:90,opacity:0,duration:0.12,ease:"power2.in"}},{th:.3f});'
        f'tl.fromTo("#hq{n}",{{rotationX:-90,opacity:0}},{{rotationX:0,opacity:1,duration:0.22,ease:"back.out(2)",immediateRender:false}},{th+0.12:.3f});')
    F.S("click", th + 0.12, 0.25)
    niv_col = {"PIÈGE": ROUGE, "FACILE": VERT, "MOYEN": VERT, "DIFFICILE": "#e07b00", "EXPERT": ROUGE}[q["niv"]]
    legende(f"nv{n}", q["niv"], tq_hud or (tq0 if n > 1 else 0.05), niv_col)
    g.append(f"#nv{n}")
    # visuel de la question (dès le premier mot de la question ; à la 1re image pour la question 1)
    tv = 0.0 if n == 1 else tq0
    if vq["k"] == "drapeau":
        SCRC.append(f'<div id="vq{n}" style="position:absolute;left:{SR-260}px;top:{SR-175}px;width:520px;height:347px;opacity:0">'
                    f'<img id="vq{n}i" src="{IMG}congo-brazzaville.svg" style="width:520px;height:347px;filter:grayscale(1) brightness(.55) contrast(1.2)"></div>'
                    f'<div id="vq{n}m" style="position:absolute;left:{SR-170}px;top:{SR-160}px;font-size:170px;font-weight:800;color:{OR};opacity:0;text-shadow:0 0 30px #000">?</div>')
        F.A(f'tl.set("#vq{n}",{{opacity:1}},0);tl.set("#vq{n}m",{{opacity:1}},0);')
        F.A(f'tl.fromTo("#vq{n}",{{scale:1.25,rotation:-6}},{{scale:1,rotation:0,duration:0.8,ease:"power3.out",immediateRender:false}},0);')
        F.A(f'tl.to("#vq{n}",{{skewY:3,duration:0.5,ease:"sine.inOut",yoyo:true,repeat:11}},0.8);')
        F.A(f'tl.to("#vq{n}m",{{rotation:14,scale:1.15,duration:0.3,yoyo:true,repeat:19,ease:"sine.inOut"}},0.3);')
        g.append(f"#vq{n}")
    elif vq["k"] == "cut":
        SCRC.append(f'<div class="ph" id="vq{n}" style="left:0;top:0;width:{2*SR}px;height:{2*SR}px;opacity:0;background:radial-gradient(circle at 50% 40%, rgba(252,209,22,.55), rgba(0,149,67,.35) 45%, #021208 75%)"><div id="vq{n}i"></div></div>')
        H.append(f'<img class="cut" id="vc{n}" src="{IMG}{vq["src"]}" style="left:{SCX-215}px;top:{SCY-SR-70}px;height:{2*SR+60}px;opacity:0;z-index:9">')
        F.A(f'tl.fromTo("#vc{n}",{{opacity:0,y:240,scale:0.8,filter:"blur(12px)"}},{{opacity:1,y:0,scale:1,filter:"blur(0px)",duration:0.45,ease:"back.out(1.5)",immediateRender:false}},{tv-0.05:.3f});')
        F.A(f'tl.set("#vc{n}",{{filter:"none"}},{tv+0.42:.3f});'); F.S("whoosh-short", tv, 0.25)
        F.A(f'tl.to("#vc{n}",{{y:-12,duration:0.7,ease:"sine.inOut",yoyo:true,repeat:7}},{tv+0.5:.3f});')
        F.A(f'tl.set("#vq{n}",{{opacity:1}},{tv:.3f});')
        g.append(f"#vq{n}"); g.append(f"#vc{n}")
    else:
        SCRC.append(ecran_photo(f"vq{n}", vq["src"], vq.get("pos", "50% 50%")))
        ecran_in(f"vq{n}", tv, 6.0)
        g.append(f"#vq{n}")
    if vq.get("cap"):
        legende(f"cq{n}", vq["cap"], tv + 0.45, "#fff", NUIT); g.append(f"#cq{n}")
        F.A(f'tl.to("#nv{n}",{{opacity:0,duration:0.2}},{tv+0.3:.3f});')
    # --- pupitres A B C D, chacun sur sa lettre
    pupitres(n, q["ch"])
    g.append(f"#pp{n}")
    for k, L in enumerate(LET):
        tl_ = cherche(L, 30)
        cherche(parse(q["ch"][k])[0][1], 6)
        pupitre_on(f"#p{n}{L}", tl_)
    # --- joker 50/50
    elim = []
    if q.get("joker"):
        tj, mk, _ = bloc(f"j{n}", q["joker"], 80, top=TXT_TOP, fenetre=10)
        blocs.append((f"j{n}", tj))
        t50 = tj + 0.5
        # le jeton du HUD vole au centre de l'écran en tournant
        jx0, jy0 = JKX + 34, JKY + 34
        F.A(f'tl.to("#jkH",{{x:{SCX-jx0},y:{SCY-jy0},scale:4.2,rotationY:720,zIndex:30,duration:0.7,ease:"power3.inOut"}},{t50:.3f});')
        F.S("joker", t50 + 0.1, 0.45); F.S("whoosh", t50, 0.35)
        F.A(f'tl.to("#jkH",{{scale:4.6,duration:0.3,yoyo:true,repeat:3,ease:"sine.inOut"}},{t50+0.7:.3f});')
        F.A(f'tl.to("#vq{n}",{{opacity:0.25,duration:0.3}},{t50:.3f});')
        for key, tt in sorted(mk.items(), key=lambda x: x[1]):
            if key.startswith("elim:"):
                L = key[-1]; elim.append(L)
                xid = f"jx{n}{L}"
                H.append(f'<div id="{xid}" style="position:absolute;left:{PX}px;top:{PY[LET.index(L)]+PH//2-9}px;width:{PW}px;height:18px;border-radius:9px;background:{ROUGE};z-index:13;opacity:0;box-shadow:0 0 20px {ROUGE}"></div>')
                F.A(f'tl.fromTo("#{xid}",{{opacity:1,scaleX:0,rotation:-4}},{{opacity:1,scaleX:1,duration:0.2,ease:"power3.out",immediateRender:false}},{tt:.3f});')
                F.S("glitch-1", tt, 0.3)
                tombe(f"#p{n}{L},#{xid}", tt + 0.3, 1 if LET.index(L) % 2 else -1)
        tback = max(mk.values()) + 0.7
        F.A(f'tl.to("#jkH",{{x:0,y:0,scale:1,rotationY:0,opacity:0.45,duration:0.6,ease:"power3.inOut"}},{tback:.3f});')
        F.A(f'tl.to("#jkX",{{opacity:1,duration:0.2}},{tback+0.6:.3f});')
        F.A(f'tl.to("#vq{n}",{{opacity:1,duration:0.3}},{tback:.3f});')
    # --- chrono
    mots_cd = ["trois", "deux", "un"] if q["cd"] == 3 else ["cinq", "quatre", "trois", "deux", "un"]
    tcds = [cherche(m, 40 if i == 0 else 6) for i, m in enumerate(mots_cd)]
    nombres = [(str(len(mots_cd) - i), tt) for i, tt in enumerate(tcds)]
    tcd_fin = tcds[-1] + 0.55
    chrono(n, tcds[0] - 0.1, tcd_fin, nombres)
    F.A(f'tl.to("#vq{n},#vc{n}" ,{{opacity:0.3,duration:0.25}},{tcds[0]-0.2:.3f});' if vq["k"] == "cut" else f'tl.to("#vq{n}",{{opacity:0.3,duration:0.25}},{tcds[0]-0.2:.3f});')
    # pupitres qui respirent pendant le chrono (anti-gel)
    for k, L in enumerate(LET):
        if L not in elim:
            F.A(f'tl.to("#p{n}{L}",{{scale:1.025,duration:0.25,yoyo:true,repeat:1,ease:"sine.inOut"}},{tcds[min(k, len(tcds)-1)]:.3f});')
    # --- suspense / réponse
    restants = [L for L in LET if L not in elim and L != q["bon"]]
    if q.get("sus"):
        ts, _, _ = bloc(f"s{n}", q["sus"], 80, top=TXT_TOP, fenetre=8)
        blocs.append((f"s{n}", ts))
    tr0, mk, _ = bloc(f"a{n}", q["rep"], 150 if len(q["rep"]) < 12 else 116, top=TXT_TOP, fenetre=12)
    blocs.append((f"a{n}", tr0))
    trev = mk.get("rev", tr0)
    if q.get("sus"):
        # lumières coupées, tambour, pinceau de lumière, pupitres qui clignotent, mauvaises réponses une par une
        F.A(f'tl.to("#voile",{{opacity:0.72,duration:0.3}},{ts-0.1:.3f});')
        F.A(f'tl.to(".spot",{{opacity:0.08,duration:0.3}},{ts-0.1:.3f});tl.to("#bulbs,#led",{{opacity:0.15,duration:0.3}},{ts-0.1:.3f});')
        F.S("lumieres-off", ts - 0.05, 0.5)
        F.sfx.append(("roulement-tambour", round(ts + 0.1, 3), 0.42, round(trev - ts - 0.05, 2)))
        F.A(f'tl.fromTo("#pinceau",{{opacity:0,rotation:-22}},{{opacity:1,rotation:22,duration:{(trev-ts)/2:.2f},ease:"sine.inOut",yoyo:true,repeat:1,immediateRender:false}},{ts:.3f});')
        F.A(f'tl.to("#pinceau",{{opacity:0,duration:0.2}},{trev:.3f});')
        t_ch0, t_ch1 = ts + 0.3, ts + (trev - ts) * 0.55
        k, tt = 0, t_ch0
        vivants = [L for L in LET if L not in elim]
        while tt < t_ch1:
            L = vivants[k % len(vivants)]
            F.A(f'tl.fromTo("#p{n}{L}f",{{opacity:0.75}},{{opacity:0,duration:0.22,immediateRender:false}},{tt:.3f});')
            F.S("click-soft", tt, 0.12)
            k += 1; tt += max(0.11, 0.2 - 0.01 * k)
        t_f0, t_f1 = t_ch1 + 0.1, trev - 0.3
        for i, L in enumerate(restants):
            tt = t_f0 + (t_f1 - t_f0) * (i / max(1, len(restants) - 1)) if len(restants) > 1 else t_f1
            tombe(f"#p{n}{L}", tt, 1 if i % 2 else -1)
            F.A(f'tl.to("#push",{{x:{(-1)**i*10},duration:0.06,yoyo:true,repeat:1}},{tt+0.5:.3f});')
        F.A(f'tl.to("#voile",{{opacity:0,duration:0.25}},{trev:.3f});tl.to(".spot",{{opacity:1,duration:0.25}},{trev:.3f});tl.to("#bulbs,#led",{{opacity:1,duration:0.25}},{trev:.3f});')
        F.eclair_blanc(trev + 0.05, z=40)
    else:
        for i, L in enumerate(restants):
            tombe(f"#p{n}{L}", trev + i * 0.06, 1 if i % 2 else -1, son="elimine" if i == 0 else None)
    bonne(n, q["bon"], trev, n - 1)
    F.pousse_camera("#push", trev + 0.05, 0.035)
    rallume(trev + 0.1)
    # --- visuel de la réponse : l'écran se retourne
    tex0 = None
    exb = []
    for k, txt in enumerate(q["ex"]):
        t0, _, _ = bloc(f"x{n}_{k}", txt, 84, top=TXT_TOP + 20)
        exb.append((f"x{n}_{k}", t0)); blocs.append((f"x{n}_{k}", t0))
        if tex0 is None: tex0 = t0
    ta = trev + 0.25
    if va["k"] != "drapeau": F.A(f'tl.to("#vq{n}",{{opacity:0,duration:0.15}},{ta:.3f});')
    if vq["k"] == "cut": F.A(f'tl.to("#vc{n}",{{opacity:0,y:200,scale:0.8,filter:"blur(10px)",duration:0.3}},{ta:.3f});')
    if vq.get("cap"): F.A(f'tl.to("#cq{n}",{{opacity:0,duration:0.2}},{ta:.3f});')
    F.A(f'tl.fromTo("#scr",{{rotationY:0}},{{rotationY:90,transformPerspective:900,duration:0.16,ease:"power2.in",immediateRender:false}},{ta-0.08:.3f});'
        f'tl.to("#scr",{{rotationY:0,duration:0.3,ease:"back.out(1.6)"}},{ta+0.08:.3f});')
    F.S("whoosh-short", ta, 0.3)
    if va["k"] == "drapeau":
        F.A(f'tl.set("#vq{n}i",{{filter:"none"}},{ta+0.08:.3f});tl.to("#vq{n}",{{opacity:1,duration:0.15}},{ta+0.08:.3f});tl.to("#vq{n}m",{{opacity:0,duration:0.1}},{ta:.3f});')
        F.A(f'tl.to("#vq{n}",{{scale:1.12,duration:0.25,yoyo:true,repeat:3}},{ta+0.4:.3f});')
        # le triangle vert entouré
        SCRC.append(f'<svg id="vt{n}" width="{2*SR}" height="{2*SR}" style="position:absolute;left:0;top:0;opacity:0"><path d="M{SR-260+6},{SR-175+6} L{SR-260+340},{SR-175+6} L{SR-260+6},{SR-175+226} Z" fill="none" stroke="#fff" stroke-width="10" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" id="vt{n}p"/></svg>')
        F.A(f'tl.set("#vt{n}",{{opacity:1}},{ta+0.3:.3f});tl.to("#vt{n}p",{{strokeDashoffset:0,duration:0.6,ease:"power2.out"}},{ta+0.3:.3f});')
        F.S("crayon-trace", ta + 0.3, 0.25)
        g.append(f"#vt{n}")
    else:
        SCRC.append(ecran_photo(f"va{n}", va["src"], va.get("pos", "50% 50%")))
        F.A(f'tl.set("#va{n}",{{opacity:1,clipPath:"circle(71% at 50% 50%)"}},{ta+0.08:.3f});')
        F.A(f'tl.fromTo("#va{n}i",{{scale:1.0}},{{scale:1.16,x:14,duration:6,ease:"none",immediateRender:false}},{ta+0.08:.3f});')
        g.append(f"#va{n}")
        if va.get("cap"):
            legende(f"ca{n}", va["cap"], ta + 0.5, VERT); g.append(f"#ca{n}")
        if va.get("an"):
            # année en palettes posée sur la photo
            bid = f"yr{n}"
            H.append(f'<div id="{bid}w" style="position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:9;opacity:0">'
                     f'{Film.palettes_html(bid, 4, SCX-250, SCY-90, w=112, h=170, fond_case="#021208", face="#0b4a26", texte=JAUNE)}</div>')
            # l'année tombe sur son mot dans les explications
            tyr = tex0 + 0.4 if tex0 else ta + 0.8
            F.A(f'tl.set("#{bid}w",{{opacity:1}},{tyr-0.05:.3f});')
            F.palettes(bid, va["an"], tyr)
            g.append(f"#{bid}w")
    # sorties des blocs de texte : chacun part juste avant le suivant
    for (b, t0), (_, t1) in zip(blocs, blocs[1:]):
        sortie(b, t1 - 0.3)
    for sel, ib in pre_vis:
        fade_out(sel, blocs[ib][1] - 0.3)
    if n == 4 and f"#cm{n}" in g:
        tsc = blocs[1][1]
        popin(f"#cm{n}", tsc, "pop", 0.3)
        F.A(f'tl.to("#cm{n}",{{scale:1.06,duration:0.25,yoyo:true,repeat:3}},{tsc+0.4:.3f});')
        fade_out(f"#cm{n}", blocs[2][1] - 0.3)
    REP.append(dict(n=n, q=round(tq0,2), joker=round(t50,2) if q.get("joker") else None, cd=round(tcds[0],2), sus=round(ts,2) if q.get("sus") else None, rev=round(trev,2), ex=round(tex0,2)))
    tend = W[CUR[0]-1]["fin"] + VO + 0.35
    RUN.append(dict(n=n, start=start, end=tend, last=blocs[-1][0], g=g))
    # l'intro arrive juste après la question 1
    if n == 1:
        CUR_INTRO = CUR[0]
        ti0, _, _ = bloc("in1", "Bienvenue dans le", 84, top=TXT_TOP - 20, fenetre=10)
        H.append(f'<div class="grp" id="inT" style="z-index:10;opacity:0">'
                 f'<div id="inQ" style="position:absolute;left:0;width:1080px;top:{TXT_TOP+50}px;text-align:center;font-size:190px;font-weight:800;color:{JAUNE};line-height:1;text-shadow:0 10px 0 rgba(0,0,0,.35)">QUIZ</div>'
                 f'<div id="inC" style="position:absolute;left:0;width:1080px;top:{TXT_TOP+230}px;text-align:center;font-size:150px;font-weight:800;line-height:1">'
                 f'<span style="color:{VERTV}">CON</span><span style="color:{JAUNE}">G</span><span style="color:#ff5148">O</span>&nbsp;!</div></div>')
        tq = cherche("quiz"); tcent = cherche("cent"); cherche("pour"); tcg = cherche("congo")
        SCRC.append(f'<div id="inN" style="position:absolute;left:0;top:{SR-130}px;width:{2*SR}px;text-align:center;font-size:220px;font-weight:800;color:#fff;line-height:1;opacity:0;white-space:nowrap">'
                    f'<span id="inNc">0</span><span style="font-size:120px;color:{OR}">%</span></div>')
        F.A(f'tl.set("#inT",{{opacity:1}},{tq-0.1:.3f});')
        for sel, tt in (("#inQ", tq), ("#inC", tcg)):
            F.A(f'tl.fromTo("{sel}",{{opacity:0,scale:1.8,filter:"blur(14px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.32,ease:"back.out(2)",immediateRender:false}},{tt-0.05:.3f});')
            F.A(f'tl.set("{sel}",{{filter:"none"}},{tt+0.3:.3f});'); F.S("impact-bass-1", tt, 0.26)
        F.A(f'tl.set("#inN",{{opacity:1}},{tcent-0.5:.3f});')
        F.compteur("inNc", tcent - 0.5, 0, 100, 0.9)
        F.impact_secousse("#cam", tcg + 0.2, 14)
        sortie("in1", tq - 0.1)
        # Six questions, quatre réponses, un seul joker : trois pupitres d'annonce
        tsix = cherche("six", 10); cherche("questions"); tqua = cherche("quatre"); cherche("réponses"); tun = cherche("un"); cherche("seul"); tjk = cherche("joker")
        F.A(f'tl.to("#inT",{{opacity:0,y:-80,filter:"blur(12px)",duration:0.28,ease:"power2.in"}},{tsix-0.35:.3f});')
        ann = [("6", "QUESTIONS", VERT, tsix), ("4", "RÉPONSES", JAUNE, tqua), ("1", "SEUL JOKER", ROUGE, tun)]
        for k, (a, b, c, tt) in enumerate(ann):
            H.append(f'<div class="pan" id="an{k}" style="top:{PY[k]}px"><div class="pf" id="an{k}f"></div><div class="pb" style="background:{c};color:{"#fff" if c != JAUNE else NUIT}">{a}</div><div class="pt">{b}</div><div class="ps" id="an{k}s"></div></div>')
            pupitre_on(f"#an{k}", tt)
        F.A(f'tl.to("#jkH",{{scale:1.6,duration:0.2,yoyo:true,repeat:3}},{tjk:.3f});'); F.S("joker", tjk, 0.3)
        fade_out("#inN", tsix - 0.2)
        tct, _, _ = bloc("in2", "*Compte tes points !", 120, top=TXT_TOP + 20)
        for k in range(NIV):
            F.A(f'tl.to("#jw{k}",{{scale:1.35,borderColor:"#fff",duration:0.14,yoyo:true,repeat:1}},{tct+0.2+k*0.07:.3f});')
        F.sons_en_rafale("click-soft", tct + 0.2, NIV, 0.07, 0.3, 0.15)
        F.A(f'tl.to("#an0,#an1,#an2",{{opacity:0,y:120,filter:"blur(10px)",duration:0.3,ease:"power2.in"}},{tct-0.3:.3f});')
        tder, _, _ = bloc("in3", "Et la *dernière… | même les *tontons vont transpirer !", 100, top=TXT_TOP + 10)
        SCRC.append(f'<div id="inE" style="position:absolute;left:0;top:0;width:{2*SR}px;height:{2*SR}px;opacity:0"><div class="emo" style="left:{SR-130}px;top:{SR-140}px;width:260px;font-size:250px">🥵</div></div>')
        popin("#inE", tder + 0.6, "pop", 0.25)
        F.A(f'tl.to("#inE",{{y:-16,duration:0.3,yoyo:true,repeat:5,ease:"sine.inOut"}},{tder+1.0:.3f});')
        sortie("in2", tder - 0.3)
        tend_i = W[CUR[0]-1]["fin"] + VO + 0.3
        RUN.append(dict(n="intro", start=ti0, end=tend_i, last="in3", g=["#inE", "#inN"]))

# ================================================================== FIN : score en podiums
tfin0, _, _ = bloc("f1", SCORE[0], 112, top=TXT_TOP + 10, fenetre=40)
SCRC.append(f'<div id="trophy" style="position:absolute;left:0;top:0;width:{2*SR}px;height:{2*SR}px;opacity:0"><div class="emo" style="left:{SR-140}px;top:{SR-150}px;width:280px;font-size:270px">🏆</div></div>')
popin("#trophy", tfin0 + 0.3, "sparkle", 0.25)
F.A(f'tl.to("#trophy",{{rotation:10,duration:0.3,yoyo:true,repeat:7,ease:"sine.inOut"}},{tfin0+0.7:.3f});')
PODX = [(80, 240, ROUGE, 2), (340, 240, JAUNE, 1), (600, 240, VERTV, 0)]
HAUT = [150, 230, 320]
pod = []
for k, (lab, txt, m0, m1) in enumerate(NIVEAUX):
    x, w, c, slot = PODX[2 - k]
    h = HAUT[2 - k]
    tk = cherche(m0, 14); tk2 = cherche(m1, 12)
    pid = f"pd{k}"
    H.append(f'<div id="{pid}" style="position:absolute;left:{x}px;top:{1620-h}px;width:{w}px;height:{h}px;border-radius:24px 24px 0 0;background:linear-gradient(180deg,{c},rgba(3,23,12,.9));'
             f'transform-origin:50% 100%;opacity:0;z-index:12;border:4px solid rgba(255,255,255,.35);border-bottom:none">'
             f'<div style="position:absolute;left:0;top:14px;width:100%;text-align:center;font-size:{66 if len(lab) < 6 else 48}px;font-weight:800;color:#fff;white-space:nowrap;text-shadow:0 4px 10px rgba(0,0,0,.5)">{lab}</div></div>'
             f'<div class="pill hid" id="{pid}t" style="left:{x+w//2}px;translate:-50% 0;top:{1620-h-80}px;font-size:{40 if len(txt) < 18 else 32}px;background:#fff;color:{NUIT};z-index:12">{txt}</div>')
    F.A(f'tl.fromTo("#{pid}",{{opacity:1,scaleY:0}},{{opacity:1,scaleY:1,duration:0.5,ease:"back.out(1.4)",immediateRender:false}},{tk-0.1:.3f});')
    F.S("whoosh-short", tk - 0.05, 0.25)
    popin(f"#{pid}t", tk2, "ding-vrai" if k == 0 else "pop", 0.25)
    if k == 0: t_crown = tk2
    pod += [f"#{pid}", f"#{pid}t"]
H.append(f'<div class="emo hid" id="crown" style="left:{600+120-70}px;top:{1620-HAUT[2]-215}px;width:140px;font-size:120px;z-index:13">👑</div>')
popin("#crown", t_crown + 0.2, "sparkle", 0.25)
pod.append("#crown")

# ================================================================== FIN : appel à l'action (photo de profil DANS l'écran rond)
tc0, _, _ = bloc("f2", CTA, 88, top=TXT_TOP + 80, fenetre=12)
sortie("f1", tc0 - 0.35)
F.A(f'tl.to("{",".join(pod)}",{{opacity:0,y:120,filter:"blur(10px)",duration:0.3,ease:"power2.in"}},{tc0-0.35:.3f});')
H.append(f'<div id="fC" class="pill" style="left:290px;top:{TXT_TOP+290}px;font-size:58px;background:#fff;color:{NUIT};opacity:0;z-index:12"><span style="{EMO}">💬</span> 5/6 · Pointe-Noire</div>')
popin("#fC", tc0 + 1.2, "pop", 0.3)
SCRC.append(f'<div class="ph" id="avP" style="left:0;top:0;width:{2*SR}px;height:{2*SR}px;opacity:0"><img src="{IMG}profil.jpg"></div>')
H.append(f'<div id="avN" style="position:absolute;left:0;width:1080px;top:{SCY+SR+40}px;text-align:center;font-size:58px;font-weight:800;color:#fff;opacity:0;z-index:12">@leraconteur242</div>')
H.append(f'<div id="avPlus" style="position:absolute;left:{SCX-55}px;top:{SCY+SR-70}px;width:110px;height:110px;border-radius:50%;background:{ROUGE};color:#fff;font-size:96px;font-weight:800;text-align:center;line-height:104px;opacity:0;border:6px solid #fff;z-index:12">+</div>'
         f'<div id="avOk" style="position:absolute;left:{SCX-55}px;top:{SCY+SR-70}px;width:110px;height:110px;border-radius:50%;background:{VERTV};color:#fff;font-size:80px;font-weight:800;text-align:center;line-height:104px;opacity:0;border:6px solid #fff;z-index:12">✓</div>')
ta0 = tc0 - 0.1
F.A(f'tl.to("#scr",{{rotationY:90,transformPerspective:900,duration:0.16,ease:"power2.in"}},{ta0-0.16:.3f});tl.set("#avP",{{opacity:1}},{ta0:.3f});tl.to("#scr",{{rotationY:0,duration:0.32,ease:"back.out(1.6)"}},{ta0:.3f});')
F.A(f'tl.fromTo("#scrR",{{rotation:0}},{{rotation:360,duration:{TOTAL-ta0:.2f},ease:"none",immediateRender:false}},{ta0:.3f});')
F.S("whoosh", ta0, 0.35)
popin("#avN", ta0 + 0.4, None); popin("#avPlus", ta0 + 0.5, "pop", 0.3)
ICON_SHARE = '<svg width="96" height="96" viewBox="0 0 24 24"><path d="M14 4l7 7-7 7v-4c-5 0-8.5 1.6-11 5 1-5 4-10 11-11V4z" fill="#fff"/></svg>'
ICON_SAVE = '<svg width="90" height="90" viewBox="0 0 24 24"><path id="svB" d="M6 3h12v18l-6-4-6 4z" fill="none" stroke="#fff" stroke-width="2.4" stroke-linejoin="round"/></svg>'
ICON_SUB = '<svg width="96" height="96" viewBox="0 0 24 24"><circle cx="10" cy="8" r="4" fill="#fff"/><path d="M2 21c0-4.4 3.6-7 8-7s8 2.6 8 7z" fill="#fff"/><path d="M19 7v6M16 10h6" stroke="#fff" stroke-width="2.4"/></svg>'
tS = cherche("abonne", 12); tP = cherche("partage", 8); tE = cherche("enregistre", 12)
BTN = [("cS", "S’abonner", ICON_SUB, ROUGE, 110, tS), ("cP", "Partager", ICON_SHARE, "#1d9bf0", 410, tP), ("cE", "Enregistrer", ICON_SAVE, "#d9a400", 710, tE)]
for k, (bid, lab, ico, colr, x, tt) in enumerate(BTN):
    H.append(f'<div id="{bid}" style="position:absolute;left:{x}px;top:1395px;width:260px;height:250px;opacity:0;z-index:12;text-align:center">'
             f'<div id="{bid}c" style="margin:0 auto;width:170px;height:170px;border-radius:50%;background:rgba(255,255,255,.14);border:5px solid rgba(255,255,255,.5);display:flex;align-items:center;justify-content:center">{ico}</div>'
             f'<div style="font-size:50px;font-weight:800;color:#fff;margin-top:10px;white-space:nowrap">{lab}</div></div>')
    popin(f"#{bid}", ta0 + 0.3 + k * 0.1, None)
H.append(f'<div class="emo hid" id="hand" style="left:0;top:0;width:150px;font-size:130px;z-index:15">👆🏾</div>')
F.A('tl.set("#hand",{x:540,y:1900},0);')
for bid, lab, ico, colr, x, tt in BTN:
    F.A(f'tl.to("#hand",{{opacity:1,x:{x+90},y:1500,duration:0.35,ease:"power3.out"}},{tt-0.4:.3f});')
    F.A(f'tl.to("#hand",{{scale:0.82,duration:0.08}},{tt-0.04:.3f});tl.to("#hand",{{scale:1,duration:0.2,ease:"back.out(3)"}},{tt+0.06:.3f});')
    F.A(f'tl.to("#{bid}c",{{backgroundColor:"{colr}",borderColor:"#fff",scale:1.15,duration:0.15}},{tt:.3f});tl.to("#{bid}c",{{scale:1,duration:0.3,ease:"back.out(3)"}},{tt+0.15:.3f});')
    F.S("click", tt, 0.4)
    for k in range(6):
        a = -math.pi / 2 + (k - 2.5) * 0.45; c = (VERTV, JAUNE, ROUGE)[k % 3]
        H.append(f'<div id="{bid}k{k}" style="position:absolute;left:{x+130-12}px;top:1450px;width:24px;height:24px;border-radius:50%;background:{c};opacity:0;z-index:13"></div>')
        F.A(f'tl.fromTo("#{bid}k{k}",{{opacity:1,x:0,y:0}},{{opacity:0,x:{math.cos(a)*170:.0f},y:{math.sin(a)*170:.0f},duration:0.6,ease:"power3.out",immediateRender:false}},{tt:.3f});')
F.A(f'tl.to("#avPlus",{{rotation:90,opacity:0,scale:0.4,duration:0.2}},{tS+0.05:.3f});')
F.A(f'tl.fromTo("#avOk",{{opacity:0,scale:0.4,rotation:-90}},{{opacity:1,scale:1,rotation:0,duration:0.3,ease:"back.out(2.5)",immediateRender:false}},{tS+0.15:.3f});'); F.S("ding-vrai", tS + 0.15, 0.3)
for k in range(3):
    H.append(f'<div id="shr{k}" style="position:absolute;left:500px;top:1440px;opacity:0;z-index:13">{ICON_SHARE}</div>')
    F.A(f'tl.fromTo("#shr{k}",{{opacity:1,x:0,y:0,scale:0.6}},{{opacity:0,x:{(k-1)*260},y:-420,scale:1.1,duration:0.9,ease:"power2.out",immediateRender:false}},{tP+0.1+k*0.08:.3f});')
F.S("whoosh-short", tP + 0.1, 0.3)
F.A(f'tl.to("#svB",{{attr:{{fill:"#fff"}},duration:0.15}},{tE:.3f});'); F.S("sparkle", tE + 0.1, 0.25)
tsuiv = cherche("prochain", 12)
H.append(f'<div id="fE" class="pill" style="left:0;width:auto;top:{TXT_TOP+290}px;left:540px;translate:-50% 0;font-size:56px;background:{JAUNE};color:{NUIT};opacity:0;z-index:12">Prochain quiz : {SUIVANT}&nbsp;!</div>')
F.A(f'tl.to("#hand",{{opacity:0,y:1900,duration:0.4,ease:"power2.in"}},{tsuiv-0.3:.3f});')
F.A(f'tl.to("#fC",{{opacity:0,y:-40,duration:0.2}},{tsuiv-0.25:.3f});')
popin("#fE", tsuiv, "pop", 0.3)
# signature : l'écran rond (avec la photo) monte et rétrécit
tsig = cherche("moi", 12)
sortie("f2", tsig - 0.45)
F.A(f'tl.to("#trophy",{{opacity:0,duration:0.2}},{tc0-0.3:.3f});')
F.A(f'tl.to(".jw",{{opacity:0,y:-40,duration:0.3}},{tsig-0.45:.3f});')
F.A(f'tl.to("#fE,#cS,#cP,#cE,#avN,#avOk",{{opacity:0,y:-60,filter:"blur(10px)",duration:0.3}},{tsig-0.45:.3f});')
F.A(f'tl.to("#scr,#scrR",{{y:-190,scale:0.62,transformOrigin:"50% 50%",duration:0.6,ease:"power3.inOut"}},{tsig-0.45:.3f});')
F.A(f'tl.to("#bulbs",{{y:-190,scale:0.62,transformOrigin:"{SCX}px {SCY}px",duration:0.6,ease:"power3.inOut"}},{tsig-0.45:.3f});')
cherche("le"); cherche("raconteur"); tsig2 = cherche("je"); cherche("ne"); cherche("fais"); cherche("que"); tsig3 = cherche("raconter")
H.append(f'<div class="grp" id="sig" style="z-index:14">'
         f'<div id="sg1" style="position:absolute;left:0;width:1080px;top:880px;text-align:center;font-size:96px;font-weight:700;color:#fff;opacity:0">Moi, le Raconteur,</div>'
         f'<div id="sg2" style="position:absolute;left:0;width:1080px;top:1010px;text-align:center;font-size:128px;font-weight:800;color:{JAUNE};line-height:1.05;opacity:0">je ne fais que<br>raconter&nbsp;!</div>'
         f'<div id="sg3" style="position:absolute;left:300px;top:1330px;width:480px;height:14px;border-radius:7px;background:linear-gradient(90deg,{VERT} 33%,{JAUNE} 33% 66%,{ROUGE} 66%);opacity:0"></div></div>')
F.A(f'tl.fromTo("#sg1",{{opacity:0,y:-60,filter:"blur(10px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.34,ease:"back.out(1.6)",immediateRender:false}},{tsig-0.05:.3f});')
F.A(f'tl.fromTo("#sg2",{{opacity:0,scale:1.6,filter:"blur(14px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.36,ease:"back.out(1.8)",immediateRender:false}},{tsig2-0.05:.3f});')
F.A(f'tl.set("#sg1,#sg2",{{filter:"none"}},{tsig2+0.4:.3f});')
F.A(f'tl.fromTo("#sg3",{{opacity:1,scaleX:0}},{{opacity:1,scaleX:1,duration:0.5,ease:"power3.out",immediateRender:false}},{tsig3:.3f});')
F.impact_secousse("#cam", tsig2 + 0.25, 12)
F.S("sparkle", tsig3 + 0.2, 0.3)
F.A(f'tl.fromTo("#sig",{{scale:1}},{{scale:1.06,duration:{TOTAL-tsig:.2f},ease:"none",immediateRender:false}},{tsig:.3f});')
F.A(f'tl.to("#bg",{{filter:"brightness(1.35)",duration:0.5}},{tsig2:.3f});')

# ================================================================== TRANSITIONS
NDQ = [0]
def disque(tt, couleur, cacher, montrer_hud=True):
    """Signature: the round screen swallows the whole set (disc x9), then gives it back (match cut on the screen)."""
    NDQ[0] += 1; d = f"dq{NDQ[0]}"
    H.append(f'<div id="{d}" style="position:absolute;left:{SCX-SR}px;top:{SCY-SR}px;width:{2*SR}px;height:{2*SR}px;border-radius:50%;background:{couleur};z-index:56;opacity:0;'
             f'box-shadow:0 0 0 30px rgba(255,255,255,.25)"></div>')
    F.A(f'tl.fromTo("#{d}",{{opacity:1,scale:1}},{{opacity:1,scale:9,duration:0.55,ease:"power3.in",immediateRender:false}},{tt:.3f});')
    F.A(f'tl.set("{cacher}",{{opacity:0}},{tt+0.56:.3f});')
    F.A(f'tl.to("#{d}",{{scale:1,duration:0.5,ease:"power3.out"}},{tt+0.6:.3f});')
    F.A(f'tl.to("#{d}",{{opacity:0,duration:0.18}},{tt+1.05:.3f});')
    F.S("whoosh", tt + 0.4, 0.45); F.S("impact-bass-2", tt + 0.58, 0.2)
def volets(tt, couleur, cacher):
    cls = F.volets(tt, couleur)
    F.A(f'tl.set("{cacher}",{{opacity:0}},{tt+1.4:.3f});')
    F.S("whoosh", tt + 0.5, 0.35)

seq = RUN    # q1, intro, q2..q6
types = ["disque:" + JAUNE, "volets:" + VERT, "disque:" + ROUGE, "volets:" + JAUNE, "disque:" + VERT, "volets:" + ROUGE]
for k in range(len(seq) - 1):
    a, b = seq[k], seq[k + 1]
    cacher = ",".join([f'#{a["last"]}'] + a["g"] + ([f'#q{a["n"]},#pp{a["n"]}'] if a["n"] != "intro" else []))
    ty = types[k % len(types)]
    if ty == "eclair":
        tt = b["start"] - 0.25
        F.eclair_blanc(tt)
        F.A(f'tl.set("{cacher}",{{opacity:0}},{tt:.3f});')
        F.A(f'tl.fromTo(".spot",{{opacity:0.4}},{{opacity:1,duration:0.3,immediateRender:false}},{tt:.3f});')
    elif ty.startswith("disque"):
        tt = b["start"] - 1.0
        disque(tt, ty.split(":")[1], cacher)
    else:
        tt = b["start"] - 1.5
        volets(tt, ty.split(":")[1], cacher)
    if isinstance(b["n"], int):
        rallume(b["start"] - 0.2)
# dernière question -> fin
last = seq[-1]
cacher = ",".join([f'#{last["last"]}'] + last["g"] + [f'#q{last["n"]},#pp{last["n"]}', "#hudQ", "#jkH", "#jkX"])
F.S("riser", tfin0 - 1.0, 0.3); F.eclair_blanc(tfin0 - 0.25)
F.A(f'tl.set("{cacher}",{{opacity:0}},{tfin0-0.25:.3f});')
F.A(f'tl.to("#scr > *",{{opacity:0,duration:0.2}},{tfin0-0.25:.3f});')

# ================================================================== MOUVEMENTS CONTINUS
F.camera("#cam", 0, TOTAL, 1.0, 1.05, 0.4)
F.A(f'tl.fromTo("#ledW",{{x:0}},{{x:1700,duration:2.4,ease:"sine.inOut",repeat:{int(TOTAL/2.4)},immediateRender:false}},0);')
for k in range(4):
    a = (20, 8, -8, -20)[k]
    F.A(f'tl.fromTo("#spot{k}",{{rotation:{a-12}}},{{rotation:{a+12},duration:{2.2+k*0.5:.1f},ease:"sine.inOut",yoyo:true,repeat:{int(TOTAL/(2.2+k*0.5))},immediateRender:false}},0);')
for k in range(5):
    F.A(f'tl.fromTo("#hz{k}",{{x:0,y:0}},{{x:{(-1)**k*70},y:{-50-k*12},duration:{3+k%3},ease:"sine.inOut",yoyo:true,repeat:{int(TOTAL/(3+k%3))},immediateRender:false}},0);')
F.A(f'tl.fromTo("#bE",{{opacity:1}},{{opacity:0.35,duration:0.28,ease:"steps(1)",yoyo:true,repeat:{int(TOTAL/0.28)},immediateRender:false}},0);')
F.A(f'tl.fromTo("#bO",{{opacity:0.35}},{{opacity:1,duration:0.28,ease:"steps(1)",yoyo:true,repeat:{int(TOTAL/0.28)},immediateRender:false}},0);')
F.A(f'tl.fromTo("#scrR",{{scale:1}},{{scale:1.03,duration:0.9,ease:"sine.inOut",yoyo:true,repeat:{2*int((tsig-1.5)/1.8)-1},immediateRender:false}},0);')
F.A(f'tl.fromTo("#sol",{{backgroundPositionX:0}},{{backgroundPositionX:-1200,duration:{TOTAL},ease:"none",immediateRender:false}},0);')
F.A(f'tl.fromTo("#hudT",{{scale:1}},{{scale:1.05,duration:1.2,ease:"sine.inOut",yoyo:true,repeat:{int(TOTAL/1.2)},immediateRender:false}},0);')

# entrée des mots : montent d'en bas, étirés, avec flou (différent du Vrai ou Faux qui tombe d'en haut)
for sel, tt in ENT:
    F.A(f'tl.fromTo("{sel}",{{opacity:0,y:56,scaleY:1.35,filter:"blur(10px)"}},{{opacity:1,y:0,scaleY:1,filter:"blur(0px)",duration:0.32,ease:"power3.out",immediateRender:false}},{tt-0.05:.3f});')
    F.A(f'tl.set("{sel}",{{filter:"none"}},{tt+0.3:.3f});')

H[SCR_CONTENT_AT:SCR_CONTENT_AT] = SCRC
H.append('</div></div>')
F.html("\n".join(H))
print(F.ecrire(HERE, polices=("Barlow+Condensed:wght@600;700;800",)), "TOTAL", TOTAL)
print("REPÈRES", *REP, f"intro {RUN[1]['start']:.2f}", f"score {tfin0:.2f}", f"cta {tc0:.2f}", f"main {tS:.2f}", f"signature {tsig2:.2f}", sep="\n  ")
if MANQUE:
    print("REPÈRES NON TROUVÉS (vérifier le texte contre mots.json) :", *MANQUE, sep="\n  ")
