# Quiz 100 % Congo · Ép. 7 « Vrai ou Faux 242 » · VERSION 2 (2026-12-12) · voix Bodi · musique house-vibez
# Demandes de Dieuvit : couleurs du Congo (vert, jaune, rouge) partout, vraies photos (Wikimedia, détourées),
# une photo pendant la question ET pendant la réponse, plus de mouvement, fin avec sa photo de profil
# (s'abonner, partager, enregistrer).
# Casting : mots qui tombent + flou · transitions : bandes du drapeau en diagonale, iris jaune/vert, fouet,
#   cercle qui ouvre les photos · chiffres : compteur 1/10, anneau chrono, palettes 1940, 0 -> 220 m, 0 -> 65 %
# · objet central : buzzers VRAI / FAUX + tampon de réponse · fond : plateau vert nuit, ruban du drapeau,
#   projecteurs vert/jaune/rouge, sol quadrillé jaune · photos : zoom lent (Ken Burns) + parallaxe
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SK = os.path.expanduser("~/.claude/skills/video-plan-continu")
sys.path.insert(0, SK + "/scripts")
from gestes import Film

VO = 0.25
W = json.load(open(os.path.join(HERE, "audio", "mots.json"), encoding="utf-8"))
def t(i): return round(W[i]["debut"] + VO, 3)

NUIT, NUIT2 = "#03170c", "#0a3a1f"
VERT, JAUNE, ROUGE, BLANC = "#009543", "#fcd116", "#dc241f", "#ffffff"
VERTV = "#1fc463"          # vert vif pour le bouton
OR = JAUNE
TOTAL = 128.6
F = Film(total=TOTAL, fond=NUIT, police="Barlow Condensed")
EMO = "font-family:'Noto Color Emoji'"
IMG = "assets/img/"

F.style(f"""
  @font-face {{ font-family:'Noto Color Emoji'; src:url('assets/fonts/NotoColorEmoji.ttf') format('truetype'); }}
  .ln {{ position:absolute; left:80px; width:920px; font-weight:800; line-height:1.0; white-space:nowrap; color:{BLANC};
         text-shadow:0 6px 24px rgba(0,0,0,.55); z-index:10; }}
  .ln .m {{ display:inline-block; margin-right:.22em; opacity:0; }}
  .ac {{ color:{OR}; }}
  .grp {{ position:absolute; left:0; top:0; width:1080px; height:1920px; z-index:10; }}
  .emo {{ {EMO}; position:absolute; line-height:1; text-align:center; }}
  .pill {{ position:absolute; white-space:nowrap; font-weight:800; border-radius:60px; padding:10px 34px; }}
  .hid {{ opacity:0; }}
  .btn {{ position:absolute; top:1430px; width:390px; height:180px; border-radius:40px; display:flex; align-items:center; justify-content:center;
          font-size:110px; font-weight:800; letter-spacing:.02em; color:#fff; border:6px solid rgba(255,255,255,.25); z-index:12; }}
  .ph {{ position:absolute; overflow:hidden; }}
  .ph img {{ position:absolute; left:0; top:0; width:100%; height:100%; object-fit:cover; }}
  .fondu {{ -webkit-mask-image:radial-gradient(ellipse 50% 50% at 50% 50%, #000 62%, transparent 100%);
            mask-image:radial-gradient(ellipse 50% 50% at 50% 50%, #000 62%, transparent 100%); }}
  .cut {{ position:absolute; filter:drop-shadow(0 24px 40px rgba(0,0,0,.6)); }}
""")
H = []

# ================================================================== PLATEAU (dans la caméra)
H.append('<div id="cam" style="position:absolute;inset:0;transform-origin:540px 960px">')
H.append('<div id="push" style="position:absolute;inset:0;transform-origin:540px 1000px">')
H.append(f'<div id="bg" style="position:absolute;inset:-60px;background:radial-gradient(ellipse at 50% 38%, #0f5a2f 0%, {NUIT2} 40%, {NUIT} 78%)"></div>')
# ruban du drapeau en diagonale, qui glisse lentement derrière tout
H.append('<div id="ruban" style="position:absolute;left:-900px;top:-300px;width:3000px;height:2600px;transform:rotate(-32deg);opacity:.16;z-index:1">'
         f'<div style="position:absolute;left:0;top:900px;width:3000px;height:260px;background:{VERT}"></div>'
         f'<div style="position:absolute;left:0;top:1160px;width:3000px;height:260px;background:{JAUNE}"></div>'
         f'<div style="position:absolute;left:0;top:1420px;width:3000px;height:260px;background:{ROUGE}"></div></div>')
# sol quadrillé jaune en perspective qui avance
H.append('<div style="position:absolute;left:-300px;top:1230px;width:1680px;height:900px;perspective:600px;overflow:hidden;z-index:1">'
         '<div id="sol" style="position:absolute;left:0;top:0;width:1680px;height:2400px;transform:rotateX(62deg);transform-origin:50% 0;'
         'background-image:linear-gradient(rgba(252,209,22,.38) 3px, transparent 3px),linear-gradient(90deg, rgba(252,209,22,.38) 3px, transparent 3px);'
         'background-size:120px 120px;-webkit-mask-image:linear-gradient(to bottom, transparent 0%, #000 30%);mask-image:linear-gradient(to bottom, transparent 0%, #000 30%)"></div></div>')
H.append(f'<div style="position:absolute;left:0;top:1180px;width:1080px;height:140px;background:radial-gradient(ellipse at 50% 50%, rgba(252,209,22,.35), transparent 70%);z-index:1"></div>')
# projecteurs vert / jaune / rouge
for k, (x, rot, col) in enumerate(((-80, 24, "31,196,99"), (1160, -24, "220,36,31"), (540, 0, "252,209,22"))):
    H.append(f'<div id="spot{k}" style="position:absolute;left:{x-260}px;top:-120px;width:520px;height:1700px;transform-origin:50% 0;transform:rotate({rot}deg);'
             f'background:linear-gradient(to bottom, rgba({col},.34), rgba({col},.07) 70%, transparent);clip-path:polygon(42% 0,58% 0,100% 100%,0 100%);filter:blur(6px);z-index:2;mix-blend-mode:screen"></div>')
BK = [(120, 300, 70), (900, 260, 90), (300, 1000, 50), (820, 900, 60), (180, 1550, 80), (960, 1500, 55), (540, 180, 40), (650, 1250, 45), (60, 820, 40), (1000, 640, 70)]
for k, (x, y, r) in enumerate(BK):
    c = (VERTV, JAUNE, ROUGE)[k % 3]
    H.append(f'<div id="bk{k}" style="position:absolute;left:{x-r}px;top:{y-r}px;width:{2*r}px;height:{2*r}px;border-radius:50%;background:{c};opacity:.18;filter:blur(14px);z-index:2"></div>')

# HUD : titre tricolore + compteur 1/10
H.append(f'<div id="hudT" class="pill" style="left:70px;top:150px;font-size:44px;color:#fff;border:4px solid {JAUNE};background:rgba(3,23,12,.65);z-index:11">'
         f'<span style="color:{VERTV}">VRAI</span> <span style="color:{JAUNE}">OU</span> <span style="color:#ff5148">FAUX</span> 242</div>')
H.append(f'<div id="hudF" style="position:absolute;left:70px;top:226px;width:280px;height:8px;border-radius:4px;background:linear-gradient(90deg,{VERT} 33%,{JAUNE} 33% 66%,{ROUGE} 66%);z-index:11"></div>')
col = "".join(f'<div style="height:90px;line-height:90px">{n}</div>' for n in range(1, 11))
H.append(f'<div id="hudN" style="position:absolute;left:700px;top:142px;height:90px;display:flex;align-items:center;gap:8px;font-weight:800;font-size:76px;color:#fff;z-index:11">'
         f'<div style="height:90px;overflow:hidden;width:90px;text-align:right"><div id="hudCol">{col}</div></div><div style="color:{OR}">/10</div></div>')

# buzzers
H.append(f'<div id="bV" class="btn" style="left:80px;background:linear-gradient(180deg,#2ee07f,#00863c);box-shadow:0 14px 0 #00552a,0 24px 50px rgba(0,0,0,.5)">VRAI</div>')
H.append(f'<div id="bF" class="btn" style="left:510px;background:linear-gradient(180deg,#ff5a50,#b3150f);box-shadow:0 14px 0 #760c08,0 24px 50px rgba(0,0,0,.5)">FAUX</div>')
H.append(f'<div id="haloV" style="position:absolute;left:30px;top:1380px;width:490px;height:280px;border-radius:70px;background:radial-gradient(ellipse, rgba(31,196,99,.8), transparent 70%);z-index:11;opacity:0"></div>')
H.append(f'<div id="haloF" style="position:absolute;left:460px;top:1380px;width:490px;height:280px;border-radius:70px;background:radial-gradient(ellipse, rgba(220,36,31,.8), transparent 70%);z-index:11;opacity:0"></div>')

# ================================================================== TEXTE
ENT = []
def wrap(words, size, maxw=900):
    lines, cur, w = [], [], 0
    for wd in words:
        if wd[0] == "|":
            if cur: lines.append(cur)
            cur, w = [], 0; continue
        cw = (len(wd[0].replace("&nbsp;", " ").replace("<sup>e</sup>", "e")) * 0.42 + 0.22) * size
        if cur and w + cw > maxw: lines.append(cur); cur, w = [], 0
        cur.append(wd); w += cw
    if cur: lines.append(cur)
    return lines
def bloc(bid, words, size=104, top=300, lh=1.1, align="left"):
    lines = wrap(words, size)
    out = [f'<div class="grp" id="{bid}">']
    for li, ln in enumerate(lines):
        sp = []
        for k, wd in enumerate(ln):
            wid = f"{bid}l{li}w{k}"
            ac = ' ac' if len(wd) > 2 and wd[2] else ''
            sp.append(f'<span class="m{ac}" id="{wid}">{wd[0]}</span>')
            tt = wd[1] if isinstance(wd[1], float) else t(wd[1])
            ENT.append((f"#{wid}", tt))
        out.append(f'<div class="ln" style="top:{top + li*size*lh:.0f}px;font-size:{size}px;text-align:{align}">{"".join(sp)}</div>')
    out.append('</div>')
    H.append("".join(out))
    return len(lines)
def sortie(bid, tt):
    F.A(f'tl.to("#{bid}",{{opacity:0,y:-70,filter:"blur(10px)",duration:0.26,ease:"power2.in"}},{tt:.3f});')

# ================================================================== PHOTOS : helpers
def photo(pid, src, left, top, w, h, fondu=True, pos="50% 50%"):
    cls = "ph fondu" if fondu else "ph"
    return (f'<div class="{cls}" id="{pid}" style="left:{left}px;top:{top}px;width:{w}px;height:{h}px;opacity:0">'
            f'<img id="{pid}i" src="{IMG}{src}" style="object-position:{pos}"></div>')
def photo_in(pid, tt, duree_kb=4.0, cx="50%", cy="50%", son="whoosh-short"):
    """Le cercle s'ouvre sur la photo, puis zoom lent (Ken Burns)."""
    F.A(f'tl.fromTo("#{pid}",{{opacity:1,clipPath:"circle(0% at {cx} {cy})"}},{{opacity:1,clipPath:"circle(75% at {cx} {cy})",duration:0.55,ease:"power3.out",immediateRender:false}},{tt-0.05:.3f});')
    F.A(f'tl.fromTo("#{pid}i",{{scale:1.25,filter:"blur(8px)"}},{{scale:1.0,filter:"blur(0px)",duration:0.6,ease:"power3.out",immediateRender:false}},{tt-0.05:.3f});')
    F.A(f'tl.to("#{pid}i",{{scale:1.12,x:-20,duration:{duree_kb},ease:"none"}},{tt+0.6:.3f});')
    F.A(f'tl.set("#{pid}i",{{filter:"none"}},{tt+0.6:.3f});')
    if son: F.S(son, tt, 0.25)
def cut_in(cid, tt, de_x=0, de_y=200, son="whoosh-short"):
    F.A(f'tl.fromTo("#{cid}",{{opacity:0,x:{de_x},y:{de_y},scale:0.85,filter:"blur(12px)"}},{{opacity:1,x:0,y:0,scale:1,filter:"blur(0px)",duration:0.45,ease:"back.out(1.5)",immediateRender:false}},{tt-0.05:.3f});')
    F.A(f'tl.set("#{cid}",{{filter:"none"}},{tt+0.42:.3f});')
    if son: F.S(son, tt, 0.25)
def popin(sel, tt, son="pop", vol=0.22, y=40):
    F.A(f'tl.fromTo("{sel}",{{opacity:0,scale:0.4,y:{y},filter:"blur(10px)"}},{{opacity:1,scale:1,y:0,filter:"blur(0px)",duration:0.34,ease:"back.out(2)",immediateRender:false}},{tt:.3f});')
    F.A(f'tl.set("{sel}",{{filter:"none"}},{tt+0.35:.3f});')
    if son: F.S(son, tt, vol)
def fade_out(sel, tt):
    F.A(f'tl.to("{sel}",{{opacity:0,scale:0.92,filter:"blur(10px)",duration:0.3}},{tt:.3f});')

# cartes (silhouettes, projection équivalente locale)
C = SK + "/assets/cartes/"
n10 = {f["properties"]["ADM0_A3"]: f for f in json.load(open(C + "geo/ne_10m_admin_0_countries.geojson"))["features"] if f["properties"]["ADM0_A3"] in ("COG", "FRA", "ITA")}
def rings(g): return g["coordinates"] if g["type"] == "Polygon" else [r for pp in g["coordinates"] for r in pp]
def silh(g, box, lat0, k, ox, oy, centre=None):
    rs = [r for r in rings(g) if all(box[0] <= x <= box[2] and box[1] <= y <= box[3] for x, y in r)]
    xs = [x for r in rs for x, _ in r]; ys = [y for r in rs for _, y in r]
    cx, cy = centre or ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)
    cl = math.cos(math.radians(lat0))
    f = lambda x, y: (ox + (x-cx)*cl*k, oy - (y-cy)*k)
    return "".join("M" + "L".join("%.1f,%.1f" % f(x, y) for x, y in r) + "Z" for r in rs), f

# ================================================================== VISUELS DES QUESTIONS (pendant la lecture)
CX, CY = 540, 1120
QV = {}
# 1 : les deux pays, la France réduite (fausse égalité) -> elle grandit à la réponse
KM = 44.0
congo_d, _ = silh(n10["COG"]["geometry"], (10, -6, 20, 4), -0.7, KM, 290, 1110)
france_d, _ = silh(n10["FRA"]["geometry"], (-6, 41, 10, 52), 46.5, KM, 740, 1110)
QV[1] = ("svg", f'<svg width="1080" height="1920" style="position:absolute;left:0;top:0">'
         f'<defs><linearGradient id="gcg" x1="0" y1="1" x2="1" y2="0"><stop offset=".42" stop-color="{VERT}"/><stop offset=".42" stop-color="{JAUNE}"/><stop offset=".58" stop-color="{JAUNE}"/><stop offset=".58" stop-color="{ROUGE}"/></linearGradient></defs>'
         f'<path id="m1c" style="opacity:0" d="{congo_d}" fill="url(#gcg)" stroke="#fff" stroke-width="4" stroke-linejoin="round"/>'
         f'<path id="m1f" style="opacity:0" d="{france_d}" fill="#2f6fe0" stroke="#fff" stroke-width="4" stroke-linejoin="round"/></svg>'
         f'<div class="pill hid" id="m1lc" style="left:200px;top:1330px;font-size:48px;background:{VERT};color:#fff">Congo</div>'
         f'<div class="pill hid" id="m1lf" style="left:660px;top:1330px;font-size:48px;background:#2f6fe0;color:#fff">France</div>')
QV[2] = ("photo", photo("q2p", "brazzaville.jpg", 40, 860, 1000, 560) + f'<div class="pill hid" id="q2l" style="left:330px;top:1330px;font-size:48px;background:{VERT};color:#fff">Brazzaville vue de l’espace</div>')
QV[3] = ("photo", f'<div id="q3p" style="position:absolute;left:240px;top:900px;width:600px;height:400px;opacity:0;transform-origin:0 50%;filter:drop-shadow(0 20px 30px rgba(0,0,0,.5))"><img src="{IMG}congo-brazzaville.svg" style="width:600px;height:400px;border-radius:14px"></div>')
QV[4] = ("photo", photo("q4p", "fleuve.jpg", 0, 860, 1080, 560) + f'<div class="pill hid" id="q4l" style="left:360px;top:1330px;font-size:48px;background:#1d5fe0;color:#fff">le fleuve Congo</div>')
pn_cg, pnf = silh(n10["COG"]["geometry"], (10, -6, 20, 4), -0.7, 52, 540, 1110)
pnx, pny = pnf(11.86, -4.78)
QV[5] = ("svg", f'<svg width="1080" height="1920" style="position:absolute;left:0;top:0"><path id="m5c" style="opacity:0" d="{pn_cg}" fill="{VERT}" stroke="#fff" stroke-width="4" stroke-linejoin="round"/></svg>'
         f'<div id="m5p" style="opacity:0;position:absolute;left:{pnx-34:.0f}px;top:{pny-92:.0f}px;width:68px;height:68px;border-radius:50% 50% 50% 0;transform:rotate(-45deg);background:{ROUGE};box-shadow:0 10px 24px rgba(0,0,0,.5)"></div>'
         f'<div class="pill hid" id="m5l" style="left:{pnx+40:.0f}px;top:{pny-60:.0f}px;font-size:52px;background:{JAUNE};color:{NUIT}">Pointe-Noire</div>')
QV[6] = ("photo", photo("q6p", "stade.jpg", 0, 860, 1080, 560, pos="50% 35%") + f'<div class="pill hid" id="q6l" style="left:300px;top:1330px;font-size:48px;background:#fff;color:{NUIT}">Stade olympique · Rio 2016</div>')
QV[7] = ("cut", f'<img class="cut" id="q7c" src="{IMG}brazza.png" style="left:560px;top:850px;height:560px;opacity:0">'
         f'<div class="pill hid" id="q7l" style="left:90px;top:1130px;font-size:48px;background:#fff;color:{NUIT}">Pierre Savorgnan<br>de Brazza</div>')
QV[8] = ("cut", f'<img class="cut" id="q8c" src="{IMG}gorille.png" style="left:290px;top:880px;width:500px;opacity:0">')
QV[9] = ("photo", photo("q9p", "elephant.jpg", 0, 860, 1080, 560) + f'<div class="pill hid" id="q9l" style="left:290px;top:1330px;font-size:48px;background:{VERT};color:#fff">Éléphants de forêt du Congo</div>')
QV[10] = ("photo", photo("q10p", "foret.jpg", 0, 860, 1080, 560) + f'<div class="pill hid" id="q10l" style="left:330px;top:1330px;font-size:48px;background:{VERT};color:#fff">la forêt congolaise</div>')

# ================================================================== LES 10 AFFIRMATIONS
A = True
ITEMS = [
    dict(vf=0, q=[("Le", 4), ("Congo", 5, A), ("est", 6), ("plus", 7), ("grand", 8, A), ("que", 9), ("la", 10), ("France&nbsp;?", 11, A), ("|",), ("Réfléchis", 12), ("bien.", 13)],
         cd=(14, 15), ans=(16, "F"),
         ex=[("La", 17), ("France", 18, A), ("est", 19), ("environ", 20), ("une", 21, A), ("fois", 22, A), ("et", 23, A), ("demie", 24, A), ("plus", 25), ("grande", 26), ("que", 27), ("le", 28), ("Congo.", 29)],
         fin=t(30) - 0.45),
    dict(vf=56, q=[("Brazzaville", 60, A), ("a", 61), ("été", 62), ("la", 63), ("capitale", 64, A), ("de", 65), ("la", 66), ("France", 67), ("libre&nbsp;?", 68, A)],
         cd=(69, 70), ans=(71, "V"),
         ex=[("En", 72), ("1940,", 73, A), ("le", 74), ("général", 75), ("de", 76), ("Gaulle", 77, A), ("a", 78), ("dirigé", 79), ("la", 80), ("France", 81), ("libre", 82), ("depuis", 83), ("Brazzaville.", 84, A)],
         fin=t(85) - 0.55),
    dict(vf=85, q=[("Le", 89), ("Congo", 90), ("fête", 91), ("son", 92), ("indépendance", 93, A), ("le", 94), ("30", 95, A), ("juin&nbsp;?", 96, A)],
         cd=(97, 98), ans=(99, "F"),
         ex=[("Chez", 101), ("nous,", 102), ("c’est", 103), ("le", 105), ("15", 106, A), ("août.", 107, A), ("|",), ("Le", 108), ("30", 109), ("juin,", 110), ("c’est", 111), ("Kinshasa.", 113)],
         fin=t(116) - 0.55),
    dict(vf=116, q=[("Le", 120), ("fleuve", 121), ("Congo", 122, A), ("est", 123), ("le", 124), ("deuxième", 125, A), ("fleuve", 126), ("le", 127), ("plus", 128), ("profond", 129), ("du", 130), ("monde&nbsp;?", 131)],
         cd=(132, 133), ans=(134, "F"),
         ex=[("C’est", 135), ("le", 137), ("plus", 138), ("profond", 139, A), ("du", 140), ("monde,", 141), ("avec", 142), ("plus", 143), ("de", 144), ("220", 145, A), ("mètres.", 146, A)],
         fin=t(147) - 0.55),
    dict(vf=147, q=[("Pointe-Noire", 151, A), ("doit", 153), ("son", 154), ("nom", 155), ("à", 156), ("des", 157), ("rochers", 158, A), ("noirs&nbsp;?", 160, A)],
         cd=(161, 162), ans=(163, "V"),
         ex=[("Des", 164), ("navigateurs", 165), ("portugais", 166, A), ("l’ont", 167), ("appelée", 169), ("Ponta", 170, A), ("Negra,", 171, A), ("la", 172), ("pointe", 173), ("noire.", 174)],
         fin=t(175) - 0.5),
    dict(vf=191, q=[("Le", 195), ("Congo", 196), ("a", 197), ("déjà", 198), ("remporté", 199), ("une", 200), ("médaille", 201, A), ("aux", 202), ("Jeux", 203), ("olympiques&nbsp;?", 204, A)],
         cd=(205, 206), ans=(207, "F"),
         ex=[("On", 208), ("attend", 209), ("toujours", 210), ("notre", 211), ("première", 212), ("médaille&nbsp;:", 213), ("Franck", 214, A), ("Elemba", 215, A), ("a", 216), ("fini", 217), ("4<sup>e</sup>", 218, A), ("à", 219), ("Rio", 220), ("en", 221), ("2016.", 222)],
         fin=t(223) - 0.55, exsize=92),
    dict(vf=223, q=[("Brazza,", 227, A), ("le", 228), ("fondateur", 229), ("de", 230), ("Brazzaville,", 231), ("est", 232), ("né", 233), ("en", 234), ("Italie&nbsp;?", 235, A)],
         cd=(236, 237), ans=(238, "V"),
         ex=[("Il", 239), ("est", 240), ("né", 241), ("italien,", 242, A), ("puis", 243), ("il", 244), ("est", 245), ("devenu", 246), ("français.", 247, A)],
         fin=t(248) - 0.45),
    dict(vf=254, q=[("Les", 258), ("armoiries", 259, A), ("du", 260), ("Congo", 261), ("montrent", 262), ("un", 263), ("gorille&nbsp;?", 264, A)],
         cd=(265, 266), ans=(267, "F"),
         ex=[("Ce", 268), ("sont", 269), ("un", 270), ("lion", 271, A), ("et", 272), ("deux", 273, A), ("éléphants.", 274, A)],
         fin=t(275) - 0.55),
    dict(vf=275, q=[("Dans", 279), ("le", 280), ("parc", 281), ("de", 282), ("Conkouati-Douli,", 283, A), ("on", 284), ("croise", 285), ("à", 286), ("la", 287), ("fois", 288), ("des", 289), ("éléphants", 290, A), ("de", 291), ("forêt", 292), ("et", 293), ("des", 294), ("tortues", 295, A), ("marines&nbsp;?", 296, A)],
         cd=(297, 298), ans=(299, "V"), qsize=84,
         ex=[("Il", 300), ("va", 301), ("de", 302), ("la", 303), ("forêt", 304, A), ("jusqu’aux", 305), ("plages", 307), ("de", 308), ("l’Atlantique,", 309, A), ("et", 311), ("il", 312), ("protège", 313), ("la", 314), ("seule", 315, A), ("aire", 316, A), ("marine", 317, A), ("du", 318), ("pays.", 319)],
         fin=t(320) - 0.5, exsize=88),
    dict(vf=324, q=[("La", 328), ("forêt", 329, A), ("couvre", 330), ("moins", 331, A), ("d’un", 332), ("quart", 334, A), ("du", 335), ("Congo&nbsp;?", 336)],
         cd=(337, 338), ans=(339, "F"),
         ex=[("La", 340), ("forêt", 341), ("couvre", 342), ("près", 343), ("des", 344), ("deux", 345, A), ("tiers", 346, A), ("du", 347), ("pays,", 348), ("environ", 349), ("65&nbsp;%", 350, A)],
         fin=t(351) - 0.5),
]

F.A('tl.set("#hudCol",{y:0},0);')
for n, it in enumerate(ITEMS, 1):
    p = f"i{n}"
    tvf, tq0 = t(it["vf"]), t(it["q"][0][1])
    t2, t1 = t(it["cd"][0]), t(it["cd"][1])
    ta, rep = t(it["ans"][0]), it["ans"][1]
    te0 = t(it["ex"][0][1])
    fin = it["fin"]
    H.append(f'<div class="ln" id="{p}h" style="top:250px;font-size:64px;color:{OR};opacity:0;letter-spacing:.04em">VRAI OU FAUX&nbsp;?</div>')
    F.A(f'tl.fromTo("#{p}h",{{opacity:0,scale:1.3,filter:"blur(8px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.3,ease:"power3.out",immediateRender:false}},{tvf-0.05:.3f});')
    F.A(f'tl.set("#{p}h",{{filter:"none"}},{tvf+0.3:.3f});')
    if n > 1:
        F.A(f'tl.to("#hudCol",{{y:{-(n-1)*90},filter:"blur(6px)",duration:0.42,ease:"back.out(1.6)"}},{tvf-0.25:.3f});')
        F.A(f'tl.to("#hudCol",{{filter:"blur(0px)",duration:0.15}},{tvf+0.18:.3f});')
        F.S("click", tvf, 0.25)
    F.A(f'tl.to("#bV,#bF",{{opacity:1,scale:1,duration:0.3,ease:"power2.out"}},{tvf-0.2:.3f});')
    F.A(f'tl.to("#haloV,#haloF",{{opacity:0,duration:0.2}},{tvf-0.2:.3f});')
    bloc(f"{p}q", it["q"], it.get("qsize", 100), top=345)
    # visuel de la question (photo / détourage / carte)
    kind, html = QV[n]
    tq0 = min(tq0, tvf + 0.35)
    H.append(f'<div class="grp" id="q{n}g" style="z-index:9">{html}</div>')
    if kind == "photo":
        pid = {2: "q2p", 3: "q3p", 4: "q4p", 6: "q6p", 9: "q9p", 10: "q10p"}[n]
        if n == 3:
            F.A(f'tl.fromTo("#q3p",{{opacity:0,scaleX:0}},{{opacity:1,scaleX:1,duration:0.5,ease:"power3.out",immediateRender:false}},{tq0-0.05:.3f});'); F.S("drapeau-papiers-vent", tq0, 0.3)
            F.A(f'tl.to("#q3p",{{skewY:3,rotation:-2,duration:0.5,ease:"sine.inOut",yoyo:true,repeat:{max(1,int((t2-tq0)/0.5))}}},{tq0+0.5:.3f});')
        else:
            photo_in(pid, tq0, duree_kb=max(1.0, ta - tq0))
            popin(f"#q{n}l", tq0 + 0.5, None)
    elif kind == "cut":
        cid = f"q{n}c"
        cut_in(cid, tq0, de_x=300 if n == 7 else 0, de_y=0 if n == 7 else 260)
        F.A(f'tl.to("#{cid}",{{y:-14,duration:0.6,ease:"sine.inOut",yoyo:true,repeat:{max(1,int((t2-tq0)/0.6))}}},{tq0+0.45:.3f});')
        if n == 7: popin("#q7l", tq0 + 0.4, None)
    else:   # cartes
        if n == 1:
            for sel, tt in (("#m1c", tq0), ("#m1f", t(10))):
                F.A(f'tl.fromTo("{sel}",{{opacity:0,y:60}},{{opacity:1,y:0,duration:0.4,ease:"back.out(1.8)",immediateRender:false}},{tt-0.05:.3f});'); F.S("pop", tt, 0.22)
            popin("#m1lc", tq0 + 0.1, None); popin("#m1lf", t(10) + 0.1, None)
            F.A('tl.set("#m1f",{scale:0.62,svgOrigin:"740 1110"},0);')
        if n == 5:
            F.A(f'tl.fromTo("#m5c",{{opacity:0,scale:0.4,transformOrigin:"540px 1110px"}},{{opacity:1,scale:1,duration:0.6,ease:"power3.out",immediateRender:false}},{tq0-0.05:.3f});')
            F.A(f'tl.fromTo("#m5p",{{opacity:0,y:-160}},{{opacity:1,y:0,duration:0.4,ease:"bounce.out",immediateRender:false}},{tq0+0.35:.3f});'); F.S("pop", tq0 + 0.5, 0.25)
            popin("#m5l", tq0 + 0.6, None)
    # pendant le chrono, le visuel s'assombrit sous l'anneau
    if n != 1:
        F.A(f'tl.to("#q{n}g",{{opacity:0.3,duration:0.25}},{t2-0.2:.3f});')
        F.A(f'tl.to("#q{n}g",{{opacity:0,duration:0.2}},{ta-0.05:.3f});')
    else:
        F.A(f'tl.to("#q1g",{{opacity:0.3,duration:0.25}},{t2-0.2:.3f});')
        F.A(f'tl.to("#q1g",{{opacity:1,duration:0.25}},{te0-0.1:.3f});')
        F.A(f'tl.to("#m1f",{{scale:1,duration:0.9,ease:"power3.out"}},{t(21):.3f});'); F.S("whoosh-short", t(21), 0.25)
        F.A(f'tl.to("#q1g",{{opacity:0,scale:0.9,filter:"blur(10px)",duration:0.3}},{fin:.3f});')
    # anneau + chiffres
    H.append(f'<div class="grp" id="{p}e" style="opacity:0;z-index:12">'
             f'<svg style="position:absolute;left:{CX-240}px;top:{CY-250}px" width="480" height="480"><circle cx="240" cy="240" r="215" fill="rgba(3,23,12,.55)" stroke="rgba(255,255,255,.16)" stroke-width="22"/>'
             f'<circle id="{p}r" cx="240" cy="240" r="215" fill="none" stroke="{OR}" stroke-width="22" stroke-linecap="round" transform="rotate(-90 240 240)" pathLength="100" stroke-dasharray="100 120" stroke-dashoffset="100"/></svg>'
             f'<div id="{p}d2" style="position:absolute;left:{CX-150}px;top:{CY-170}px;width:300px;text-align:center;font-size:300px;font-weight:800;color:#fff;line-height:1;opacity:0">2</div>'
             f'<div id="{p}d1" style="position:absolute;left:{CX-150}px;top:{CY-170}px;width:300px;text-align:center;font-size:300px;font-weight:800;color:{OR};line-height:1;opacity:0">1</div></div>')
    F.A(f'tl.set("#{p}e",{{opacity:1}},{t2-0.3:.3f});')
    F.A(f'tl.fromTo("#{p}r",{{strokeDashoffset:100}},{{strokeDashoffset:0,duration:0.3,ease:"power2.out"}},{t2-0.25:.3f});')
    F.A(f'tl.to("#{p}r",{{strokeDashoffset:-100,duration:{ta-t2:.2f},ease:"none"}},{t2+0.05:.3f});')
    for d, td in (("d2", t2), ("d1", t1)):
        F.A(f'tl.fromTo("#{p}{d}",{{opacity:0,scale:1.8,filter:"blur(10px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.28,ease:"back.out(2)"}},{td-0.06:.3f});')
        F.A(f'tl.to("#{p}{d}",{{opacity:0,scale:0.6,filter:"blur(8px)",duration:0.2}},{(t1 if d=="d2" else ta)-0.18:.3f});')
        F.S("tic-chrono", td, 0.45)
    F.A(f'tl.to("#{p}e",{{opacity:0,duration:0.15}},{ta-0.02:.3f});')
    # réponse
    good, bad = ("#bV", "#bF") if rep == "V" else ("#bF", "#bV")
    halo = "#haloV" if rep == "V" else "#haloF"
    F.A(f'tl.to("{good}",{{scale:1.1,duration:0.12,ease:"power2.out"}},{ta-0.05:.3f});tl.to("{good}",{{scale:1.04,duration:0.3,ease:"back.out(3)"}},{ta+0.07:.3f});')
    F.A(f'tl.to("{bad}",{{opacity:0.25,scale:0.94,duration:0.25}},{ta:.3f});')
    F.A(f'tl.fromTo("{halo}",{{opacity:0}},{{opacity:1,duration:0.15,immediateRender:false}},{ta:.3f});')
    F.A(f'tl.to("{halo}",{{opacity:0.45,duration:0.5,yoyo:true,repeat:3}},{ta+0.2:.3f});')
    mot, colr = ("VRAI&nbsp;!", VERTV) if rep == "V" else ("FAUX&nbsp;!", "#ff3b30")
    H.append(f'<div id="{p}s" style="position:absolute;left:40px;width:1000px;top:{CY-150}px;text-align:center;font-size:270px;font-weight:800;color:{colr};line-height:1;'
             f'transform:rotate(-6deg);text-shadow:0 0 40px {colr}88, 0 10px 0 rgba(0,0,0,.35);opacity:0;z-index:13">{mot}</div>')
    F.A(f'tl.fromTo("#{p}s",{{opacity:0,scale:2.2,filter:"blur(14px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.3,ease:"back.out(1.8)",immediateRender:false}},{ta-0.06:.3f});')
    F.A(f'tl.set("#{p}s",{{filter:"none"}},{ta+0.26:.3f});')
    F.pousse_camera("#push", ta + 0.05, 0.035)
    F.S("ding-vrai" if rep == "V" else "buzzer-faux", ta, 0.5)
    # éclats aux couleurs du drapeau autour du tampon
    for k in range(9):
        a = k / 9 * 2 * math.pi; c = (VERTV, JAUNE, ROUGE)[k % 3]
        H.append(f'<div id="{p}z{k}" style="position:absolute;left:{CX-14}px;top:{CY-14}px;width:28px;height:28px;border-radius:{"50%" if k%2 else "4px"};background:{c};opacity:0;z-index:12"></div>')
        F.A(f'tl.fromTo("#{p}z{k}",{{opacity:1,x:0,y:0,scale:1}},{{opacity:0,x:{math.cos(a)*420:.0f},y:{math.sin(a)*300:.0f},scale:0.4,rotation:200,duration:0.8,ease:"power3.out",immediateRender:false}},{ta:.3f});')
    sortie(f"{p}q", te0 - 0.32)
    F.A(f'tl.to("#{p}h",{{opacity:0,y:-30,duration:0.2}},{te0-0.32:.3f});')
    F.A(f'tl.to("#{p}s",{{y:-790,scale:0.3,rotation:0,x:-330,duration:0.42,ease:"power3.inOut"}},{te0-0.3:.3f});')
    F.S("whoosh-short", te0 - 0.2, 0.25)
    bloc(f"{p}x", it["ex"], it.get("exsize", 96), top=345)
    it.update(p=p, te0=te0, ta=ta)
    F.A(f'tl.to("#{p}s",{{opacity:0,duration:0.2}},{fin:.3f});')
    sortie(f"{p}x", fin)

# ================================================================== ILLUSTRATIONS DES RÉPONSES
def ill(p, html): H.append(f'<div class="grp" id="{p}I">{html}</div>')
I = {it["p"]: it for it in ITEMS}

# 1 : (cartes de la question qui changent d'échelle) + pastille × 1,5
ill("i1", f'<div class="pill hid" id="a1k" style="left:420px;top:850px;font-size:80px;background:{JAUNE};color:{NUIT}">× 1,5</div>')
popin("#a1k", t(21)); fade_out("#a1k", I["i1"]["fin"])

# 2 : de Gaulle détouré + palettes 1940 + Brazzaville
ill("i2", f'<img class="cut" id="a2g" src="{IMG}degaulle.png" style="left:600px;top:820px;height:600px;opacity:0">' +
    Film.palettes_html("b1940", 4, 70, 980, w=125, h=190, fond_case="#021208", face="#0b4a26", texte=JAUNE) +
    f'<div class="pill hid" id="a2b" style="left:90px;top:1220px;font-size:54px;background:{VERT};color:#fff"><span style="{EMO}">📍</span> Brazzaville</div>')
cut_in("a2g", t(75), de_x=400, de_y=0)
F.A(f'tl.to("#a2g",{{scale:1.06,duration:3,ease:"none"}},{t(75)+0.5:.3f});')
F.A(f'tl.set("#b1940",{{opacity:0}},0);tl.set("#b1940",{{opacity:1}},{t(73)-0.25:.3f});')
F.palettes("b1940", "1940", t(73))
popin("#a2b", t(84))
fade_out("#i2I", I["i2"]["fin"])

# 3 : calendrier 30 juin -> 15 août (+ petit drapeau)
def page(pid, jour, mois, coul, left):
    return (f'<div id="{pid}" style="position:absolute;left:{left}px;top:900px;width:330px;height:400px;border-radius:30px;background:#fff;overflow:hidden;box-shadow:0 30px 60px rgba(0,0,0,.5);opacity:0">'
            f'<div style="height:100px;background:{coul};color:#fff;font-size:62px;font-weight:800;text-align:center;line-height:100px">{mois}</div>'
            f'<div style="font-size:220px;font-weight:800;color:{NUIT};text-align:center;line-height:290px">{jour}</div></div>')
ill("i3", page("a3a", "30", "JUIN", "#8a8fa8", 130) + page("a3b", "15", "AOÛT", VERT, 590) +
    f'<div id="a3z" style="position:absolute;left:110px;top:1080px;width:370px;height:20px;background:{ROUGE};border-radius:10px;transform:rotate(-28deg);transform-origin:0 50%;opacity:0"></div>'
    f'<div class="pill hid" id="a3k" style="left:145px;top:1320px;font-size:46px;background:#8a8fa8;color:#fff">Kinshasa</div>'
    f'<div class="pill hid" id="a3c" style="left:620px;top:1320px;font-size:46px;background:{VERT};color:#fff">Congo <img src="{IMG}congo-brazzaville.svg" style="height:34px;vertical-align:-4px;border-radius:4px"></div>')
popin("#a3a", t(101) - 0.1); popin("#a3b", t(106)); popin("#a3c", t(106) + 0.2, None)
F.A(f'tl.fromTo("#a3b",{{rotationY:-90}},{{rotationY:0,duration:0.5,ease:"back.out(1.6)",immediateRender:false}},{t(106):.3f});')
F.A(f'tl.fromTo("#a3z",{{opacity:1,scaleX:0}},{{opacity:1,scaleX:1,duration:0.3,ease:"power3.out",immediateRender:false}},{t(109):.3f});'); F.S("crayon-trace", t(109), 0.3)
popin("#a3k", t(113), None)
fade_out("#i3I", I["i3"]["fin"])

# 4 : photo du fleuve + colonne de profondeur 0 -> 220 m
ill("i4", photo("a4p", "fleuve.jpg", 0, 860, 1080, 560) +
    f'<div id="a4w" style="position:absolute;left:150px;top:880px;width:240px;height:520px;border-radius:24px;overflow:hidden;background:rgba(0,0,0,.35);border:4px solid rgba(255,255,255,.5);opacity:0">'
    f'<div id="a4l" style="position:absolute;left:0;top:0;width:100%;height:100%;background:linear-gradient(180deg,#3aa0ff,#0a2a8a 70%,#040c33);transform-origin:50% 0"></div></div>'
    f'<div id="a4n" style="position:absolute;left:440px;top:960px;font-size:200px;font-weight:800;color:#fff;line-height:1;opacity:0;white-space:nowrap;text-shadow:0 8px 30px rgba(0,0,0,.7)"><span id="a4c">0</span><span style="font-size:110px;color:{OR}"> m</span></div>'
    f'<div class="pill hid" id="a4b" style="left:460px;top:1220px;font-size:62px;background:{JAUNE};color:{NUIT}">N°1 mondial</div>')
photo_in("a4p", t(135), 4.5)
F.A(f'tl.to("#a4p",{{opacity:0.45,duration:0.4}},{t(143)-0.4:.3f});')
popin("#a4w", t(137) - 0.1); F.A(f'tl.fromTo("#a4l",{{scaleY:0.05}},{{scaleY:0.35,duration:0.8,ease:"power2.out",immediateRender:false}},{t(137):.3f});')
popin("#a4b", t(139))
popin("#a4n", t(143) - 0.2, None)
F.A(f'tl.to("#a4l",{{scaleY:1,duration:1.2,ease:"power3.out"}},{t(145)-0.5:.3f});')
F.compteur("a4c", t(145) - 0.5, 0, 220, 1.2)
fade_out("#i4I", I["i4"]["fin"])

# 5 : vraie photo de la Côte sauvage + Ponta Negra
ill("i5", photo("a5p", "pn2.jpg", 0, 860, 1080, 560) +
    f'<div class="pill hid" id="a5l" style="left:250px;top:1290px;font-size:66px;background:#fff;color:{NUIT}"><span style="{EMO}">⛵</span> PONTA NEGRA</div>'
    f'<div class="pill hid" id="a5c" style="left:330px;top:870px;font-size:44px;background:{VERT};color:#fff">Côte sauvage, Pointe-Noire</div>')
photo_in("a5p", t(164), 4.5)
popin("#a5c", t(166), None)
popin("#a5l", t(170))
fade_out("#i5I", I["i5"]["fin"])

# 6 : Franck Elemba (détouré) + 4e + Rio 2016
ill("i6", f'<img class="cut" id="a6e" src="{IMG}elemba.png" style="left:130px;top:830px;height:600px;opacity:0">'
    f'<div id="a6m" style="position:absolute;left:600px;top:950px;width:220px;height:220px;border-radius:50%;background:{ROUGE};color:#fff;font-size:150px;font-weight:800;text-align:center;line-height:220px;opacity:0;box-shadow:0 0 0 10px rgba(255,255,255,.25)">4<sup style="font-size:70px">e</sup></div>'
    f'<div class="pill hid" id="a6n" style="left:520px;top:1210px;font-size:54px;background:{JAUNE};color:{NUIT}">Franck Elemba</div>'
    f'<div class="pill hid" id="a6o" style="left:560px;top:1300px;font-size:46px;background:#fff;color:{NUIT}">Rio 2016 · poids</div>')
cut_in("a6e", t(208) + 0.1, de_x=-400, de_y=0)
F.A(f'tl.to("#a6e",{{scale:1.05,duration:4,ease:"none"}},{t(208)+0.6:.3f});')
popin("#a6n", t(215))
popin("#a6m", t(218), "impact-bass-1", 0.3, y=-200)
popin("#a6o", t(220), None)
fade_out("#i6I", I["i6"]["fin"])

# 7 : Brazza + Italie qui s'allume puis France
it_d, _ = silh(n10["ITA"]["geometry"], (6, 36, 19, 48), 42, 30, 300, 1110)
fr_d, _ = silh(n10["FRA"]["geometry"], (-6, 41, 10, 52), 46.5, 30, 760, 1080)
ill("i7", f'<svg width="1080" height="1920" style="position:absolute;left:0;top:0">'
    f'<defs><linearGradient id="git" x1="0" x2="1"><stop offset=".33" stop-color="#009246"/><stop offset=".33" stop-color="#fff"/><stop offset=".66" stop-color="#fff"/><stop offset=".66" stop-color="#ce2b37"/></linearGradient>'
    f'<linearGradient id="gfr" x1="0" x2="1"><stop offset=".33" stop-color="#0055a4"/><stop offset=".33" stop-color="#fff"/><stop offset=".66" stop-color="#fff"/><stop offset=".66" stop-color="#ef4135"/></linearGradient></defs>'
    f'<path id="a7i" d="{it_d}" fill="url(#git)" stroke="#fff" stroke-width="4" opacity="0"/>'
    f'<path id="a7f" d="{fr_d}" fill="url(#gfr)" stroke="#fff" stroke-width="4" opacity="0"/></svg>'
    f'<img class="cut" id="a7b" src="{IMG}brazza.png" style="left:470px;top:900px;height:430px;opacity:0">'
    f'<div class="pill hid" id="a7n" style="left:190px;top:1330px;font-size:50px;background:#fff;color:{NUIT}">Italie</div>'
    f'<div class="pill hid" id="a7m" style="left:690px;top:1330px;font-size:50px;background:#0055a4;color:#fff">France</div>'
    f'<div id="a7a" style="position:absolute;left:440px;top:1000px;font-size:150px;font-weight:800;color:{OR};opacity:0">→</div>')
F.A(f'tl.fromTo("#a7i",{{opacity:0,y:80}},{{opacity:1,y:0,duration:0.45,ease:"back.out(1.6)",immediateRender:false}},{t(240):.3f});'); F.S("whoosh-short", t(240), 0.25); popin("#a7n", t(242), None)
F.A(f'tl.fromTo("#a7i",{{filter:"brightness(1)"}},{{filter:"brightness(1.4) drop-shadow(0 0 30px #fff)",duration:0.3,yoyo:true,repeat:1,immediateRender:false}},{t(242):.3f});')
cut_in("a7b", t(242) + 0.15, de_x=0, de_y=200, son=None)
F.A(f'tl.to("#a7b",{{x:220,duration:0.8,ease:"power2.inOut"}},{t(243):.3f});')
F.A(f'tl.fromTo("#a7a",{{opacity:0,x:-80}},{{opacity:1,x:0,duration:0.35,ease:"power3.out",immediateRender:false}},{t(243):.3f});')
F.A(f'tl.fromTo("#a7f",{{opacity:0,y:80}},{{opacity:1,y:0,duration:0.45,ease:"back.out(1.6)",immediateRender:false}},{t(246):.3f});'); F.S("whoosh-short", t(246), 0.25); popin("#a7m", t(247), None)
F.A(f'tl.to("#a7b",{{opacity:0,duration:0.3}},{t(246)-0.2:.3f});')
fade_out("#i7I", I["i7"]["fin"])

# 8 : gorille barré -> vraies armoiries
ill("i8", f'<img class="cut" id="a8g" src="{IMG}gorille.png" style="left:340px;top:930px;width:400px;opacity:0">'
    f'<div id="a8z" style="position:absolute;left:380px;top:940px;width:320px;height:320px;opacity:0">'
    f'<div style="position:absolute;left:-10px;top:145px;width:340px;height:30px;border-radius:15px;background:{ROUGE};transform:rotate(45deg)"></div>'
    f'<div style="position:absolute;left:-10px;top:145px;width:340px;height:30px;border-radius:15px;background:{ROUGE};transform:rotate(-45deg)"></div></div>'
    f'<div id="a8h" style="position:absolute;left:190px;top:820px;width:700px;height:700px;border-radius:50%;background:radial-gradient(circle, rgba(252,209,22,.55), transparent 65%);opacity:0"></div>'
    f'<img id="a8a" src="{IMG}armoiries.png" style="position:absolute;left:300px;top:860px;width:480px;opacity:0;filter:drop-shadow(0 20px 30px rgba(0,0,0,.6))">')
popin("#a8g", t(268) - 0.25, None)
F.A(f'tl.fromTo("#a8z",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:0.22,ease:"back.out(2)",immediateRender:false}},{t(268):.3f});'); F.S("buzzer-faux", t(268), 0.2)
F.A(f'tl.to("#a8g,#a8z",{{opacity:0,scale:0.3,filter:"blur(10px)",duration:0.25}},{t(271)-0.25:.3f});')
popin("#a8h", t(271) - 0.1, None)
F.A(f'tl.fromTo("#a8a",{{opacity:0,scale:0.3,rotation:-12}},{{opacity:1,scale:1,rotation:0,duration:0.5,ease:"back.out(1.8)",immediateRender:false}},{t(271)-0.05:.3f});'); F.S("impact-bass-1", t(271), 0.3); F.S("sparkle", t(271) + 0.2, 0.25)
F.A(f'tl.to("#a8a",{{scale:1.08,duration:0.25,yoyo:true,repeat:1}},{t(273):.3f});')
F.A(f'tl.to("#a8h",{{rotation:180,duration:3,ease:"none"}},{t(271):.3f});')
fade_out("#i8I", I["i8"]["fin"])

# 9 : éléphant (forêt) + tortue luth (plage) en deux photos qui glissent
ill("i9", photo("a9e", "elephant.jpg", -40, 860, 620, 520, pos="40% 50%") + photo("a9t", "tortue.jpg", 500, 880, 620, 520) +
    f'<div class="pill hid" id="a9a" style="left:90px;top:1300px;font-size:46px;background:{VERT};color:#fff">forêt</div>'
    f'<div class="pill hid" id="a9b" style="left:680px;top:1300px;font-size:46px;background:#1d5fe0;color:#fff">Atlantique</div>'
    f'<div class="pill hid" id="a9c" style="left:230px;top:850px;font-size:52px;background:{JAUNE};color:{NUIT}">seule aire marine protégée</div>')
photo_in("a9e", t(304), 4.0)
popin("#a9a", t(304) + 0.3, None)
photo_in("a9t", t(309), 3.0)
popin("#a9b", t(309) + 0.3, None); F.S("fleuve-eau", t(309), 0.15)
popin("#a9c", t(315))
fade_out("#i9I", I["i9"]["fin"])

# 10 : photo de forêt + jauge 65 %
ill("i10", photo("a10p", "foret.jpg", 0, 860, 1080, 560) +
    f'<div id="a10g" style="position:absolute;left:90px;top:1060px;width:820px;height:110px;border-radius:55px;background:rgba(0,0,0,.45);border:4px solid rgba(255,255,255,.6);overflow:hidden;opacity:0">'
    f'<div id="a10f" style="position:absolute;left:0;top:0;width:820px;height:100%;background:linear-gradient(90deg,#0d6b3a,{VERTV});transform-origin:0 50%"></div>'
    f'<div style="position:absolute;left:{820*0.25:.0f}px;top:0;width:6px;height:100%;background:{ROUGE}"></div></div>'
    f'<div class="pill hid" id="a10y" style="left:100px;top:1200px;font-size:44px;background:{ROUGE};color:#fff">¼ = faux</div>'
    f'<div id="a10n" style="position:absolute;left:440px;top:1190px;font-size:170px;font-weight:800;color:{OR};line-height:1;opacity:0;white-space:nowrap;text-shadow:0 8px 30px rgba(0,0,0,.7)"><span id="a10c">0</span> %</div>')
photo_in("a10p", t(340), 5.0)
F.A('tl.set("#a10f",{scaleX:0},0);')
popin("#a10g", t(342), None); popin("#a10y", t(343), None)
F.A(f'tl.to("#a10f",{{scaleX:0.667,duration:1.0,ease:"power3.out"}},{t(345):.3f});'); F.S("whoosh-short", t(345), 0.25)
popin("#a10n", t(349) - 0.2, None)
F.A(f'tl.to("#a10f",{{scaleX:0.65,duration:0.6,ease:"power2.inOut"}},{t(350)-0.3:.3f});')
F.compteur("a10c", t(350) - 0.4, 0, 65, 1.0)
fade_out("#i10I", I["i10"]["fin"])

# ================================================================== INTRO « VRAI OU FAUX 242 »
bloc("in1", [("Aujourd’hui,", 30), ("on", 32), ("change", 33), ("les", 34), ("règles&nbsp;!", 35, A)], 108, top=360)
sortie("in1", t(36) - 0.3)
H.append(f'<div class="grp" id="inT" style="opacity:0">'
         f'<div id="inDr" style="position:absolute;left:190px;top:470px;width:700px;height:467px;opacity:0"><img src="{IMG}congo-brazzaville.svg" style="width:700px;height:467px;border-radius:20px;opacity:.35"></div>'
         f'<div id="inB" style="position:absolute;left:0;width:1080px;top:420px;text-align:center;font-size:84px;font-weight:700;color:#fff">Bienvenue dans</div>'
         f'<div id="inV" style="position:absolute;left:0;width:1080px;top:560px;text-align:center;font-size:230px;font-weight:800;color:{VERTV};line-height:1;text-shadow:0 10px 0 rgba(0,0,0,.35)">VRAI</div>'
         f'<div id="inO" style="position:absolute;left:0;width:1080px;top:790px;text-align:center;font-size:120px;font-weight:800;color:{JAUNE};line-height:1">OU</div>'
         f'<div id="inF" style="position:absolute;left:0;width:1080px;top:920px;text-align:center;font-size:230px;font-weight:800;color:#ff3b30;line-height:1;text-shadow:0 10px 0 rgba(0,0,0,.35)">FAUX</div>'
         f'<div id="in2" style="position:absolute;left:0;width:1080px;top:1150px;text-align:center;font-size:200px;font-weight:800;color:{JAUNE};line-height:1;text-shadow:0 0 50px {JAUNE}aa">242</div></div>')
F.A(f'tl.set("#inT",{{opacity:1}},{t(36)-0.1:.3f});')
F.A(f'tl.fromTo("#inDr",{{opacity:0,scale:1.4,rotation:-8}},{{opacity:1,scale:1,rotation:0,duration:0.6,ease:"power3.out",immediateRender:false}},{t(36)-0.05:.3f});')
F.A(f'tl.to("#inDr",{{skewY:3,duration:0.5,ease:"sine.inOut",yoyo:true,repeat:9}},{t(36)+0.6:.3f});')
F.A(f'tl.fromTo("#inB",{{opacity:0,y:-60,filter:"blur(10px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.32,ease:"back.out(1.6)",immediateRender:false}},{t(36)-0.05:.3f});')
for sel, ii in (("#inV", 38), ("#inO", 39), ("#inF", 40)):
    F.A(f'tl.fromTo("{sel}",{{opacity:0,scale:1.8,filter:"blur(14px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.3,ease:"back.out(2)",immediateRender:false}},{t(ii)-0.05:.3f});')
    F.S("impact-bass-1" if ii != 39 else "pop", t(ii), 0.25)
F.A(f'tl.fromTo("#in2",{{opacity:0,scale:0.2,rotation:-20}},{{opacity:1,scale:1,rotation:0,duration:0.45,ease:"back.out(2.4)",immediateRender:false}},{t(41)-0.05:.3f});')
F.impact_secousse("#cam", t(41) + 0.2, 14)
F.A(f'tl.to("#bV,#bF",{{opacity:1,scale:1,duration:0.3}},{t(30)-0.3:.3f});tl.to("#haloF",{{opacity:0,duration:0.2}},{t(30)-0.3:.3f});')
F.A(f'tl.to("#bV,#bF",{{scale:1.08,duration:0.2,yoyo:true,repeat:3}},{t(38):.3f});')
F.A(f'tl.to("#inT",{{opacity:0,y:-120,filter:"blur(12px)",duration:0.3,ease:"power2.in"}},{t(42)-0.35:.3f});')
bloc("in3", [("10", 42, A), ("affirmations,", 42.0)], 108, top=360)
ENT[-1] = (ENT[-1][0], t(42) + 0.22)
bloc("in4", [("2", 43, A), ("secondes", 44), ("chacune.", 45), ("|",), ("Compte", 46), ("tes", 46.5), ("points.", 47)], 108, top=480)
ENT[-2] = (ENT[-2][0], t(46) + 0.16)
H.append(f'<div class="emo hid" id="inS" style="left:390px;top:960px;width:300px;font-size:250px">⏱️</div>')
popin("#inS", t(43)); F.A(f'tl.to("#inS",{{rotation:12,duration:0.15,yoyo:true,repeat:9}},{t(43)+0.35:.3f});')
F.sons_en_rafale("tic-chrono", t(43) + 0.35, 4, 0.3, 0.3, 0.15)
sortie("in3", t(48) - 0.3); sortie("in4", t(48) - 0.3)
F.A(f'tl.to("#inS",{{opacity:0,scale:0.3,filter:"blur(10px)",duration:0.25}},{t(48)-0.3:.3f});')
bloc("in5", [("Et", 48), ("la", 49), ("dernière,", 50, A), ("|",), ("presque", 51), ("personne", 52), ("ne", 53), ("l’a&nbsp;!", 54, A)], 108, top=360)
H.append(f'<div class="grp" id="inD" style="opacity:0"><div class="emo" style="left:390px;top:930px;width:300px;font-size:250px">🏆</div>'
         f'<div class="pill" style="left:400px;top:1250px;font-size:60px;background:{JAUNE};color:{NUIT}">N°10</div></div>')
popin("#inD", t(50)); F.S("sparkle", t(50) + 0.1, 0.2)
F.A(f'tl.to("#inD",{{y:-14,duration:0.4,yoyo:true,repeat:3,ease:"sine.inOut"}},{t(50)+0.4:.3f});')
sortie("in5", t(56) - 0.55); F.A(f'tl.to("#inD",{{opacity:0,scale:0.3,filter:"blur(10px)",duration:0.25}},{t(56)-0.55:.3f});')

# ================================================================== PAUSE 5/10
bloc("pz1", [("Stop&nbsp;!", 175, A)], 150, top=330)
bloc("pz2", [("Tu", 176), ("es", 177), ("à", 178), ("combien", 178.5), ("sur", 179), ("cinq&nbsp;?", 180, A)], 100, top=520)
ENT[-3] = (ENT[-3][0], t(178) + 0.12)
H.append(f'<div id="pzN" style="position:absolute;left:0;width:1080px;top:880px;text-align:center;font-size:300px;font-weight:800;color:#fff;line-height:1;opacity:0;white-space:nowrap">'
         f'<span id="pzQ" style="color:{OR}">?</span><span style="font-size:180px">/5</span></div>')
H.append(f'<div id="pzC" style="position:absolute;left:150px;top:1220px;width:740px;height:180px;border-radius:90px;background:#fff;color:{NUIT};display:flex;align-items:center;justify-content:center;gap:26px;font-size:76px;font-weight:800;opacity:0;z-index:12">'
         f'<span style="{EMO};font-size:80px">💬</span>Écris-le !</div>')
F.coup_de_zoom("#push", t(175) - 0.1, 1.06)
F.A(f'tl.to("#push",{{scale:1,duration:0.4,ease:"power2.out"}},{t(175)+0.5:.3f});')
popin("#pzN", t(180), "pop")
F.A(f'tl.to("#pzQ",{{rotation:15,duration:0.2,yoyo:true,repeat:5}},{t(180)+0.3:.3f});')
popin("#pzC", t(185), "click", 0.35)
F.A(f'tl.to("#pzC",{{scale:1.06,duration:0.25,yoyo:true,repeat:3}},{t(185)+0.4:.3f});')
sortie("pz1", t(186) - 0.3); sortie("pz2", t(186) - 0.3)
bloc("pz3", [("La", 186), ("suite", 187), ("est", 188), ("plus", 189), ("dure&nbsp;!", 190, A)], 120, top=380)
H.append(f'<div class="emo hid" id="pzF" style="left:820px;top:350px;width:160px;font-size:140px">🔥</div>')
popin("#pzF", t(190), "impact-bass-1", 0.25)
F.A('tl.set("#bV,#bF",{opacity:1},0);')
F.A(f'tl.to("#bV,#bF",{{opacity:0.35,duration:0.3}},{t(175)-0.2:.3f});')
sortie("pz3", t(191) - 0.5)
F.A(f'tl.to("#pzN,#pzC,#pzF",{{opacity:0,scale:0.6,filter:"blur(10px)",duration:0.28}},{t(191)-0.5:.3f});')

# ================================================================== « LES TONTONS » et « DERNIÈRE »
bloc("tt", [("Les", 248), ("tontons,", 249, A), ("c’est", 250), ("pour", 252), ("vous&nbsp;!", 253, A)], 110, top=380)
H.append(f'<div class="emo hid" id="ttE" style="left:390px;top:960px;width:300px;font-size:250px">👴🏾</div>')
popin("#ttE", t(249)); F.A(f'tl.to("#ttE",{{rotation:-10,duration:0.25,yoyo:true,repeat:3}},{t(249)+0.4:.3f});')
sortie("tt", t(254) - 0.35); F.A(f'tl.to("#ttE",{{opacity:0,scale:0.3,duration:0.25}},{t(254)-0.35:.3f});')
bloc("dn", [("Dernière&nbsp;!", 320, A), ("|",), ("Pas", 321), ("de", 322), ("Google&nbsp;!", 323)], 130, top=360)
H.append(f'<div class="grp" id="dnE" style="opacity:0"><div class="emo" style="left:390px;top:950px;width:300px;font-size:250px">🔍</div>'
         f'<div style="position:absolute;left:380px;top:940px;width:320px;height:320px;border-radius:50%;border:24px solid {ROUGE}"></div>'
         f'<div style="position:absolute;left:370px;top:1085px;width:340px;height:26px;background:{ROUGE};transform:rotate(-45deg)"></div></div>')
F.A(f'tl.to("#bV,#bF",{{opacity:1,scale:1,duration:0.3}},{t(248)-0.3:.3f});tl.to("#bV,#bF",{{opacity:1,scale:1,duration:0.3}},{t(320)-0.3:.3f});tl.to("#haloV,#haloF",{{opacity:0,duration:0.2}},{t(248)-0.3:.3f});tl.to("#haloV,#haloF",{{opacity:0,duration:0.2}},{t(320)-0.3:.3f});')
F.S("roulement-tambour", t(320) - 0.2, 0.3)
popin("#dnE", t(321), "impact-bass-1", 0.3)
sortie("dn", t(324) - 0.35); F.A(f'tl.to("#dnE",{{opacity:0,scale:0.3,duration:0.25}},{t(324)-0.35:.3f});')

# ================================================================== FIN : score
F.A(f'tl.to("#bV,#bF,#haloV,#haloF",{{opacity:0,y:80,duration:0.35,ease:"power2.in"}},{t(351)-0.4:.3f});')
F.A(f'tl.to("#hudN",{{opacity:0,duration:0.3}},{t(351)-0.4:.3f});')
bloc("f1", [("Alors,", 351), ("ton", 352), ("score&nbsp;?", 353, A)], 130, top=330)
rows = [("10/10", "génie du Congo", VERTV, 354, 360), ("7 à 9", "très fort", JAUNE, 363, 366), ("moins de 7", "revois les épisodes", "#ff5148", 368, 371)]
H.append('<div class="grp" id="sb">' + "".join(
    f'<div id="sb{k}" style="position:absolute;left:80px;top:{700+k*190}px;width:900px;height:160px;border-radius:30px;background:rgba(0,0,0,.3);border:5px solid {c};display:flex;align-items:center;gap:30px;padding:0 36px;opacity:0">'
    f'<div style="font-size:84px;font-weight:800;color:{c};white-space:nowrap">{a}</div><div style="font-size:62px;font-weight:700;color:#fff;white-space:nowrap">{b}</div></div>'
    for k, (a, b, c, i0, i1) in enumerate(rows)) + '</div>')
for k, (a, b, c, i0, i1) in enumerate(rows):
    F.A(f'tl.fromTo("#sb{k}",{{opacity:0,x:-500,filter:"blur(14px)"}},{{opacity:1,x:0,filter:"blur(0px)",duration:0.36,ease:"back.out(1.5)",immediateRender:false}},{t(i0)-0.08:.3f});')
    F.A(f'tl.set("#sb{k}",{{filter:"none"}},{t(i0)+0.3:.3f});')
    F.A(f'tl.to("#sb{k}",{{scale:1.04,duration:0.18,yoyo:true,repeat:1}},{t(i1):.3f});')
    F.S("whoosh-short", t(i0) - 0.05, 0.2); F.S("ding-vrai" if k == 0 else "pop", t(i1), 0.22)
sortie("f1", t(375) - 0.35)
F.A(f'tl.to("#sb",{{opacity:0,y:-80,filter:"blur(10px)",duration:0.3}},{t(375)-0.35:.3f});')

# ================================================================== FIN : appel à l'action avec la photo de profil
bloc("f2", [("Écris", 375), ("ton", 376), ("score", 377, A), ("sur", 378), ("10", 379, A), ("et", 380), ("ta", 381), ("ville", 382, A), ("en", 383), ("commentaire&nbsp;!", 384)], 96, top=300)
H.append(f'<div id="fC" class="pill" style="left:300px;top:650px;font-size:58px;background:#fff;color:{NUIT};opacity:0;z-index:12"><span style="{EMO}">💬</span> 8/10 · Brazza</div>')
popin("#fC", t(384) - 0.1, "pop", 0.3)
# avatar
AX, AY, AR = 540, 1040, 190
H.append(f'<div class="grp" id="av" style="z-index:12">'
         f'<div id="avR" style="position:absolute;left:{AX-AR-22}px;top:{AY-AR-22}px;width:{2*AR+44}px;height:{2*AR+44}px;border-radius:50%;'
         f'background:conic-gradient({VERT} 0 33%, {JAUNE} 0 66%, {ROUGE} 0 100%);opacity:0"></div>'
         f'<div id="avP" style="position:absolute;left:{AX-AR}px;top:{AY-AR}px;width:{2*AR}px;height:{2*AR}px;border-radius:50%;overflow:hidden;border:8px solid {NUIT};opacity:0">'
         f'<img src="{IMG}profil.jpg" style="width:100%;height:100%;object-fit:cover"></div>'
         f'<div id="avN" style="position:absolute;left:0;width:1080px;top:{AY+AR+40}px;text-align:center;font-size:64px;font-weight:800;color:#fff;opacity:0">@leraconteur242</div>'
         f'<div id="avPlus" style="position:absolute;left:{AX-55}px;top:{AY+AR-60}px;width:110px;height:110px;border-radius:50%;background:{ROUGE};color:#fff;font-size:96px;font-weight:800;text-align:center;line-height:104px;opacity:0;border:6px solid #fff">+</div>'
         f'<div id="avOk" style="position:absolute;left:{AX-55}px;top:{AY+AR-60}px;width:110px;height:110px;border-radius:50%;background:{VERTV};color:#fff;font-size:80px;font-weight:800;text-align:center;line-height:104px;opacity:0;border:6px solid #fff">✓</div>'
         '</div>')
# trois boutons : s'abonner, partager, enregistrer
ICON_SHARE = '<svg width="96" height="96" viewBox="0 0 24 24"><path d="M14 4l7 7-7 7v-4c-5 0-8.5 1.6-11 5 1-5 4-10 11-11V4z" fill="#fff"/></svg>'
ICON_SAVE = '<svg width="90" height="90" viewBox="0 0 24 24"><path id="svB" d="M6 3h12v18l-6-4-6 4z" fill="none" stroke="#fff" stroke-width="2.4" stroke-linejoin="round"/></svg>'
ICON_SUB = '<svg width="96" height="96" viewBox="0 0 24 24"><circle cx="10" cy="8" r="4" fill="#fff"/><path d="M2 21c0-4.4 3.6-7 8-7s8 2.6 8 7z" fill="#fff"/><path d="M19 7v6M16 10h6" stroke="#fff" stroke-width="2.4"/></svg>'
BTN = [("cS", "S’abonner", ICON_SUB, ROUGE, 110, 385), ("cP", "Partager", ICON_SHARE, "#1d9bf0", 410, 387), ("cE", "Enregistrer", ICON_SAVE, "#d9a400", 710, 394)]
for bid, lab, ico, colr, x, ii in BTN:
    H.append(f'<div id="{bid}" style="position:absolute;left:{x}px;top:1395px;width:260px;height:250px;opacity:0;z-index:12;text-align:center">'
             f'<div id="{bid}c" style="margin:0 auto;width:170px;height:170px;border-radius:50%;background:rgba(255,255,255,.14);border:5px solid rgba(255,255,255,.5);display:flex;align-items:center;justify-content:center">{ico}</div>'
             f'<div style="font-size:50px;font-weight:800;color:#fff;margin-top:10px;white-space:nowrap">{lab}</div></div>')
H.append(f'<div class="emo hid" id="hand" style="left:0;top:0;width:150px;font-size:130px;z-index:15">👆🏾</div>')
H.append(f'<div id="fE" class="pill" style="left:260px;top:650px;font-size:52px;background:{JAUNE};color:{NUIT};opacity:0;z-index:12">L’épisode 8 arrive bientôt</div>')

ta0 = t(375) + 0.35
F.A(f'tl.fromTo("#avR",{{opacity:0,scale:0.2,rotation:-180}},{{opacity:1,scale:1,rotation:0,duration:0.6,ease:"back.out(1.6)",immediateRender:false}},{ta0:.3f});')
F.A(f'tl.fromTo("#avP",{{opacity:0,scale:0.2}},{{opacity:1,scale:1,duration:0.55,ease:"back.out(1.8)",immediateRender:false}},{ta0+0.05:.3f});')
F.A(f'tl.to("#avR",{{rotation:360,duration:{TOTAL-ta0:.2f},ease:"none"}},{ta0+0.6:.3f});')
popin("#avN", ta0 + 0.3, None); popin("#avPlus", ta0 + 0.4, "pop", 0.3)
F.S("whoosh", ta0, 0.35)
for bid, lab, ico, colr, x, ii in BTN:
    popin(f"#{bid}", ta0 + 0.2 + BTN.index((bid, lab, ico, colr, x, ii)) * 0.1, None)
# la main appuie sur chaque bouton, pile sur son mot
def tape(bid, x, ii, colr):
    tt = t(ii)
    hx, hy = x + 130 - 40, 1500
    F.A(f'tl.to("#hand",{{opacity:1,x:{hx},y:{hy},duration:0.35,ease:"power3.out"}},{tt-0.4:.3f});')
    F.A(f'tl.to("#hand",{{scale:0.82,duration:0.08}},{tt-0.04:.3f});tl.to("#hand",{{scale:1,duration:0.2,ease:"back.out(3)"}},{tt+0.06:.3f});')
    F.A(f'tl.to("#{bid}c",{{backgroundColor:"{colr}",borderColor:"#fff",scale:1.15,duration:0.15}},{tt:.3f});tl.to("#{bid}c",{{scale:1,duration:0.3,ease:"back.out(3)"}},{tt+0.15:.3f});')
    F.S("click", tt, 0.4)
    for k in range(6):
        a = -math.pi / 2 + (k - 2.5) * 0.45; c = (VERTV, JAUNE, ROUGE)[k % 3]
        H.append(f'<div id="{bid}k{k}" style="position:absolute;left:{x+130-12}px;top:1450px;width:24px;height:24px;border-radius:50%;background:{c};opacity:0;z-index:13"></div>')
        F.A(f'tl.fromTo("#{bid}k{k}",{{opacity:1,x:0,y:0}},{{opacity:0,x:{math.cos(a)*170:.0f},y:{math.sin(a)*170:.0f},duration:0.6,ease:"power3.out",immediateRender:false}},{tt:.3f});')
F.A(f'tl.set("#hand",{{x:540,y:1900}},0);')
tape("cS", 110, 385, ROUGE)
# le + devient ✓ (abonné)
F.A(f'tl.to("#avPlus",{{rotation:90,opacity:0,scale:0.4,duration:0.2}},{t(385)+0.05:.3f});')
F.A(f'tl.fromTo("#avOk",{{opacity:0,scale:0.4,rotation:-90}},{{opacity:1,scale:1,rotation:0,duration:0.3,ease:"back.out(2.5)",immediateRender:false}},{t(385)+0.15:.3f});'); F.S("ding-vrai", t(385) + 0.15, 0.3)
tape("cP", 410, 387, "#1d9bf0")
# flèches de partage qui s'envolent
for k in range(3):
    H.append(f'<div id="shr{k}" style="position:absolute;left:500px;top:1440px;opacity:0;z-index:13">{ICON_SHARE}</div>')
    F.A(f'tl.fromTo("#shr{k}",{{opacity:1,x:0,y:0,scale:0.6}},{{opacity:0,x:{(k-1)*260},y:-420,scale:1.1,duration:0.9,ease:"power2.out",immediateRender:false}},{t(387)+0.1+k*0.08:.3f});')
F.S("whoosh-short", t(387) + 0.1, 0.3)
tape("cE", 710, 394, "#d9a400")
F.A(f'tl.to("#svB",{{attr:{{fill:"#fff"}},duration:0.15}},{t(394):.3f});'); F.S("sparkle", t(394) + 0.1, 0.25)
F.A(f'tl.to("#hand",{{opacity:0,y:1900,duration:0.4,ease:"power2.in"}},{t(399):.3f});')
F.A(f'tl.to("#fC",{{opacity:0,y:-40,duration:0.2}},{t(400)-0.25:.3f});')
popin("#fE", t(400), "pop", 0.3)
F.A(f'tl.to("#fE",{{scale:1.05,duration:0.3,yoyo:true,repeat:3}},{t(400)+0.4:.3f});')
# sortie vers la signature : l'avatar remonte et rétrécit, le reste s'en va
tsig = t(405)
sortie("f2", tsig - 0.45)
F.A(f'tl.to("#fC,#cS,#cP,#cE,#fE,#avN,#avOk",{{opacity:0,y:-60,filter:"blur(10px)",duration:0.3}},{tsig-0.45:.3f});')
F.A(f'tl.to("#av",{{y:-490,scale:0.62,transformOrigin:"540px 1040px",duration:0.6,ease:"power3.inOut"}},{tsig-0.45:.3f});')
H.append(f'<div class="grp" id="sig" style="z-index:14">'
         f'<div id="sg1" style="position:absolute;left:0;width:1080px;top:880px;text-align:center;font-size:96px;font-weight:700;color:#fff;opacity:0">Moi, le Raconteur,</div>'
         f'<div id="sg2" style="position:absolute;left:0;width:1080px;top:1010px;text-align:center;font-size:128px;font-weight:800;color:{JAUNE};line-height:1.05;opacity:0">je ne fais que<br>raconter&nbsp;!</div>'
         f'<div id="sg3" style="position:absolute;left:300px;top:1330px;width:480px;height:14px;border-radius:7px;background:linear-gradient(90deg,{VERT} 33%,{JAUNE} 33% 66%,{ROUGE} 66%);opacity:0"></div></div>')
F.A(f'tl.fromTo("#sg1",{{opacity:0,y:-60,filter:"blur(10px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.34,ease:"back.out(1.6)",immediateRender:false}},{tsig-0.05:.3f});')
F.A(f'tl.fromTo("#sg2",{{opacity:0,scale:1.6,filter:"blur(14px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.36,ease:"back.out(1.8)",immediateRender:false}},{t(408)-0.05:.3f});')
F.A(f'tl.set("#sg1,#sg2",{{filter:"none"}},{t(408)+0.4:.3f});')
F.A(f'tl.fromTo("#sg3",{{opacity:1,scaleX:0}},{{opacity:1,scaleX:1,duration:0.5,ease:"power3.out",immediateRender:false}},{t(410):.3f});')
F.impact_secousse("#cam", t(408) + 0.25, 12)
F.S("sparkle", t(412), 0.3)
F.A(f'tl.fromTo("#sig",{{scale:1}},{{scale:1.06,duration:{TOTAL-tsig:.2f},ease:"none",immediateRender:false}},{tsig:.3f});')
F.A(f'tl.to("#bg",{{filter:"brightness(1.35)",duration:0.5}},{t(408):.3f});')

# ================================================================== TRANSITIONS : bandes du drapeau
NB = 0
def drapeau(tt, sens=1):
    """Trois bandes diagonales vert / jaune / rouge traversent l'écran et le couvrent à mi-course (0,9 s)."""
    global NB; NB += 1; g = f"dr{NB}"
    H.append(f'<div id="{g}" style="position:absolute;left:-700px;top:-700px;width:2480px;height:3320px;transform:rotate(-32deg);z-index:56;opacity:0;pointer-events:none">'
             f'<div id="{g}a" style="position:absolute;left:0;top:0;width:2480px;height:1300px;background:{VERT}"></div>'
             f'<div id="{g}b" style="position:absolute;left:0;top:1300px;width:2480px;height:720px;background:{JAUNE}"></div>'
             f'<div id="{g}c" style="position:absolute;left:0;top:2020px;width:2480px;height:1300px;background:{ROUGE}"></div></div>')
    F.A(f'tl.set("#{g}",{{opacity:1}},{tt:.3f});')
    for k, s in enumerate("abc"):
        F.A(f'tl.fromTo("#{g}{s}",{{x:{-2600*sens}}},{{x:0,duration:0.5,ease:"power3.in",immediateRender:false}},{tt+k*0.06:.3f});')
        F.A(f'tl.to("#{g}{s}",{{x:{2600*sens},duration:0.5,ease:"power3.out"}},{tt+0.62+k*0.06:.3f});')
    F.A(f'tl.set("#{g}",{{opacity:0}},{tt+1.35:.3f});')
    F.S("whoosh", tt + 0.4, 0.45); F.S("drapeau-papiers-vent", tt + 0.3, 0.2)
# 1 -> intro : les lumières du plateau s'allument d'un coup
F.eclair_blanc(t(30) - 0.35)
F.A(f'tl.fromTo("#spot0,#spot1,#spot2",{{opacity:0.5}},{{opacity:1,duration:0.3,immediateRender:false}},{t(30)-0.3:.3f});')
F.S("whoosh-impact", t(30) - 0.35, 0.35)
F.iris(t(56) - 0.95, JAUNE, NUIT, cx=540, cy=1000)                     # intro -> 2
drapeau(t(85) - 1.15)                                                   # 2 -> 3
drapeau(t(116) - 1.15, -1)                                              # 3 -> 4
F.A(f'tl.fromTo("#push",{{x:0,filter:"blur(0px)"}},{{x:-90,filter:"blur(10px)",duration:0.22,ease:"power3.in",immediateRender:false}},{t(147)-0.5:.3f});')
F.A(f'tl.to("#push",{{x:0,filter:"blur(0px)",duration:0.35,ease:"power3.out"}},{t(147)-0.28:.3f});')
F.A(f'tl.set("#push",{{filter:"none"}},{t(147)+0.1:.3f});'); F.S("whoosh", t(147) - 0.35, 0.4)   # 4 -> 5
F.iris(t(191) - 0.95, VERT, NUIT2, cx=540, cy=1050)                      # pause -> 6
drapeau(t(223) - 1.15)                                                  # 6 -> 7
F.grille_de_carres(t(248) - 1.0, JAUNE, cote=180, z=55)                 # 7 -> tontons
drapeau(t(275) - 1.15, -1)                                              # 8 -> 9
F.iris(t(320) - 0.95, ROUGE, NUIT, cx=540, cy=900)                      # 9 -> dernière
F.S("riser", t(351) - 0.8, 0.3); F.eclair_blanc(t(351) - 0.3)           # 10 -> fin

# ================================================================== MOUVEMENTS CONTINUS
F.camera("#cam", 0, TOTAL, 1.0, 1.06, 0.4)
F.A(f'tl.fromTo("#sol",{{y:0}},{{y:-120*40,duration:{TOTAL},ease:"none"}},0);')
F.A(f'tl.fromTo("#ruban",{{x:0}},{{x:-700,duration:{TOTAL},ease:"none"}},0);')
for k in range(3):
    a = (24, -24, 0)[k]
    F.A(f'tl.fromTo("#spot{k}",{{rotation:{a-14}}},{{rotation:{a+14},duration:{2.6+k*0.7:.1f},ease:"sine.inOut",yoyo:true,repeat:{int(TOTAL/(2.6+k*0.7))},immediateRender:false}},0);')
for k in range(len(BK)):
    F.A(f'tl.fromTo("#bk{k}",{{x:0,y:0}},{{x:{(-1)**k*60},y:{-40-(k*13)%50},duration:{3+k%4},ease:"sine.inOut",yoyo:true,repeat:{int(TOTAL/(3+k%4))},immediateRender:false}},0);')
F.A(f'tl.fromTo("#bV,#bF",{{y:0}},{{y:-8,duration:0.9,ease:"sine.inOut",yoyo:true,repeat:{int((t(351)-0.5)/0.9)-2},immediateRender:false}},0);')
F.A(f'tl.fromTo("#hudT",{{scale:1}},{{scale:1.05,duration:1.2,ease:"sine.inOut",yoyo:true,repeat:{int(TOTAL/1.2)},immediateRender:false}},0);')

for sel, tt in ENT:
    F.A(f'tl.fromTo("{sel}",{{opacity:0,y:-60,filter:"blur(10px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.32,ease:"back.out(1.6)",immediateRender:false}},{tt-0.05:.3f});')
    F.A(f'tl.set("{sel}",{{filter:"none"}},{tt+0.3:.3f});')

H.append('</div></div>')
F.html("\n".join(H))
print(F.ecrire(HERE, polices=("Barlow+Condensed:wght@600;700;800",)))
