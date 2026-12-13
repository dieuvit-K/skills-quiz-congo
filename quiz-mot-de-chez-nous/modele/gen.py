# « Le mot de chez nous » (Le Raconteur, mardi) · MODÈLE du skill quiz-mot-de-chez-nous (2026-12-12)
# 3 mots par épisode (lingala, kituba, français de Brazza). Pour chaque mot : le mot tapé en grand sur la page
# d'un grand dictionnaire, 3 sens A/B/C, compte à rebours sur une palette (split-flap) + mèche tricolore,
# réponse (rature rouge sur les faux, surligneur vert + tampon « C'EST ÇA ! »), puis la page tourne :
# « PAROLE D'ANCIEN » (vraie photo collée, phrase d'exemple tapée, traduction, source).
# CASTING : A frappe par mot (machine à écrire) + lettres tapées du mot vedette · B ligne qui file à gauche
#   · C page qui tourne (signature « une forme qui devient une autre »), livre qui se ferme / s'ouvre (couverture),
#   pages qui défilent (riffle, geste star unique), page arrachée vers la fin, éclair blanc (1)
#   · D palette split-flap 3-2-1 + mèche, palette du score · E le grand livre (objet central qui se transforme)
#   · F plateau vert nuit + lettres qui flottent + balayages de lumière tricolores · G rature, surligneur, tampon,
#   main 👆🏾 · H vert / jaune / rouge du Congo sur vert nuit, accent jaune.
# Le texte de la voix est dans SEG (une seule source) : `python3 gen.py --script` écrit audio/script.txt.
# Les temps viennent de audio/mots.json (Whisper) alignés automatiquement sur SEG (difflib) : les mots lingala /
# kituba mal transcrits par Whisper sont interpolés. Le rapport d'alignement s'affiche à chaque lancement.
import difflib, json, math, os, re, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
SK = os.path.expanduser("~/.claude/skills/video-plan-continu")
sys.path.insert(0, SK + "/scripts")
from gestes import Film

NUIT, NUIT2 = "#03170c", "#0a3a1f"
VERT, JAUNE, ROUGE, BLANC = "#009543", "#fcd116", "#dc241f", "#ffffff"
VERTV = "#1fc463"
ENCRE, PAPIER = "#2b1d12", "#f3e8cf"
IMG = "assets/img/"
EMO = "font-family:'Noto Color Emoji'"
SERIF = "font-family:'Noto Serif',serif"

# ================================================================== LE SPEECH (une seule source)
# Mots lingala / kituba : à faire enregistrer par Dieuvit (voir SKILL.md) puis insérer dans la voix.
SEG = [
    ("hook", "Lóbí ! Tu le dis tous les jours... et je te parie que tu ne sais pas ce qu'il veut dire !"),
    ("q1",   "Mot numéro un, en lingala. Lóbí, c'est quoi ? A : aujourd'hui. B : demain. C : hier et demain à la fois."),
    ("cd1",  "Trois, deux, un !"),
    ("a1",   "Réponse C ! Lóbí, c'est hier ET demain. C'est le verbe qui décide !"),
    ("ex1",  "Nakoyâ kotála yɔ̌ lóbí : je viendrai te voir demain."),
    ("titre", "Bienvenue dans Le mot de chez nous ! Trois mots, trois secondes chacun. Compte tes points !"),
    ("q2",   "Mot numéro deux, en kituba. Kudia ntangu. Mot à mot : manger le temps ! A : arriver en retard au repas. B : perdre son temps. C : manger très vite."),
    ("cd2",  "Trois, deux, un !"),
    ("a2",   "Réponse B ! Kudia ntangu, c'est prendre ou perdre son temps."),
    ("ex2",  "Et le bonus : kudia mfuka, manger la dette... c'est s'endetter !"),
    ("br",   "Tu es à combien sur deux ? Le dernier, même les tontons hésitent !"),
    ("q3",   "Mot numéro trois, le français de Brazza. Un ngembo, c'est qui ? A : un poisson du fleuve. B : celui qui regarde le match gratis, perché dans un arbre. C : un danseur sur échasses."),
    ("cd3",  "Trois, deux, un !"),
    ("a3",   "Réponse B ! Le ngembo, c'est d'abord la grande chauve-souris."),
    ("ex3",  "Et à Brazza, c'est le resquilleur accroché aux arbres autour du stade, en grappe, comme les chauves-souris !"),
    ("fin1", "Alors, ton score sur trois ? Dis-nous en commentaire comment on dit ça chez toi !"),
    ("fin2", "Abonne-toi ! Partage la vidéo à un ami ! Et enregistre-la. Mardi prochain, trois nouveaux mots."),
    ("sig",  "Moi, le Raconteur, je ne fais que raconter !"),
]
PONCT = {"!", "?", ":", ";", "...", "…"}
def mots_de(txt):
    out = []
    for m in txt.split():
        if m in PONCT and out: out[-1] += "&nbsp;" + m
        else: out.append(m)
    return out
SEGW = {k: mots_de(v) for k, v in SEG}

if "--script" in sys.argv:
    os.makedirs(os.path.join(HERE, "audio"), exist_ok=True)
    open(os.path.join(HERE, "audio", "script.txt"), "w", encoding="utf-8").write("\n\n".join(v for _, v in SEG) + "\n")
    print("audio/script.txt écrit"); sys.exit()

# ================================================================== ALIGNEMENT voix <-> SEG
def norm(s):
    s = s.replace("&nbsp;", " ").lower()
    s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9ɔɛ]", "", s)
VO = 0.25
W = json.load(open(os.path.join(HERE, "audio", "mots.json"), encoding="utf-8"))
W = [w for w in W if norm(w["mot"])]
FLAT = [(k, i, m) for k, _ in SEG for i, m in enumerate(SEGW[k])]
a, b = [norm(m) for _, _, m in FLAT], [norm(w["mot"]) for w in W]
deb, fin = [None] * len(FLAT), [None] * len(FLAT)
for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
    for j in range(blk.size):
        deb[blk.a + j], fin[blk.a + j] = W[blk.b + j]["debut"], W[blk.b + j]["fin"]
manq = [i for i, d in enumerate(deb) if d is None]
for i in manq:            # interpolation des mots non reconnus (lingala, kituba...)
    p = max([j for j in range(i) if deb[j] is not None and j not in manq] or [-1])
    n = min([j for j in range(i + 1, len(deb)) if deb[j] is not None and j not in manq] or [len(deb)])
    t0 = fin[p] if p >= 0 else 0.0
    t1 = deb[n] if n < len(deb) else t0 + 0.4 * (n - p)
    deb[i] = round(t0 + (t1 - t0) * (i - p) / (n - p), 3); fin[i] = deb[i] + 0.2
print(f"alignement : {len(FLAT) - len(manq)}/{len(FLAT)} mots reconnus ; interpolés : " + ", ".join(FLAT[i][2] for i in manq[:30]))
IDX = {}
for n, (k, i, _) in enumerate(FLAT): IDX[(k, i)] = n
def w(k, i=0):
    """temps (s) du i-ème mot du segment k (i négatif = depuis la fin)."""
    if i < 0: i += len(SEGW[k])
    return round(deb[IDX[(k, i)]] + VO, 3)
def wfin(k): return round(fin[IDX[(k, len(SEGW[k]) - 1)]] + VO, 3)
def wm(k, mot, occ=0):
    """temps du mot (début de mot, sans accents) dans le segment k."""
    c = 0
    for i, m in enumerate(SEGW[k]):
        if norm(m).startswith(norm(mot)):
            if c == occ: return w(k, i)
            c += 1
    raise KeyError(f"{mot} absent de {k}")

TOTAL = round(wfin("sig") + 2.6, 2)
F = Film(total=TOTAL, fond=NUIT, police="Barlow Condensed")

# ================================================================== CSS
PAPER_BG = ("url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='400' height='400'><filter id='p'>"
            "<feTurbulence type='fractalNoise' baseFrequency='0.04' numOctaves='4' seed='SEED'/><feColorMatrix values='0 0 0 0 0.45  0 0 0 0 0.33  0 0 0 0 0.18  0 0 0 0.20 0'/>"
            "</filter><rect width='100%' height='100%' filter='url(%23p)'/></svg>\"), linear-gradient(90deg, #d9c49c 0%, #f3e8cf 9%, #f6eedb 60%, #eadbb9 100%)")
CUIR = ("url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='c'>"
        "<feTurbulence type='fractalNoise' baseFrequency='0.6' numOctaves='3' seed='3'/><feColorMatrix values='0 0 0 0 0  0 0 0 0 0.1  0 0 0 0 0.04  0 0 0 0.35 0'/>"
        "</filter><rect width='100%' height='100%' filter='url(%23c)'/></svg>\"), radial-gradient(ellipse at 40% 35%, #0f6a35 0%, #07391c 70%, #04240f 100%)")
css = [f"""
  @font-face {{ font-family:'Noto Color Emoji'; src:url('assets/fonts/NotoColorEmoji.ttf') format('truetype'); }}
  .ln {{ position:absolute; left:80px; width:920px; font-weight:800; line-height:1.0; white-space:nowrap; color:{BLANC};
         text-shadow:0 6px 24px rgba(0,0,0,.55); z-index:20; }}
  .ln .m {{ display:inline-block; margin-right:.22em; opacity:0; }}
  .ac {{ color:{JAUNE}; }}
  .grp {{ position:absolute; left:0; top:0; width:1080px; height:1920px; }}
  .emo {{ {EMO}; position:absolute; line-height:1; text-align:center; }}
  .pill {{ position:absolute; white-space:nowrap; font-weight:800; border-radius:60px; padding:10px 34px; }}
  .page {{ position:absolute; left:0; top:0; width:900px; height:1000px; border-radius:6px 22px 22px 6px; overflow:hidden;
           transform-origin:0% 50%; backface-visibility:hidden; -webkit-backface-visibility:hidden;
           box-shadow: inset 26px 0 40px -20px rgba(60,35,10,.55), 0 30px 60px rgba(0,0,0,.45); color:{ENCRE}; }}
  .page .ombre {{ position:absolute; inset:0; background:linear-gradient(90deg, rgba(0,0,0,.0), rgba(0,0,0,.35)); opacity:0; pointer-events:none; }}
  .vedette {{ position:absolute; left:60px; top:110px; {SERIF}; font-weight:900; line-height:1; color:{ENCRE}; white-space:nowrap; }}
  .vedette .l {{ display:inline-block; opacity:0; }}
  .opt {{ position:absolute; left:50px; width:800px; height:118px; display:flex; align-items:center; gap:26px; opacity:0; }}
  .opt .let {{ flex:none; width:96px; height:96px; border-radius:50%; color:#fff; font-weight:800; font-size:62px; text-align:center; line-height:96px; }}
  .opt .txt {{ font-weight:700; font-size:56px; color:{ENCRE}; white-space:nowrap; position:relative; }}
  .rat {{ position:absolute; left:-10px; top:50%; height:12px; width:calc(100% + 20px); background:{ROUGE}; border-radius:6px; transform:scaleX(0); transform-origin:0 50%; }}
  .surl {{ position:absolute; left:120px; width:720px; height:104px; border-radius:16px; background:rgba(252,209,22,.55); transform:scaleX(0); transform-origin:0 50%; }}
  .dechire {{ clip-path:polygon(0% 3%,6% 0%,14% 2%,22% 0%,31% 3%,40% 1%,49% 3%,58% 0%,67% 2%,76% 0%,85% 3%,93% 1%,100% 3%,99% 30%,100% 62%,98% 97%,90% 100%,81% 97%,72% 100%,63% 98%,54% 100%,45% 97%,36% 100%,27% 98%,18% 100%,9% 97%,1% 100%,0% 66%,1% 34%); }}
  .ph {{ position:absolute; overflow:hidden; }}
  .ph img {{ position:absolute; left:0; top:0; width:100%; height:100%; object-fit:cover; }}
"""]
def page_css(pid, seed, cuir=False):
    css.append(f"  #{pid} {{ background:{CUIR if cuir else PAPER_BG.replace('SEED', str(seed))}; }}")

H = []
# ================================================================== PLATEAU (dans la caméra)
H.append('<div id="cam" style="position:absolute;inset:0;transform-origin:540px 960px">')
H.append('<div id="push" style="position:absolute;inset:0;transform-origin:540px 1000px">')
H.append(f'<div id="bg" style="position:absolute;inset:-60px;background:radial-gradient(ellipse at 50% 45%, #0e5530 0%, {NUIT2} 42%, {NUIT} 80%)"></div>')
# balayages de lumière tricolores (horizontaux, différents des projecteurs de Vrai ou Faux)
for k, (y, col) in enumerate(((330, "31,196,99"), (980, "252,209,22"), (1540, "220,36,31"))):
    H.append(f'<div id="bal{k}" style="position:absolute;left:-1200px;top:{y-160}px;width:1100px;height:320px;'
             f'background:radial-gradient(ellipse at 50% 50%, rgba({col},.30), transparent 70%);filter:blur(8px);mix-blend-mode:screen;z-index:2"></div>')
# lettres qui flottent (alphabet des langues de chez nous)
LET = ["á", "ɛ", "ɔ", "ŋ", "ì", "mb", "nz", "ɔ́", "ng", "é", "kw", "ó", "ɛ́", "nt"]
for k, l in enumerate(LET):
    x = 60 + (k * 137) % 980; y = 200 + (k * 311) % 1500; s = 60 + (k * 37) % 90
    c = (VERTV, JAUNE, "#ff6b5f")[k % 3]
    H.append(f'<div id="fl{k}" style="position:absolute;left:{x}px;top:{y}px;{SERIF};font-weight:900;font-size:{s}px;color:{c};opacity:.13;z-index:2">{l}</div>')
# HUD : titre + marque-pages des 3 mots
H.append(f'<div id="hudT" class="pill" style="left:70px;top:150px;font-size:42px;color:#fff;border:4px solid {JAUNE};background:rgba(3,23,12,.7);z-index:30">'
         f'LE MOT <span style="color:{JAUNE}">DE CHEZ</span> <span style="color:{VERTV}">NOUS</span></div>')
for k, c in enumerate((VERT, JAUNE, ROUGE)):
    H.append(f'<div id="tab{k}" style="position:absolute;left:{640+k*95}px;top:120px;width:76px;height:120px;background:{c};z-index:30;'
             f'clip-path:polygon(0 0,100% 0,100% 100%,50% 80%,0 100%);opacity:.35;color:{NUIT if k==1 else "#fff"};font-weight:800;font-size:46px;text-align:center;line-height:84px">{k+1}</div>')

# ================================================================== TEXTE DE L'ANIMATEUR (mots sur la voix)
ENT = []
def wrap(words, size, maxw=900):
    lines, cur, wd = [], [], 0
    for x in words:
        if x[0] == "|":
            if cur: lines.append(cur)
            cur, wd = [], 0; continue
        cw = (len(re.sub(r"&nbsp;", " ", x[0])) * 0.43 + 0.22) * size
        if cur and wd + cw > maxw: lines.append(cur); cur, wd = [], 0
        cur.append(x); wd += cw
    if cur: lines.append(cur)
    return lines
def bloc(bid, k, rng=None, size=100, top=290, acc=(), z=20, couleur=None):
    """Ligne(s) de l'animateur : mots du segment k (plage rng), chacun tapé sur sa voix."""
    i0, i1 = rng or (0, len(SEGW[k]))
    words = [(SEGW[k][i], w(k, i), norm(SEGW[k][i]) in acc) for i in range(i0, i1)]
    lines = wrap(words, size)
    out = [f'<div class="grp" id="{bid}" style="z-index:{z}">']
    for li, ln in enumerate(lines):
        sp = []
        for j, (txt, tt, ac) in enumerate(ln):
            wid = f"{bid}l{li}w{j}"
            sp.append(f'<span class="m{" ac" if ac else ""}" id="{wid}">{txt}</span>')
            ENT.append((f"#{wid}", tt, len(norm(txt))))
        st = f"color:{couleur};" if couleur else ""
        out.append(f'<div class="ln" style="top:{top + li*size*1.08:.0f}px;font-size:{size}px;{st}">{"".join(sp)}</div>')
    out.append('</div>')
    H.append("".join(out))
def sortie(bid, tt):   # ligne qui file à gauche (bloc papier)
    F.A(f'tl.to("#{bid}",{{x:-160,rotation:-3,opacity:0,filter:"blur(6px)",duration:0.26,ease:"power2.in"}},{tt-0.26:.3f});')

def popin(sel, tt, son="pop", vol=0.22, y=40):
    F.A(f'tl.fromTo("{sel}",{{opacity:0,scale:0.4,y:{y},filter:"blur(10px)"}},{{opacity:1,scale:1,y:0,filter:"blur(0px)",duration:0.34,ease:"back.out(2)",immediateRender:false}},{tt:.3f});')
    F.A(f'tl.set("{sel}",{{filter:"none"}},{tt+0.35:.3f});')
    if son: F.S(son, tt, vol)
def fade_out(sel, tt):
    F.A(f'tl.to("{sel}",{{opacity:0,scale:0.92,filter:"blur(10px)",duration:0.3}},{tt:.3f});')
def graphemes(s):
    out = []
    for c in s:
        if out and unicodedata.combining(c): out[-1] += c
        else: out.append(c)
    return out

# ================================================================== LE GRAND LIVRE
BX, BY = 90, 600          # coin haut gauche de la page (la reliure est à gauche)
H.append(f'<div id="book" style="position:absolute;left:{BX}px;top:{BY}px;width:900px;height:1000px;perspective:2400px;z-index:10">')
# tranche du livre (épaisseur des pages) + couverture en dessous
H.append('<div id="tranche" style="position:absolute;left:-14px;top:14px;width:930px;height:1012px;border-radius:8px 26px 26px 8px"></div>')
css.append(f"  #tranche {{ background:{CUIR}; }}")
for k in range(5):
    H.append(f'<div style="position:absolute;left:{2+k}px;top:{4+k*2}px;width:{904-k*2}px;height:{1000}px;border-radius:6px 22px 22px 6px;background:#e3d3b0;box-shadow:0 1px 0 #b79f72"></div>')
# signet tricolore qui pend du haut
H.append(f'<div id="signet" style="position:absolute;left:760px;top:-40px;width:54px;height:170px;z-index:90;background:linear-gradient(90deg,{VERT} 33%,{JAUNE} 33% 66%,{ROUGE} 66%);clip-path:polygon(0 0,100% 0,100% 100%,50% 86%,0 100%);box-shadow:0 6px 12px rgba(0,0,0,.4)"></div>')

ITEMS = [
    dict(n=1, lang="LINGALA", col=VERT, mot="LÓBÍ", taille=210, pron="[lo˥.bi˥] · adverbe", seg_mot=("hook", 0),
         qseg="q1", lettres=("A", "B", "C"), opts=["aujourd’hui", "demain", "hier ET demain"], bon=2,
         cd="cd1", rep="a1", ex="ex1", photo=("fleuve-soir.jpg", "50% 60%", "Le fleuve au crépuscule, Brazzaville"),
         ex_ln="Nakoyâ kotála yɔ̌ lóbí.", ex_fr="Je viendrai te voir demain.",
         ex_ln2="Nayáká kotála yɔ̌ lóbí.", ex_fr2="Je suis venu te voir hier.",
         src="Dictionnaire français-lingala-sango (OIF, 2013) · Wiktionnaire « lóbí »"),
    dict(n=2, lang="KITUBA", col=JAUNE, mot="KUDIA|NTANGU", taille=128, pron="mot à mot : « manger le temps »", seg_mot=("q2", "kudia"),
         qseg="q2", lettres=("A", "B", "C"), opts=["arriver en retard au repas", "perdre son temps", "manger très vite"], bon=1,
         cd="cd2", rep="a2", ex="ex2", photo=("marche-tota.jpg", "50% 55%", "Marché Total, Brazzaville"),
         ex_ln="kudia mfuka", ex_fr="« manger la dette » = s’endetter",
         src="Swift & Zola, Kituba Basic Course (FSI, 1963), lexique"),
    dict(n=3, lang="FRANÇAIS DE BRAZZA", col=ROUGE, mot="NGEMBO", taille=150, pron="[ŋgembo] · nom masculin", seg_mot=("q3", "ngembo"),
         qseg="q3", lettres=("A", "B", "C"), opts=["un poisson du fleuve", "le resquilleur perché dans l’arbre", "un danseur sur échasses"], bon=1,
         cd="cd3", rep="a3", ex="ex3", photo=("roussettes.jpg", "50% 40%", "Roussettes paillées (Eidolon helvum)"), photo2=("stade.png", "50% 50%", "Stade Massamba-Débat, Brazzaville"),
         ex_ln="« Les ngembos s’agglutinent sur les arbres autour des stades pour voir gratuitement les matchs. »", ex_fr="",
         src="BDLP Congo-Brazzaville (Queffélec, Massoumou), fiche « ngembo »"),
]
# ordre des pages (du dessus vers le dessous) : z décroissant
ORDRE = ["p1r", "p1v", "p2r", "p2v", "rf1", "rf2", "rf3", "rf4", "p3r", "p3v"]
Z = {pid: 80 - k for k, pid in enumerate(ORDRE)}
Z["couv"] = 88

CDH = []
def recto(it):
    n, pid = it["n"], f"p{it['n']}r"
    page_css(pid, 3 + n * 7)
    lg = f'<div class="pill" style="left:50px;top:34px;font-size:38px;background:{it["col"]};color:{NUIT if it["col"]==JAUNE else "#fff"};padding:6px 26px">{it["lang"]}</div>'
    nl = it["mot"].count("|") + 1
    lets = "".join(("<br>" if g == "|" else f'<span class="l" id="{pid}L{k}">{g if g != " " else "&nbsp;"}</span>') for k, g in enumerate(graphemes(it["mot"])))
    vd = f'<div class="vedette" id="{pid}V" style="font-size:{it["taille"]}px">{lets}<span id="{pid}car" style="display:inline-block;width:10px;height:{int(it["taille"]*0.8)}px;background:{ROUGE};margin-left:8px;opacity:0"></span></div>'
    pr = f'<div id="{pid}P" style="position:absolute;left:62px;top:{110+it["taille"]*nl+20}px;font-size:44px;font-style:italic;{SERIF};color:#6b5338;opacity:0">{it["pron"]}</div>'
    # palette du compte à rebours : grande, hors de la page, dans la zone du texte (vide pendant le chrono)
    CDH.append(f'<div id="{pid}cd" style="position:absolute;left:390px;top:300px;width:300px;height:280px;opacity:0;z-index:40">' + "".join(
        f'<div id="{pid}cw{d}" style="position:absolute;left:0;top:0;opacity:0">' + Film.palettes_html(f"{pid}cd{d}", 1, 0, 0, w=300, h=280, fond_case="#021208", face="#0b4a26", texte=JAUNE) + "</div>"
        for d in "321") + "</div>")
    fl = f'<div id="{pid}W" style="position:absolute;left:0;width:900px;top:200px;text-align:center;{SERIF};font-weight:900;font-size:520px;color:rgba(43,29,18,.10)">?</div>'
    opts = ""
    for k, (l, txt) in enumerate(zip(it["lettres"], it["opts"])):
        top = 460 + k * 140
        opts += (f'<div class="surl" id="{pid}S{k}" style="top:{top+7}px"></div>'
                 f'<div class="opt" id="{pid}O{k}" style="top:{top}px"><div class="let" style="background:{(VERT, "#c9a000", ROUGE)[k]}">{l}</div>'
                 f'<div class="txt" style="font-size:{56 if len(txt) < 24 else 48}px">{txt}<div class="rat" id="{pid}R{k}"></div></div></div>')
    meche = (f'<div id="{pid}M" style="position:absolute;left:60px;top:900px;width:780px;height:22px;border-radius:11px;opacity:0;'
             f'background:linear-gradient(90deg,{VERT} 33%,{JAUNE} 33% 66%,{ROUGE} 66%);transform-origin:0 50%"></div>'
             f'<div id="{pid}Mf" style="position:absolute;left:822px;top:890px;width:42px;height:42px;border-radius:50%;opacity:0;'
             f'background:radial-gradient(circle,#fff 0%,{JAUNE} 40%,rgba(252,209,22,0) 70%)"></div>')
    tampon = (f'<div id="{pid}T" style="position:absolute;left:430px;top:{460+it["bon"]*140-70}px;width:380px;height:150px;border:10px solid {VERT};border-radius:22px;'
              f'color:{VERT};font-weight:800;font-size:76px;text-align:center;line-height:132px;transform:rotate(-8deg);opacity:0;mix-blend-mode:multiply">C’EST ÇA&nbsp;!</div>')
    num = f'<div style="position:absolute;right:40px;bottom:26px;font-size:30px;{SERIF};font-style:italic;color:#8a7356">— {n} —</div>'
    H.append(f'<div class="page" id="{pid}" style="z-index:{Z[pid]}">{lg}{vd}{pr}{fl}{opts}{meche}{tampon}{num}<div class="ombre" id="{pid}sh"></div></div>')

def verso(it):
    n, pid = it["n"], f"p{it['n']}v"
    page_css(pid, 11 + n * 5)
    rub = (f'<div id="{pid}rb" style="position:absolute;left:-10px;top:40px;width:640px;height:96px;background:{ROUGE};color:#fff;font-weight:800;font-size:56px;'
           f'line-height:96px;padding-left:60px;clip-path:polygon(0 0,100% 0,93% 50%,100% 100%,0 100%);letter-spacing:.04em">PAROLE D’ANCIEN <span style="{EMO}">👴🏾</span></div>')
    ph, pos, leg = it["photo"]
    phs = (f'<div class="ph dechire" id="{pid}ph" style="left:40px;top:170px;width:820px;height:430px;opacity:0;box-shadow:0 10px 20px rgba(0,0,0,.3)">'
           f'<img id="{pid}phi" src="{IMG}{ph}" style="object-position:{pos}">'
           + (f'<img id="{pid}ph2" src="{IMG}{it["photo2"][0]}" style="object-position:{it["photo2"][1]};opacity:0">' if it.get("photo2") else "") +
           f'</div><div class="pill" id="{pid}lg" style="left:70px;top:560px;font-size:30px;background:rgba(3,23,12,.85);color:#fff;opacity:0;padding:6px 20px">{leg}</div>')
    if it.get("photo2"):
        phs += f'<div class="pill" id="{pid}lg2" style="left:70px;top:560px;font-size:30px;background:{ROUGE};color:#fff;opacity:0;padding:6px 20px">{it["photo2"][2]}</div>'
    sz = 58 if len(it["ex_ln"]) < 34 else 40
    exl = f'<div id="{pid}E" style="position:absolute;left:60px;top:640px;width:780px;{SERIF};font-style:italic;font-weight:700;font-size:{sz}px;line-height:1.2;color:{ENCRE};white-space:normal">' + \
          " ".join(f'<span class="xw" id="{pid}E{k}" style="display:inline-block;opacity:0">{x}</span>' for k, x in enumerate(it["ex_ln"].split())) + "</div>"
    exf = f'<div id="{pid}F" style="position:absolute;left:60px;top:{760 if sz>50 else 790}px;width:800px;font-weight:700;font-size:50px;color:#0b6b34;opacity:0">{it["ex_fr"]}</div>'
    ex2 = ""
    if it.get("ex_ln2"):
        ex2 = (f'<div id="{pid}E2" style="position:absolute;left:60px;top:835px;{SERIF};font-style:italic;font-weight:700;font-size:42px;line-height:1.15;color:#6b5338;opacity:0">{it["ex_ln2"]}'
               f'<br><span style="font-family:Barlow Condensed;font-style:normal;color:#0b6b34">{it["ex_fr2"]}</span></div>')
    src = f'<div style="position:absolute;left:60px;bottom:30px;width:780px;font-size:26px;color:#8a7356;font-style:italic">Source : {it["src"]}</div>'
    H.append(f'<div class="page" id="{pid}" style="z-index:{Z[pid]}">{rub}{phs}{exl}{exf}{ex2}{src}<div class="ombre" id="{pid}sh"></div></div>')

for it in ITEMS:
    recto(it); verso(it)
# pages blanches du « riffle » (défilement de pages avant le mot 3)
for k in range(1, 5):
    page_css(f"rf{k}", 40 + k)
    H.append(f'<div class="page" id="rf{k}" style="z-index:{Z[f"rf{k}"]}"><div style="position:absolute;left:60px;top:{120+k*60}px;width:{560-k*40}px;height:18px;background:#d8c7a3;border-radius:9px"></div>'
             f'<div style="position:absolute;left:60px;top:{170+k*60}px;width:{700-k*50}px;height:18px;background:#d8c7a3;border-radius:9px"></div></div>')
# couverture (le livre se ferme pour le titre puis se rouvre)
page_css("couv", 0, cuir=True)
H.append(f'<div class="page" id="couv" style="z-index:{Z["couv"]};border:6px solid #c9a227;color:{JAUNE}">'
         f'<div style="position:absolute;left:60px;top:60px;right:60px;bottom:60px;border:4px solid rgba(252,209,22,.6);border-radius:14px"></div>'
         f'<div id="cvT" style="position:absolute;left:0;width:900px;top:250px;text-align:center;{SERIF};font-weight:900;font-size:120px;line-height:1.05;color:{JAUNE};text-shadow:0 4px 0 #6b5200">LE MOT<br>DE CHEZ<br>NOUS</div>'
         f'<div style="position:absolute;left:300px;top:720px;width:300px;height:14px;border-radius:7px;background:linear-gradient(90deg,{VERT} 33%,{JAUNE} 33% 66%,{ROUGE} 66%)"></div>'
         f'<div style="position:absolute;left:0;width:900px;top:770px;text-align:center;font-size:44px;font-weight:700;color:#e9d9a0">lingala · kituba · Brazza</div>'
         f'<div id="cvR" style="position:absolute;left:-200px;top:0;width:160px;height:1000px;background:linear-gradient(90deg,transparent,rgba(255,255,255,.35),transparent);transform:skewX(-15deg)"></div></div>')
H.append('</div>')   # fin #book
H.extend(CDH)

# ================================================================== ANIMATIONS DU LIVRE
def tourne(pid, tt, d=0.75, sens=-180):
    """La page tourne autour de la reliure (0 -> -180°) : signature « une forme qui devient une autre »."""
    F.A(f'tl.fromTo("#{pid}",{{rotationY:0}},{{rotationY:{sens},duration:{d},ease:"power2.inOut",immediateRender:false}},{tt:.3f});')
    F.A(f'tl.fromTo("#{pid}sh",{{opacity:0}},{{opacity:1,duration:{d/2:.2f},ease:"power1.in",immediateRender:false}},{tt:.3f});')
    F.A(f'tl.set("#{pid}",{{opacity:0}},{tt+d:.3f});')
    F.S("page-tourne", tt + 0.05, 0.45)

def tape_vedette(it, t0, duree=0.45):
    pid = f"p{it['n']}r"; L = [g for g in graphemes(it["mot"])]; n = len(L)
    F.A(f'tl.set("#{pid}car",{{opacity:1}},{t0-0.05:.3f});')
    if t0 > 2.6:
        F.A(f'tl.fromTo("#{pid}W",{{rotation:-8,scale:0.9}},{{rotation:8,scale:1.05,duration:0.6,ease:"sine.inOut",yoyo:true,repeat:3,immediateRender:false}},{t0-2.5:.3f});')
    F.A(f'tl.to("#{pid}W",{{opacity:0,scale:1.6,filter:"blur(10px)",duration:0.25}},{max(0.0,t0-0.1):.3f});')
    for k in range(n):
        if L[k] == "|": continue
        tk = t0 + duree * k / max(1, n - 1)
        F.A(f'tl.fromTo("#{pid}L{k}",{{opacity:0,y:-30,scale:1.4}},{{opacity:1,y:0,scale:1,duration:0.12,ease:"power3.out",immediateRender:false}},{tk:.3f});')
    F.A(f'tl.to("#{pid}car",{{opacity:0,duration:0.1,repeat:5,yoyo:true}},{t0+duree:.3f});tl.set("#{pid}car",{{opacity:0}},{t0+duree+1.1:.3f});')
    F.sons_en_rafale("typing", t0, 1, 0.1, 0.35, 0.35)
    F.A(f'tl.fromTo("#{pid}V",{{scale:1}},{{scale:1.04,duration:0.18,yoyo:true,repeat:1,transformOrigin:"0% 50%",immediateRender:false}},{t0+duree+0.05:.3f});')
    F.S("tampon-livre", t0 + duree + 0.05, 0.35)

def question(it):
    pid = f"p{it['n']}r"; q = it["qseg"]
    k0, kmot = it["seg_mot"]
    tmot = w(k0, kmot) if isinstance(kmot, int) else wm(k0, kmot)
    tape_vedette(it, max(0.0, tmot - 0.2))
    popin(f"#{pid}P", tmot + 0.55, None)
    for k, l in enumerate(it["lettres"]):
        tl_ = w(q, [i for i, m in enumerate(SEGW[q]) if m.startswith(l + "&nbsp;:")][0])
        F.A(f'tl.fromTo("#{pid}O{k}",{{opacity:0,x:220,filter:"blur(12px)"}},{{opacity:1,x:0,filter:"blur(0px)",duration:0.34,ease:"power3.out",immediateRender:false}},{tl_-0.05:.3f});')
        F.A(f'tl.set("#{pid}O{k}",{{filter:"none"}},{tl_+0.32:.3f});')
        F.S("whoosh-short", tl_, 0.2)
    # compte à rebours : palette split-flap 3-2-1 + mèche tricolore qui brûle
    c = it["cd"]; t3, t2, t1 = w(c, 0), w(c, 1), w(c, 2); ta = w(it["rep"], 0)
    F.A(f'tl.set("#{pid}cd",{{opacity:0}},0);tl.fromTo("#{pid}cd",{{opacity:0,scale:0.5}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(2)",immediateRender:false}},{t3-0.35:.3f});')
    prev = None
    for d, td in (("3", t3), ("2", t2), ("1", t1)):
        F.A(f'tl.set("#{pid}cw{d}",{{opacity:1}},{td-0.36:.3f});')
        if prev: F.A(f'tl.set("#{pid}cw{prev}",{{opacity:0}},{td-0.36:.3f});')
        prev = d
        F.palettes(f"{pid}cd{d}", d, td - 0.36, alphabet="0123")
        F.S("tic-bois", td, 0.45)
        F.A(f'tl.fromTo("#{pid}cd",{{scale:1.12}},{{scale:1,duration:0.25,ease:"back.out(3)",immediateRender:false}},{td:.3f});')
    F.A(f'tl.fromTo("#{pid}M",{{opacity:1,scaleX:1}},{{opacity:1,scaleX:0,duration:{ta-t3:.2f},ease:"none",immediateRender:false}},{t3:.3f});')
    F.A(f'tl.fromTo("#{pid}Mf",{{opacity:1,x:0}},{{opacity:1,x:-780,duration:{ta-t3:.2f},ease:"none",immediateRender:false}},{t3:.3f});')
    F.A(f'tl.to("#{pid}Mf",{{scale:1.5,duration:0.12,yoyo:true,repeat:{int((ta-t3)/0.24)}}},{t3:.3f});')
    F.A(f'tl.set("#{pid}Mf",{{opacity:0}},{ta:.3f});')
    F.A(f'tl.to("#{pid}cd",{{opacity:0,scale:0.6,filter:"blur(8px)",duration:0.2}},{ta-0.05:.3f});')
    # réponse : rature sur les faux, surligneur + tampon sur le bon
    for k in range(3):
        if k == it["bon"]: continue
        F.A(f'tl.to("#{pid}R{k}",{{scaleX:1,duration:0.22,ease:"power2.out"}},{ta+0.05+0.12*k:.3f});')
        F.A(f'tl.to("#{pid}O{k}",{{opacity:0.35,duration:0.25}},{ta+0.2:.3f});')
        F.S("rature", ta + 0.05 + 0.12 * k, 0.25)
    b = it["bon"]
    F.A(f'tl.to("#{pid}S{b}",{{scaleX:1,duration:0.32,ease:"power2.out"}},{ta+0.1:.3f});')
    F.A(f'tl.fromTo("#{pid}T",{{opacity:0,scale:2.0,rotation:-16}},{{opacity:1,scale:1,rotation:-8,duration:0.16,ease:"power2.in",immediateRender:false}},{ta+0.25:.3f});')
    F.S("tampon-livre", ta + 0.41, 0.6); F.S("bonne-reponse", ta + 0.1, 0.4)
    F.A(f'tl.fromTo("#book",{{x:0}},{{x:-9,duration:0.05,yoyo:true,repeat:3,ease:"none",immediateRender:false}},{ta+0.41:.3f});')
    F.pousse_camera("#push", ta + 0.4, 0.03)
    # éclaboussures d'encre tricolores autour du tampon
    cy = BY + 460 + b * 140 + 10
    for k in range(8):
        a_ = k / 8 * 2 * math.pi; c_ = (VERTV, JAUNE, ROUGE)[k % 3]
        H.append(f'<div id="{pid}z{k}" style="position:absolute;left:{BX+620-12}px;top:{cy-12}px;width:24px;height:24px;border-radius:50%;background:{c_};opacity:0;z-index:95"></div>')
        F.A(f'tl.fromTo("#{pid}z{k}",{{opacity:1,x:0,y:0,scale:1}},{{opacity:0,x:{math.cos(a_)*300:.0f},y:{math.sin(a_)*200:.0f},scale:0.3,duration:0.7,ease:"power3.out",immediateRender:false}},{ta+0.41:.3f});')
    # marque-page actif dans le HUD
    F.A(f'tl.to("#tab{it["n"]-1}",{{opacity:1,y:24,duration:0.3,ease:"back.out(2)"}},{w(q,0):.3f});')

def explication(it, t_tour):
    """La page tourne vers « Parole d'ancien » : photo collée, phrase tapée mot par mot, traduction."""
    pid = f"p{it['n']}v"; e = it["ex"]
    tourne(f"p{it['n']}r", t_tour)
    F.A(f'tl.fromTo("#{pid}rb",{{x:-700}},{{x:0,duration:0.4,ease:"power3.out",immediateRender:false}},{t_tour+0.5:.3f});')
    F.A(f'tl.fromTo("#{pid}ph",{{opacity:0,rotation:-6,scale:1.3,filter:"blur(10px)"}},{{opacity:1,rotation:-1.5,scale:1,filter:"blur(0px)",duration:0.45,ease:"back.out(1.6)",immediateRender:false}},{t_tour+0.6:.3f});')
    F.A(f'tl.set("#{pid}ph",{{filter:"none"}},{t_tour+1.1:.3f});')
    F.A(f'tl.fromTo("#{pid}phi",{{scale:1.0}},{{scale:1.14,x:-24,duration:5,ease:"none",immediateRender:false}},{t_tour+0.6:.3f});')
    F.S("papier-glisse", t_tour + 0.6, 0.3)
    popin(f"#{pid}lg", t_tour + 0.9, None)
    return pid

def ecrit_exemple(pid, mots_t, t_fr=None):
    for k, tt in enumerate(mots_t):
        F.A(f'tl.fromTo("#{pid}E{k}",{{opacity:1,clipPath:"inset(0 100% 0 0)",y:10}},{{opacity:1,clipPath:"inset(0 0% 0 0)",y:0,duration:0.3,ease:"steps(6)",immediateRender:false}},{tt-0.05:.3f});')
    F.S("typing", mots_t[0], 0.2)
    if t_fr: popin(f"#{pid}F", t_fr, "pop", 0.2, y=20)

def sortie_livre_page(pid, tt): F.A(f'tl.to("#{pid}",{{opacity:0,duration:0.2}},{tt:.3f});')

# ---------------------------------------------------------------- MOT 1 (accroche dès la 1re image)
I1, I2, I3 = ITEMS
F.A('tl.set("#p1r",{opacity:1},0);')
bloc("hk", "hook", size=104, top=280, acc={"lobi", "jours", "dire"})
ENT[0] = (ENT[0][0], 0.05, ENT[0][2])   # accroche : le 1er mot est là dès la 1re image
sortie("hk", w("q1", 0) - 0.05)
F.coup_de_zoom("#push", 0.05, 1.08)
F.A(f'tl.to("#push",{{scale:1,duration:0.5,ease:"power2.out"}},{0.6:.3f});')
bloc("q1t", "q1", rng=(0, 8), size=96, top=290, acc={"lingala", "lobi"})
question(I1)
sortie("q1t", w("cd1", 0) - 0.1)
bloc("a1t", "a1", size=100, top=290, acc={"c", "hier", "demain", "verbe"})
sortie("a1t", w("ex1", 0) - 0.05)
pv = explication(I1, w("a1", 7) - 0.1)
ex1_mots = [w("ex1", i) for i in range(4)]
ecrit_exemple(pv, ex1_mots, w("ex1", 4))
popin(f"#{pv}E2", wfin("ex1") + 0.1, None)

# ---------------------------------------------------------------- TITRE : le livre se ferme sur sa couverture
tc = w("titre", 0) - 0.5
F.A(f'tl.set("#couv",{{rotationY:-180,opacity:1}},0);tl.set("#couv",{{opacity:0}},0);')
F.A(f'tl.fromTo("#couv",{{opacity:1,rotationY:-180}},{{opacity:1,rotationY:0,duration:0.7,ease:"power3.inOut",immediateRender:false}},{tc:.3f});')
F.S("page-tourne", tc + 0.2, 0.5); F.S("thump", tc + 0.7, 0.4)
F.A(f'tl.set("#p1v",{{opacity:0}},{tc+0.72:.3f});')
F.impact_secousse("#cam", tc + 0.72, 10)
F.A(f'tl.fromTo("#cvR",{{x:0}},{{x:1300,duration:0.9,ease:"power2.inOut",immediateRender:false}},{tc+0.8:.3f});'); F.S("sparkle", tc + 0.9, 0.2)
F.A(f'tl.fromTo("#cvT",{{scale:1}},{{scale:1.06,duration:0.3,yoyo:true,repeat:3,immediateRender:false}},{wm("titre","mot"):.3f});')
bloc("tt1", "titre", rng=(0, 7), size=96, top=290, acc={"mot", "chez", "nous"})
sortie("tt1", wm("titre", "trois") - 0.05)
bloc("tt2", "titre", rng=(7, len(SEGW["titre"])), size=100, top=290, acc={"trois", "secondes", "points"})
sortie("tt2", w("q2", 0) - 0.05)
to = w("q2", 0) - 0.75     # la couverture s'ouvre sur le mot 2
F.A(f'tl.to("#couv",{{rotationY:-180,duration:0.75,ease:"power2.inOut"}},{to:.3f});tl.set("#couv",{{opacity:0}},{to+0.75:.3f});')
F.S("page-tourne", to + 0.1, 0.45)
F.A(f'tl.set("#p2r",{{opacity:1}},0);')

# ---------------------------------------------------------------- MOT 2
bloc("q2t", "q2", rng=(0, 5), size=96, top=290, acc={"kituba"})
sortie("q2t", wm("q2", "mot", 1) - 0.05)
bloc("q2u", "q2", rng=(7, 13), size=100, top=290, acc={"manger", "temps"})
sortie("q2u", w("cd2", 0) - 0.1)
question(I2)
bloc("a2t", "a2", size=100, top=290, acc={"b", "perdre", "temps"})
sortie("a2t", w("ex2", 0) - 0.05)
pv = explication(I2, w("a2", 5) - 0.1)
ecrit_exemple(pv, [wm("ex2", "kudia"), wm("ex2", "mfuka")], wm("ex2", "manger"))
bloc("e2t", "ex2", size=96, top=290, acc={"bonus", "endetter"})
sortie("e2t", w("br", 0) - 0.05)

# ---------------------------------------------------------------- PAUSE : score sur 2
tb = w("br", 0)
F.A(f'tl.to("#book",{{y:260,scale:0.8,opacity:0.25,filter:"blur(6px)",duration:0.4,ease:"power2.inOut"}},{tb-0.3:.3f});')
bloc("brt", "br", rng=(0, 6), size=110, top=290, acc={"combien", "deux"})
H.append(f'<div id="brS" style="position:absolute;left:0;width:1080px;top:640px;text-align:center;font-size:280px;font-weight:800;color:#fff;opacity:0;z-index:25;white-space:nowrap">'
         f'<span id="brQ" style="color:{JAUNE};display:inline-block">?</span><span style="font-size:170px">/2</span></div>')
popin("#brS", wm("br", "deux"), "pop", 0.3)
F.A(f'tl.to("#brQ",{{rotation:15,duration:0.18,yoyo:true,repeat:7}},{wm("br","deux")+0.3:.3f});')
sortie("brt", wm("br", "le") - 0.05)
bloc("brt2", "br", rng=(6, len(SEGW["br"])), size=110, top=290, acc={"tontons", "hesitent"})
H.append(f'<div class="emo" id="brE" style="left:390px;top:1040px;width:300px;font-size:240px;opacity:0;z-index:25">👴🏾</div>')
F.A(f'tl.to("#brS",{{opacity:0,y:-60,filter:"blur(10px)",duration:0.25}},{max(wm("br","le")-0.1, wm("br","deux")+0.4):.3f});')
popin("#brE", wm("br", "tontons"), "pop", 0.3)
F.A(f'tl.to("#brE",{{rotation:-12,duration:0.22,yoyo:true,repeat:3}},{wm("br","tontons")+0.35:.3f});')
sortie("brt2", w("q3", 0) - 0.15)
# retour du livre : les pages défilent (riffle, geste star unique) jusqu'au mot 3
tr = w("q3", 0) - 0.95
F.A(f'tl.to("#brE",{{opacity:0,scale:0.2,y:-300,filter:"blur(8px)",duration:0.28,ease:"power2.in"}},{max(tr, wm("br","tontons")+0.4):.3f});')
F.A(f'tl.to("#book",{{y:0,scale:1,opacity:1,filter:"blur(0px)",duration:0.4,ease:"power3.out"}},{tr-0.1:.3f});tl.set("#book",{{filter:"none"}},{tr+0.32:.3f});')
for k, pid in enumerate(["p2v", "rf1", "rf2", "rf3", "rf4"]):
    if pid.startswith("rf"): F.A(f'tl.set("#{pid}",{{opacity:1}},0);')
    tourne(pid, tr + 0.14 * k, d=0.45) if k == 0 else F.A(
        f'tl.fromTo("#{pid}",{{rotationY:0}},{{rotationY:-180,duration:0.42,ease:"power2.in",immediateRender:false}},{tr+0.14*k:.3f});tl.set("#{pid}",{{opacity:0}},{tr+0.14*k+0.42:.3f});')
F.sons_en_rafale("page-tourne", tr + 0.15, 4, 0.14, 0.35, 0.2)
F.A(f'tl.set("#p3r",{{opacity:1}},0);')

# ---------------------------------------------------------------- MOT 3
bloc("q3t", "q3", rng=(0, 7), size=96, top=290, acc={"brazza"})
sortie("q3t", wm("q3", "un", 0) - 0.05)
bloc("q3u", "q3", rng=(7, 11), size=110, top=290, acc={"ngembo"})
sortie("q3u", w("cd3", 0) - 0.1)
question(I3)
bloc("a3t", "a3", size=100, top=290, acc={"b", "chauvesouris"})
sortie("a3t", w("ex3", 0) - 0.05)
pv = explication(I3, wm("a3", "c", 0) - 0.1)
# la photo change : roussettes -> stade (« autour du stade »)
ts = wm("ex3", "stade")
F.A(f'tl.fromTo("#{pv}ph2",{{opacity:0,scale:1.2}},{{opacity:1,scale:1.05,duration:0.4,ease:"power3.out",immediateRender:false}},{ts-0.1:.3f});'); F.S("whoosh-short", ts, 0.25)
F.A(f'tl.to("#{pv}lg",{{opacity:0,duration:0.15}},{ts-0.1:.3f});'); popin(f"#{pv}lg2", ts + 0.1, None)
F.A(f'tl.fromTo("#{pv}ph2",{{x:0}},{{x:-30,duration:3,ease:"none",immediateRender:false}},{ts+0.3:.3f});')
nx = len(I3["ex_ln"].split())
ecrit_exemple(pv, [w("ex3", 0) + k * (wfin("ex3") - w("ex3", 0)) / nx for k in range(nx)])
bloc("e3t", "ex3", size=88, top=280, acc={"brazza", "resquilleur", "stade"})
sortie("e3t", w("fin1", 0) - 0.05)

# ---------------------------------------------------------------- FIN : page arrachée, score, appel aux commentaires
tf = w("fin1", 0) - 0.55
F.A(f'tl.to("#p3v",{{x:-900,y:-700,rotation:-38,opacity:0,duration:0.55,ease:"power2.in"}},{tf:.3f});'); F.S("papier-glisse", tf, 0.4); F.S("whoosh", tf + 0.2, 0.4)
F.A(f'tl.to("#book",{{y:1500,rotation:8,filter:"blur(10px)",duration:0.5,ease:"power3.in"}},{tf+0.25:.3f});')
F.A(f'tl.to("#tab0,#tab1,#tab2",{{opacity:0,y:-60,duration:0.3}},{tf+0.2:.3f});')
bloc("f1", "fin1", rng=(0, 5), size=120, top=300, acc={"score", "trois"})
H.append(f'<div id="fS" style="position:absolute;left:0;width:1080px;top:600px;text-align:center;font-size:260px;font-weight:800;color:#fff;opacity:0;z-index:25;white-space:nowrap">'
         f'<span id="fQ" style="color:{JAUNE};display:inline-block">?</span><span style="font-size:160px">/3</span></div>')
popin("#fS", wm("fin1", "trois"), "pop", 0.3)
sortie("f1", wm("fin1", "dis") - 0.05)
F.A(f'tl.to("#fS",{{opacity:0,y:-60,filter:"blur(10px)",duration:0.25}},{max(wm("fin1","dis")-0.1, wm("fin1","trois")+0.4):.3f});')
bloc("f2", "fin1", rng=(5, len(SEGW["fin1"])), size=96, top=290, acc={"commentaire", "chez", "toi"})
H.append(f'<div id="fC" style="position:absolute;left:120px;top:560px;width:840px;padding:30px 40px;border-radius:40px 40px 40px 8px;background:#fff;color:{NUIT};font-size:54px;font-weight:700;opacity:0;z-index:26">'
         f'<span style="{EMO}">💬</span> <span id="fCt">Chez nous à Pointe-Noire, on dit…</span></div>')
popin("#fC", wm("fin1", "commentaire"), "pop", 0.3)
F.A(f'tl.fromTo("#fCt",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:0.9,ease:"steps(22)",immediateRender:false}},{wm("fin1","commentaire")+0.3:.3f});')
F.S("typing", wm("fin1", "commentaire") + 0.3, 0.2)

# ---------------------------------------------------------------- FIN APPROUVÉE (copiée de quiz-vrai-ou-faux) : photo de profil
AX, AY, AR = 540, 1100, 190
H.append(f'<div class="grp" id="av" style="z-index:30">'
         f'<div id="avR" style="position:absolute;left:{AX-AR-22}px;top:{AY-AR-22}px;width:{2*AR+44}px;height:{2*AR+44}px;border-radius:50%;'
         f'background:conic-gradient({VERT} 0 33%, {JAUNE} 0 66%, {ROUGE} 0 100%);opacity:0"></div>'
         f'<div id="avP" style="position:absolute;left:{AX-AR}px;top:{AY-AR}px;width:{2*AR}px;height:{2*AR}px;border-radius:50%;overflow:hidden;border:8px solid {NUIT};opacity:0">'
         f'<img src="{IMG}profil.jpg" style="width:100%;height:100%;object-fit:cover"></div>'
         f'<div id="avN" style="position:absolute;left:0;width:1080px;top:{AY+AR+30}px;text-align:center;font-size:60px;font-weight:800;color:#fff;opacity:0">@leraconteur242</div>'
         f'<div id="avPlus" style="position:absolute;left:{AX-55}px;top:{AY+AR-60}px;width:110px;height:110px;border-radius:50%;background:{ROUGE};color:#fff;font-size:96px;font-weight:800;text-align:center;line-height:104px;opacity:0;border:6px solid #fff">+</div>'
         f'<div id="avOk" style="position:absolute;left:{AX-55}px;top:{AY+AR-60}px;width:110px;height:110px;border-radius:50%;background:{VERTV};color:#fff;font-size:80px;font-weight:800;text-align:center;line-height:104px;opacity:0;border:6px solid #fff">✓</div>'
         '</div>')
ICON_SHARE = '<svg width="96" height="96" viewBox="0 0 24 24"><path d="M14 4l7 7-7 7v-4c-5 0-8.5 1.6-11 5 1-5 4-10 11-11V4z" fill="#fff"/></svg>'
ICON_SAVE = '<svg width="90" height="90" viewBox="0 0 24 24"><path id="svB" d="M6 3h12v18l-6-4-6 4z" fill="none" stroke="#fff" stroke-width="2.4" stroke-linejoin="round"/></svg>'
ICON_SUB = '<svg width="96" height="96" viewBox="0 0 24 24"><circle cx="10" cy="8" r="4" fill="#fff"/><path d="M2 21c0-4.4 3.6-7 8-7s8 2.6 8 7z" fill="#fff"/><path d="M19 7v6M16 10h6" stroke="#fff" stroke-width="2.4"/></svg>'
BTN = [("cS", "S’abonner", ICON_SUB, ROUGE, 110, wm("fin2", "abonne")), ("cP", "Partager", ICON_SHARE, "#1d9bf0", 410, wm("fin2", "partage")),
       ("cE", "Enregistrer", ICON_SAVE, "#d9a400", 710, wm("fin2", "enregistre"))]
for bid, lab, ico, colr, x, _ in BTN:
    H.append(f'<div id="{bid}" style="position:absolute;left:{x}px;top:1420px;width:260px;height:250px;opacity:0;z-index:30;text-align:center">'
             f'<div id="{bid}c" style="margin:0 auto;width:170px;height:170px;border-radius:50%;background:rgba(255,255,255,.14);border:5px solid rgba(255,255,255,.5);display:flex;align-items:center;justify-content:center">{ico}</div>'
             f'<div style="font-size:50px;font-weight:800;color:#fff;margin-top:10px;white-space:nowrap">{lab}</div></div>')
H.append(f'<div class="emo" id="hand" style="left:0;top:0;width:150px;font-size:130px;z-index:35;opacity:0">👆🏾</div>')
H.append(f'<div id="fE" class="pill" style="left:200px;top:640px;font-size:52px;background:{JAUNE};color:{NUIT};opacity:0;z-index:30">Mardi prochain : 3 nouveaux mots</div>')
ta0 = w("fin2", 0) - 0.95
F.A(f'tl.to("#fC",{{opacity:0,y:-60,filter:"blur(8px)",duration:0.25}},{ta0-0.1:.3f});')
sortie("f2", w("fin2", 0) - 0.1)
F.A(f'tl.fromTo("#avR",{{opacity:0,scale:0.2,rotation:-180}},{{opacity:1,scale:1,rotation:0,duration:0.6,ease:"back.out(1.6)",immediateRender:false}},{ta0:.3f});')
F.A(f'tl.fromTo("#avP",{{opacity:0,scale:0.2}},{{opacity:1,scale:1,duration:0.55,ease:"back.out(1.8)",immediateRender:false}},{ta0+0.05:.3f});')
F.A(f'tl.to("#avR",{{rotation:360,duration:{TOTAL-ta0:.2f},ease:"none"}},{ta0+0.6:.3f});')
popin("#avN", ta0 + 0.3, None); popin("#avPlus", ta0 + 0.4, "pop", 0.3)
F.S("whoosh", ta0, 0.35)
for k, (bid, *_r) in enumerate(BTN): popin(f"#{bid}", ta0 + 0.2 + k * 0.1, None)
F.A('tl.set("#hand",{x:540,y:1900},0);')
for bid, lab, ico, colr, x, tt in BTN:
    hx, hy = x + 90, 1520
    F.A(f'tl.to("#hand",{{opacity:1,x:{hx},y:{hy},duration:0.35,ease:"power3.out"}},{tt-0.4:.3f});')
    F.A(f'tl.to("#hand",{{scale:0.82,duration:0.08}},{tt-0.04:.3f});tl.to("#hand",{{scale:1,duration:0.2,ease:"back.out(3)"}},{tt+0.06:.3f});')
    F.A(f'tl.to("#{bid}c",{{backgroundColor:"{colr}",borderColor:"#fff",scale:1.15,duration:0.15}},{tt:.3f});tl.to("#{bid}c",{{scale:1,duration:0.3,ease:"back.out(3)"}},{tt+0.15:.3f});')
    F.S("click", tt, 0.4)
    for k in range(6):
        a_ = -math.pi / 2 + (k - 2.5) * 0.45; c_ = (VERTV, JAUNE, ROUGE)[k % 3]
        H.append(f'<div id="{bid}k{k}" style="position:absolute;left:{x+130-12}px;top:1470px;width:24px;height:24px;border-radius:50%;background:{c_};opacity:0;z-index:31"></div>')
        F.A(f'tl.fromTo("#{bid}k{k}",{{opacity:1,x:0,y:0}},{{opacity:0,x:{math.cos(a_)*170:.0f},y:{math.sin(a_)*170:.0f},duration:0.6,ease:"power3.out",immediateRender:false}},{tt:.3f});')
tS, tP, tE = BTN[0][5], BTN[1][5], BTN[2][5]
F.A(f'tl.to("#avPlus",{{rotation:90,opacity:0,scale:0.4,duration:0.2}},{tS+0.05:.3f});')
F.A(f'tl.fromTo("#avOk",{{opacity:0,scale:0.4,rotation:-90}},{{opacity:1,scale:1,rotation:0,duration:0.3,ease:"back.out(2.5)",immediateRender:false}},{tS+0.15:.3f});'); F.S("bonne-reponse", tS + 0.15, 0.3)
for k in range(3):
    H.append(f'<div id="shr{k}" style="position:absolute;left:500px;top:1460px;opacity:0;z-index:31">{ICON_SHARE}</div>')
    F.A(f'tl.fromTo("#shr{k}",{{opacity:1,x:0,y:0,scale:0.6}},{{opacity:0,x:{(k-1)*260},y:-420,scale:1.1,duration:0.9,ease:"power2.out",immediateRender:false}},{tP+0.1+k*0.08:.3f});')
F.S("whoosh-short", tP + 0.1, 0.3)
F.A(f'tl.to("#svB",{{attr:{{fill:"#fff"}},duration:0.15}},{tE:.3f});'); F.S("sparkle", tE + 0.1, 0.25)
F.A(f'tl.to("#hand",{{opacity:0,y:1900,duration:0.4,ease:"power2.in"}},{tE+0.5:.3f});')
popin("#fE", wm("fin2", "mardi"), "pop", 0.3)
F.A(f'tl.to("#fE",{{scale:1.05,duration:0.3,yoyo:true,repeat:3}},{wm("fin2","mardi")+0.4:.3f});')
bloc("f3", "fin2", size=88, top=300, acc={"abonnetoi", "partage", "enregistrela"})
sortie("f3", w("sig", 0) - 0.2)
tsig = w("sig", 0)
F.A(f'tl.to("#fE,#cS,#cP,#cE,#avN,#avOk",{{opacity:0,y:-60,filter:"blur(10px)",duration:0.3}},{tsig-0.45:.3f});')
F.A(f'tl.to("#av",{{y:-520,scale:0.62,transformOrigin:"540px 1100px",duration:0.6,ease:"power3.inOut"}},{tsig-0.45:.3f});')
H.append(f'<div class="grp" id="sig" style="z-index:32">'
         f'<div id="sg1" style="position:absolute;left:0;width:1080px;top:900px;text-align:center;font-size:96px;font-weight:700;color:#fff;opacity:0">Moi, le Raconteur,</div>'
         f'<div id="sg2" style="position:absolute;left:0;width:1080px;top:1030px;text-align:center;font-size:128px;font-weight:800;color:{JAUNE};line-height:1.05;opacity:0">je ne fais que<br>raconter&nbsp;!</div>'
         f'<div id="sg3" style="position:absolute;left:300px;top:1350px;width:480px;height:14px;border-radius:7px;background:linear-gradient(90deg,{VERT} 33%,{JAUNE} 33% 66%,{ROUGE} 66%);opacity:0"></div></div>')
F.A(f'tl.fromTo("#sg1",{{opacity:0,y:-60,filter:"blur(10px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.34,ease:"back.out(1.6)",immediateRender:false}},{tsig-0.05:.3f});')
F.A(f'tl.fromTo("#sg2",{{opacity:0,scale:1.6,filter:"blur(14px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.36,ease:"back.out(1.8)",immediateRender:false}},{wm("sig","je"):.3f});')
F.A(f'tl.set("#sg1,#sg2",{{filter:"none"}},{wm("sig","je")+0.4:.3f});')
F.A(f'tl.fromTo("#sg3",{{opacity:1,scaleX:0}},{{opacity:1,scaleX:1,duration:0.5,ease:"power3.out",immediateRender:false}},{wm("sig","raconter",0):.3f});')
F.impact_secousse("#cam", wm("sig", "je") + 0.25, 12)
F.S("sparkle", wm("sig", "raconter", 0) + 0.3, 0.3)
F.A(f'tl.fromTo("#sig",{{scale:1}},{{scale:1.06,duration:{TOTAL-tsig:.2f},ease:"none",immediateRender:false}},{tsig:.3f});')
F.A(f'tl.to("#bg",{{filter:"brightness(1.35)",duration:0.5}},{wm("sig","je"):.3f});')
F.S("riser", tf - 0.9, 0.25); F.eclair_blanc(tf + 0.35)

# ================================================================== MOUVEMENTS CONTINUS
F.camera("#cam", 0, TOTAL, 1.0, 1.06, 0.4)
for k in range(3):
    F.A(f'tl.fromTo("#bal{k}",{{x:0}},{{x:2400,duration:{5.5+k*1.3:.1f},ease:"sine.inOut",yoyo:true,repeat:{int(TOTAL/(5.5+k*1.3))},immediateRender:false}},{k*0.8:.1f});')
for k in range(len(LET)):
    F.A(f'tl.fromTo("#fl{k}",{{y:0,rotation:0}},{{y:{-120-(k*23)%90},rotation:{(-1)**k*14},duration:{4+k%3},ease:"sine.inOut",yoyo:true,repeat:{int(TOTAL/(4+k%3))},immediateRender:false}},0);')
F.A(f'tl.fromTo("#book",{{rotationX:0}},{{rotationX:3,duration:2.2,ease:"sine.inOut",yoyo:true,repeat:{int(TOTAL/2.2)},immediateRender:false}},0);')
F.A(f'tl.fromTo("#signet",{{rotation:-3}},{{rotation:3,duration:1.1,ease:"sine.inOut",yoyo:true,repeat:{int(TOTAL/1.1)},transformOrigin:"50% 0%",immediateRender:false}},0);')
F.A(f'tl.fromTo("#hudT",{{scale:1}},{{scale:1.05,duration:1.2,ease:"sine.inOut",yoyo:true,repeat:{int(TOTAL/1.2)},immediateRender:false}},0);')

# mots de l'animateur : frappe en marches (machine à écrire) + petit tassement
for sel, tt, n in ENT:
    st = max(0.0, tt - 0.05)
    F.A(f'tl.fromTo("{sel}",{{opacity:1,clipPath:"inset(0 100% 0 0)",y:14,scale:1.08}},{{clipPath:"inset(0 0% 0 0)",y:0,scale:1,duration:0.3,ease:"steps({max(2,n)})",immediateRender:false}},{st:.3f});')

H.append('</div></div>')
F.style("\n".join(css))
F.html("\n".join(H))
print(F.ecrire(HERE, polices=("Barlow+Condensed:wght@600;700;800", "Noto+Serif:ital,wght@0,700;0,900;1,700")))
print(f"TOTAL = {TOTAL} s")
