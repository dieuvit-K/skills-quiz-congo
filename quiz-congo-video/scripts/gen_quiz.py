# Étape IMAGE : écrit index.html + compositions/film.html + audio/sfx.json à partir du quiz et de la timeline.
# Usage : python gen_quiz.py <quiz.json> <dossier_video>
import json, os, sys
SK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SK)
sys.path.insert(0, os.path.expanduser("~/.claude/skills/video-plan-continu/scripts"))
from gestes import Film
from quiz_lib import charger, sections, ev, LETTRES

QUIZ, HERE = sys.argv[1], sys.argv[2]
Q = charger(QUIZ)
SEC = dict(sections(Q))
TL = json.load(open(os.path.join(HERE, "audio", "timeline.json"), encoding="utf-8"))
CARTE = json.load(open(os.path.join(SK, "..", "assets", "congo-path.json"), encoding="utf-8"))
TOTAL, C, CD = TL["total"], TL["clips"], TL["cd"]
EP = Q["episode"]

VERT, JAUNE, ROUGE, ORANGE, OR = "#0a8f3c", "#ffd21f", "#e3262e", "#ef7d14", "#e0a800"
CREME, NUIT, ENCRE = "#f6f1e4", "#05261a", "#10241a"
NIV = {"FACILE": VERT, "MOYEN": OR, "DIFFICILE": ORANGE, "EXPERT": ROUGE}
EVT, PHASES = [], []          # moments animés et zones à « faire vivre » (anti-figé)

def P(s, pid):
    p = C[s]["parts"][pid]; return round(C[s]["t0"] + p["t0"], 3), round(C[s]["t0"] + p["t1"], 3)
def has(s, pid): return pid in C[s]["parts"]
def TEND(s): return round(C[s]["t0"] + C[s]["dur"], 3)

F = Film(total=TOTAL, fond=CREME)
F.style(f"""
  .abs {{ position:absolute; }}
  .grp {{ position:absolute; left:0; top:0; width:1080px; height:1920px; opacity:0; }}
  .ln {{ position:absolute; left:70px; width:860px; font-weight:900; line-height:1.12; letter-spacing:-0.01em; }}
  .ln .w {{ display:inline-block; }}
  .pill {{ position:absolute; display:flex; align-items:center; gap:14px; padding:14px 26px; border-radius:40px; font-weight:900; white-space:nowrap; }}
  .row {{ position:absolute; left:70px; width:830px; height:122px; border-radius:30px; display:flex; align-items:center; gap:26px;
          padding:0 26px; background:#ffffff; color:{ENCRE}; font-weight:800; box-shadow:0 14px 30px rgba(16,36,26,.12); border:3px solid rgba(16,36,26,.06); }}
  .row .lt {{ flex:none; width:80px; height:80px; border-radius:22px; display:flex; align-items:center; justify-content:center; font-size:48px; font-weight:900; }}
  .row .tx {{ flex:1; white-space:nowrap; overflow:hidden; padding-right:80px; }}
  .row .ck {{ position:absolute; right:22px; top:26px; width:70px; height:70px; border-radius:50%; background:{JAUNE}; display:flex; align-items:center; justify-content:center; opacity:0; }}
  .chip {{ position:absolute; padding:16px 30px; border-radius:24px; font-weight:900; font-size:46px; white-space:nowrap; }}
  .big {{ position:absolute; font-weight:900; text-align:center; width:1080px; left:0; }}
  .glow {{ position:absolute; border-radius:50%; filter:blur(90px); }}
""")
F.html(f'''
<div id="bgL" class="abs" style="left:0;top:0;width:1080px;height:1920px;background:{CREME};overflow:hidden">
  <div id="gl1" class="glow" style="left:-260px;top:-200px;width:820px;height:820px;background:rgba(10,143,60,.20)"></div>
  <div id="gl2" class="glow" style="left:560px;top:620px;width:760px;height:760px;background:rgba(255,210,31,.26)"></div>
  <div id="gl3" class="glow" style="left:-200px;top:1300px;width:820px;height:820px;background:rgba(227,38,46,.14)"></div>
</div>
<div id="bgD" class="abs" style="left:0;top:0;width:1080px;height:1920px;background:{NUIT};opacity:0;overflow:hidden">
  <div id="gd1" class="glow" style="left:-300px;top:-260px;width:900px;height:900px;background:rgba(10,143,60,.45)"></div>
  <div id="gd2" class="glow" style="left:520px;top:900px;width:820px;height:820px;background:rgba(255,210,31,.16)"></div>
  <div id="gd3" class="glow" style="left:-260px;top:1350px;width:760px;height:760px;background:rgba(227,38,46,.20)"></div>
</div>
<div class="abs" style="left:0;top:0;width:1080px;height:12px;background:linear-gradient(90deg,{VERT} 0 33%,{JAUNE} 33% 66%,{ROUGE} 66%);z-index:45"></div>
''')
for g, a, b in (("#gl1", 120, 80), ("#gl2", -140, -90), ("#gl3", 160, -120), ("#gd1", 140, 90), ("#gd2", -160, -80), ("#gd3", 120, -140)):
    F.A(f'tl.fromTo("{g}",{{x:0,y:0}},{{x:{a},y:{b},duration:{TOTAL/4:.2f},ease:"sine.inOut",yoyo:true,repeat:3}},0);')

def esc(s): return s.replace(" ?", "&nbsp;?").replace(" !", "&nbsp;!").replace(" :", "&nbsp;:").replace("...", "…")

def ligne(id_, texte, t0, t1, top, size, color, accents=(), extra="", center=False):
    mots = esc(texte).split()
    acc = set(i for i, w in enumerate(mots) if any(w.replace("&nbsp;?", "").replace("&nbsp;!", "").strip(",.") == a.strip(",.") for a in accents)) if accents and isinstance(next(iter(accents)), str) else set(accents)
    spans = []
    for k, w in enumerate(mots):
        col = (JAUNE if color == "#ffffff" else VERT) if k in acc else color
        spans.append(f'<span class="wm"><span class="w" id="{id_}w{k}" style="color:{col}">{w}</span></span> ')
    al = "text-align:center;" if center else ""
    F.html(f'<div class="ln" id="{id_}" style="top:{top}px;font-size:{size}px;color:{color};{al}{extra}">{"".join(spans)}</div>')
    t1 = max(t0, t1 - 0.25)
    for k in range(len(mots)):
        tt = t0 + (t1 - t0) * (k / max(1, len(mots) - 1))
        F.mot_masque(f"#{id_}w{k}", tt)
    return mots, acc

def sortie(sel, t):
    F.A(f'tl.to("{sel}",{{opacity:0,y:-70,filter:"blur(12px)",duration:0.26,ease:"power2.in"}},{t:.3f});')
    F.A(f'tl.set("{sel}",{{filter:"none"}},{t+0.3:.3f});'); EVT.append(t)

def pin(sel, t): F.pin(sel, t); EVT.append(t)

CHECK = '<svg width="44" height="44" viewBox="0 0 24 24"><path d="M4 12.5l5 5L20 6.5" fill="none" stroke="#05261a" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
LETCOL = [(VERT, "#fff"), (OR, NUIT), (ROUGE, "#fff"), (ENCRE, "#fff")]

F.html('<div id="cam" class="abs" style="left:0;top:0;width:1080px;height:1920px;transform-origin:540px 960px">')

# ------------------------------------------------------------------ la carte (vrai tracé), objet qui revient
W_, H_ = CARTE["w"], CARTE["h"]
bx, by = CARTE["bzv"]; px, py = CARTE["pnr"]
KX = (bx - px) / (15.2832 - 11.8635); KY = (by - py) / (-4.2634 + 4.7761)
def geo(lat, lon): return bx + (lon - 15.2832) * KX, by + (lat + 4.2634) * KY
pts_vis = []
for n, q in enumerate(Q["questions"], 1):
    v = q.get("visuel", {})
    if v.get("type") == "carte":
        for k, p in enumerate(v["points"]):
            pts_vis.append((n, k, geo(p["lat"], p["lon"]), p))
pins_svg = "".join(f'<g transform="translate({x:.1f},{y:.1f})"><g id="pin{n}_{k}" opacity="0"><circle id="pr{n}_{k}" r="30" fill="none" stroke="#ffffff" stroke-width="6"/>'
                   f'<path d="M0,0 C-34,-44 -34,-92 0,-92 C34,-92 34,-44 0,0 Z" fill="{ROUGE}" stroke="#ffffff" stroke-width="6"/><circle cy="-62" r="12" fill="#ffffff"/></g></g>'
                   for n, k, (x, y), p in pts_vis)
lignes_svg = ""
for n, q in enumerate(Q["questions"], 1):
    v = q.get("visuel", {})
    if v.get("type") == "carte" and v.get("ligne") and len(v["points"]) >= 2:
        d = " L".join(f"{geo(p['lat'], p['lon'])[0]:.1f},{geo(p['lat'], p['lon'])[1]:.1f}" for p in v["points"])
        lignes_svg += f'<path id="li{n}" d="M{d}" fill="none" stroke="#ffffff" stroke-width="12" stroke-linecap="round" stroke-dasharray="2000" stroke-dashoffset="2000"/>'
        x0, y0 = geo(v["points"][0]["lat"], v["points"][0]["lon"])
        lignes_svg += f'<circle id="tr{n}" cx="{x0:.1f}" cy="{y0:.1f}" r="16" fill="#ffffff" stroke="{ENCRE}" stroke-width="5" opacity="0"/>'
F.html(f'''
<div id="mapw" class="abs" style="left:190px;top:720px;width:700px;height:820px;opacity:0;transform-origin:350px 410px">
 <svg id="mapsvg" width="700" height="820" viewBox="0 0 {W_} {H_}" style="overflow:visible;transform-origin:50% 50%">
  <defs><linearGradient id="flag" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{VERT}"/><stop offset="0.43" stop-color="{VERT}"/><stop offset="0.43" stop-color="{JAUNE}"/>
    <stop offset="0.60" stop-color="{JAUNE}"/><stop offset="0.60" stop-color="{ROUGE}"/><stop offset="1" stop-color="{ROUGE}"/></linearGradient></defs>
  <path id="mapEx" d="{CARTE["d"]}" transform="translate(0,22)" fill="#0b3b25" opacity="0"/>
  <path id="mapFill" d="{CARTE["d"]}" fill="url(#flag)" opacity="0"/>
  <path id="mapLine" d="{CARTE["d"]}" fill="none" stroke="{ENCRE}" stroke-width="6" stroke-linejoin="round" stroke-dasharray="5200" stroke-dashoffset="5200"/>
  <circle id="dBzv" cx="{bx:.1f}" cy="{by:.1f}" r="15" fill="#ffffff" stroke="{ENCRE}" stroke-width="6" opacity="0"/>
  {lignes_svg}{pins_svg}
 </svg>
</div>''')
CARTE_POS = (-30, 40, 0.86)   # position de la carte pendant une explication
MAPC = (540, 1130)   # centre de la carte à l'écran (x=0, y=0, échelle 1)
def map_to(t, x, y, s, d=0.7, op=1):
    F.A(f'tl.to("#mapw",{{x:{x},y:{y},scale:{s},opacity:{op},duration:{d},ease:"power3.inOut"}},{t:.3f});'); EVT.append(t)
def ecran(svgx, svgy, x, y, s):
    return MAPC[0] + (svgx * 700 / W_ - 350) * s + x, MAPC[1] + (svgy * 820 / H_ - 410) * s + y

# =================================================================== INTRO
s = "intro"
F.html('<div id="g0" class="grp">')
a0, a1 = P(s, "accroche")
ligne("i1", ev(Q["accroche"]["question"])[0], a0, a1, 330, 96, ENCRE, accents=Q["accroche"].get("mots_cles", ()))
tp0, tp1 = P(s, "piege")
F.html(f'<div id="stamp" class="abs" style="left:120px;top:900px;padding:26px 46px;border:8px solid {ROUGE};border-radius:26px;color:{ROUGE};font-size:84px;font-weight:900;transform:rotate(-6deg);opacity:0;background:rgba(255,255,255,.6)">{esc(Q["accroche"].get("tampon","ATTENTION, PIÈGE !"))}</div>')
b0, b1 = P(s, "bienvenue")
ligne("i2", f"Bienvenue dans l'épisode {EP}", b0, b0 + (b1 - b0) * 0.55, 330, 92, ENCRE, accents=(4,))
F.html(f'<div id="ttl" class="big" style="top:450px;font-size:118px;line-height:1;opacity:0"><span style="color:{VERT}">QUIZ</span> <span style="color:#d9a800">100&nbsp;%</span> <span style="color:{ROUGE}">CONGO</span></div>')
F.A('tl.set("#lv0,#lv1,#lv2,#lv3,#lv4",{opacity:0,scaleY:0},0);')
for k, col in enumerate([VERT, VERT, OR, ORANGE, ROUGE]):
    h = 120 + k * 70
    F.html(f'<div id="lv{k}" class="abs" style="left:{90+k*170}px;top:{1560-h}px;width:140px;height:{h}px;border-radius:26px 26px 10px 10px;background:{col};transform-origin:50% 100%;color:{"#fff" if k in (0,1,4) else NUIT};font-size:64px;font-weight:900;display:flex;justify-content:center;padding-top:16px">{k+1}</div>')
F.html(f'<div id="lvt" class="big" style="top:1590px;font-size:50px;color:{ENCRE};opacity:0">de plus en plus dur</div>')
c0, c1 = P(s, "cinq")
ligne("i3", "5 questions,", c0, c0 + 0.5, 330, 108, ENCRE, accents=(0,))
k0, k1 = P(s, "comptez"); x0, x1 = P(s, "triche")
ligne("i4", "Comptez vos points…", k0, k1, 330, 100, ENCRE, accents=(2,))
ligne("i5", "et ne trichez pas !", x0, x1, 460, 100, ROUGE)
F.html('</div>')
F.A('tl.set("#g0",{opacity:1},0);'); F.S("whoosh-short", 0.25, 0.3)
F.A(f'tl.fromTo("#stamp",{{opacity:0,scale:2.2,rotation:-16}},{{opacity:1,scale:1,rotation:-6,duration:0.3,ease:"back.out(2)",immediateRender:false}},{tp0-0.05:.3f});')
F.impact_secousse("#cam", tp0 + 0.25); EVT.append(tp0)
sortie("#i1,#stamp", b0 - 0.3)
F.A(f'tl.set("#mapw",{{opacity:1,scale:0.9,x:0,y:30}},{b0-0.2:.3f});')
F.A(f'tl.to("#mapLine",{{strokeDashoffset:0,duration:1.6,ease:"power2.inOut"}},{b0-0.2:.3f});')
F.A(f'tl.to("#mapEx",{{opacity:0.55,duration:0.5}},{b0+1.0:.3f});')
F.A(f'tl.to("#mapFill",{{opacity:1,duration:0.5,ease:"power2.out"}},{b0+1.3:.3f});')
F.A(f'tl.to("#mapLine",{{stroke:"#0b3b25",duration:0.4}},{b0+1.3:.3f});')
F.S("sparkle", b0 + 1.4, 0.25); EVT += [b0 + 0.4, b0 + 1.0, b0 + 1.4]
F.A(f'tl.set("#dBzv",{{opacity:1}},{b0+1.8:.3f});'); F.pop("#dBzv", b0 + 1.8)
tt = b0 + (b1 - b0) * 0.55
sortie("#i2", tt - 0.3)
F.A(f'tl.fromTo("#ttl",{{opacity:0,scale:1.5,filter:"blur(14px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.34,ease:"back.out(1.8)",immediateRender:false}},{tt-0.05:.3f});')
F.A(f'tl.set("#ttl",{{filter:"none"}},{tt+0.35:.3f});'); F.S("impact-bass-1", tt + 0.2, 0.3); EVT.append(tt)
map_to(tt + 0.3, 0, 60, 0.86, 1.2)
sortie("#ttl", c0 - 0.3)
map_to(c0 - 0.3, 260, -200, 0.32, 0.6, 0)
for k in range(5):
    F.A(f'tl.fromTo("#lv{k}",{{scaleY:0,opacity:0}},{{scaleY:1,opacity:1,duration:0.42,ease:"back.out(1.6)",immediateRender:false}},{c0+0.4+k*0.12:.3f});')
F.sons_en_rafale("pop", c0 + 0.4, 5, 0.12, 0.3, 0.18)
F.A(f'tl.fromTo("#lvt",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.32,immediateRender:false}},{c0+1.0:.3f});')
sortie("#i3", k0 - 0.3)
sortie("#i4,#i5", TEND(s) + 0.15)
for k in range(5):
    F.A(f'tl.to("#lv{k}",{{y:-1400,opacity:0,duration:0.5,ease:"power3.in"}},{TEND(s)+0.1+k*0.05:.3f});')
F.A(f'tl.to("#lvt",{{opacity:0,duration:0.2}},{TEND(s)+0.1:.3f});'); F.S("whoosh", TEND(s) + 0.3, 0.4)
F.A(f'tl.set("#g0",{{opacity:0}},{TEND(s)+0.7:.3f});')
PHASES += [(0.3, b0 - 0.3, "#i1"), (b0 + 2.2, c0 - 0.3, "#mapsvg"), (c0 + 1.2, TEND(s), "#lv0,#lv1,#lv2,#lv3,#lv4")]

# =================================================================== QUESTIONS
ROWY = [790, 932, 1074, 1216]
SCORE_T = []
def taille_q(txt):
    n = len(txt)
    return 104 if n <= 32 else 88 if n <= 48 else 76 if n <= 62 else 68 if n <= 76 else 62

def visuel_html(n, v):
    global EVT, PHASES
    t = v.get("type"); puces = v.get("puces", [])
    if t == "nombre":
        txt_a = f'{v["a"]:,}'.replace(",", " ") + v.get("suffixe", "")
        fs = 330 if len(txt_a) <= 3 else 230 if len(txt_a) <= 5 else 180
        F.html(f'<div id="vn{n}" class="abs" style="left:70px;top:600px;width:940px;font-size:{fs}px;font-weight:900;color:{JAUNE};line-height:1;white-space:nowrap;opacity:0"><span id="vc{n}">{v["de"]}</span></div>')
        if v.get("etiquette"):
            F.html(f'<div id="ve{n}" class="chip" style="left:70px;top:{620+fs}px;color:{NUIT};background:#ffffff;opacity:0">{esc(v["etiquette"])}</div>')
        y0 = 760 + fs
    elif t == "tableau":
        L = len(v["texte"]); w = min(170, int((940 - 14 * (L - 1)) / L)); left = int((1080 - (L * w + 14 * (L - 1))) / 2)
        F.html(f'<div id="vt{n}" class="abs" style="left:0;top:0;width:1080px;height:1920px;opacity:0">' +
               F.palettes_html(f"pb{n}", L, left, 640, w=w, h=int(w * 1.47), fond_case="#021a10", face="#0b3b25", texte="#ffffff") + '</div>')
        y0 = 980
    elif t == "carte":
        y0 = 560
        X, Y, S = CARTE_POS
        for k, p in enumerate(v["points"]):
            gx, gy = geo(p["lat"], p["lon"]); sx, sy = ecran(gx, gy, X, Y, S)
            w = 30 * len(p["nom"]) + 60
            cx = min(max(70, sx - w / 2), 1010 - w)
            cy = sy + 50 if (k % 2 == 0 or sy - 210 < 560) else sy - 210   # un nom sous l'épingle, le suivant au-dessus
            F.html(f'<div id="vp{n}_{k}" class="chip" style="left:{cx:.0f}px;top:{cy:.0f}px;color:{NUIT};background:{JAUNE};opacity:0">{esc(p["nom"])}</div>')
    else:
        y0 = 620
    for k, pu in enumerate(puces):
        col = (NUIT, JAUNE) if k % 2 == 0 else ("#ffffff", "rgba(255,255,255,.14)")
        top = (1420 + k * 120) if t == "carte" else (y0 + k * 140)
        F.html(f'<div id="vu{n}_{k}" class="chip" style="left:70px;top:{top}px;color:{col[0]};background:{col[1]};opacity:0">{esc(pu)}</div>')

def visuel_anim(n, v, rv, tfin):
    global EVT, PHASES
    r = f"r{n}"; t = v.get("type"); puces = v.get("puces", [])
    exs = [P(r, f"ex{k}") for k in range(10) if has(r, f"ex{k}")]
    t1 = rv + 1.0
    if t == "nombre":
        F.A(f'tl.fromTo("#vn{n}",{{opacity:0,y:60,filter:"blur(14px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.34,ease:"back.out(1.7)",immediateRender:false}},{t1:.3f});')
        F.A(f'tl.set("#vn{n}",{{filter:"none"}},{t1+0.36:.3f});')
        suf = v.get("suffixe", "")
        F.compteur(f"vc{n}", t1 + 0.35, v["de"], v["a"], 1.2, format_js=f"Math.round(v).toLocaleString('fr-FR').replace(/[\\u202f\\u00a0]/g,' ')+'{suf}'")
        EVT.extend([t1, t1 + 0.6, t1 + 1.2])
        if v.get("etiquette"): pin(f"#ve{n}", t1 + 1.6)
        F.A(f'tl.fromTo("#vn{n}",{{scale:1}},{{scale:1.1,duration:0.16,yoyo:true,repeat:1,immediateRender:false}},{t1+1.55:.3f});')
        F.S("impact-bass-1", t1 + 1.55, 0.25)
        PHASES.append((t1 + 1.8, tfin, f"#vn{n}"))
    elif t == "tableau":
        F.A(f'tl.fromTo("#vt{n}",{{opacity:0,y:80}},{{opacity:1,y:0,duration:0.35,ease:"power3.out",immediateRender:false}},{t1-0.05:.3f});')
        F.palettes(f"pb{n}", v["texte"], t1 + 0.1); EVT.extend([t1 + k * 0.3 for k in range(6)])
        PHASES.append((t1 + 1.8, tfin, f"#vt{n}"))
    elif t == "carte":
        X, Y, S = CARTE_POS
        map_to(t1 - 0.05, X, Y, S, 0.7, 1)
        F.A(f'tl.set("#dBzv",{{opacity:0}},{t1:.3f});')
        tp = t1 + 0.6
        for k, p in enumerate(v["points"]):
            F.A(f'tl.fromTo("#pin{n}_{k}",{{opacity:0,y:-300}},{{opacity:1,y:0,duration:0.42,ease:"bounce.out",immediateRender:false}},{tp:.3f});')
            F.S("thump", tp + 0.3, 0.32)
            F.A(f'tl.fromTo("#pr{n}_{k}",{{attr:{{r:20}},opacity:1}},{{attr:{{r:80}},opacity:0,duration:0.9,repeat:1,ease:"power2.out",immediateRender:false}},{tp+0.4:.3f});')
            pin(f"#vp{n}_{k}", tp + 0.3)
            tp += 0.9
        if v.get("ligne") and len(v["points"]) >= 2:
            F.A(f'tl.to("#li{n}",{{strokeDashoffset:0,duration:1.6,ease:"power2.inOut"}},{tp:.3f});')
            F.A(f'tl.set("#tr{n}",{{opacity:1}},{tp:.3f});')
            pts = [geo(p["lat"], p["lon"]) for p in v["points"]]
            dur = 1.6 / (len(pts) - 1); tt = tp
            for (xx, yy) in pts[1:]:
                F.A(f'tl.to("#tr{n}",{{attr:{{cx:{xx:.1f},cy:{yy:.1f}}},duration:{dur:.2f},ease:"none"}},{tt:.3f});'); tt += dur
            F.S("whoosh", tp + 0.3, 0.3); EVT.extend([tp, tp + 0.8, tp + 1.6])
        PHASES.append((t1 + 1.0, tfin, "#mapsvg"))
    # puces : une par phrase d'explication, sinon réparties
    for k in range(len(puces)):
        tk = exs[k][0] if k < len(exs) and exs[k][0] > t1 + 1.2 else t1 + 2.0 + k * 1.2
        pin(f"#vu{n}_{k}", tk)

def question(n, q):
    global EVT, PHASES
    qs, rs = f"q{n}", f"r{n}"
    t0 = C[qs]["t0"]; tq_end = TEND(qs)
    cd0, cdd = CD[str(n)]["t0"], CD[str(n)]["dur"]
    rv = P(rs, "lettre")[0]
    g = f"#g{n}"
    F.html(f'<div id="g{n}" class="grp">')
    niv = q.get("niveau", "FACILE"); col = NIV.get(niv, VERT)
    F.html(f'<div id="lv{n}x" class="pill" style="left:70px;top:290px;font-size:40px;color:{"#fff" if col in (VERT, ROUGE) else NUIT};background:{col}">QUESTION {n}/5 · {niv}</div>')
    an0, an1 = P(qs, "annonce")
    if len(q["annonce"].split()) > 3:
        ligne(f"in{n}", q["annonce"], an0, an1, 900, 100, ENCRE, accents=("expert", "EXPERT", "histoire"))
        sortie(f"#in{n}", P(qs, "question")[0] - 0.32)
    qe = ev(q["question"])[0]
    q0, q1 = P(qs, "question")
    mots, acc = ligne(f"qt{n}", qe, q0, q1, 380, taille_q(qe), ENCRE, accents=q.get("mots_cles", ()))
    osz = 50 if max(len(ev(c)[0]) for c in q["choix"]) <= 22 else 40 if max(len(ev(c)[0]) for c in q["choix"]) <= 28 else 34
    for k, c in enumerate(q["choix"]):
        bg, fg = LETCOL[k]
        F.html(f'<div class="row" id="o{n}{k}" style="top:{ROWY[k]}px;font-size:{osz}px"><div class="lt" style="background:{bg};color:{fg}">{LETTRES[k]}</div><div class="tx">{esc(ev(c)[0])}</div><div class="ck" id="ck{n}{k}">{CHECK}</div></div>')
    if has(qs, "relance"):
        r0, r1 = P(qs, "relance")
        ligne(f"te{n}", ev(q["relance"])[0], r0, r1, 1400, 54, ENCRE, extra="left:70px;width:850px;")
    F.html(f'''<div id="cd{n}" class="abs" style="left:70px;top:1380px;width:240px;height:240px;opacity:0">
      <svg width="240" height="240" viewBox="0 0 240 240"><circle cx="120" cy="120" r="100" fill="rgba(0,0,0,.25)" stroke="rgba(255,255,255,.15)" stroke-width="16"/>
      <circle id="cr{n}" cx="120" cy="120" r="100" fill="none" stroke="{JAUNE}" stroke-width="16" stroke-linecap="round" stroke-dasharray="628.3" stroke-dashoffset="0" transform="rotate(-90 120 120)"/></svg>
      {"".join(f'<div id="cn{n}_{k}" class="abs" style="left:0;top:0;width:240px;height:240px;display:flex;align-items:center;justify-content:center;font-size:130px;font-weight:900;color:#fff;opacity:0">{k}</div>' for k in range(1, 11))}
    </div>''')
    F.html(f'<div id="cl{n}" class="pill" style="left:340px;top:1400px;font-size:36px;color:{NUIT};background:{JAUNE};opacity:0">{esc(q.get("etiquette_rebours", "RÉFLÉCHISSEZ BIEN !"))}</div>')
    F.html(f'<div id="br{n}" class="pill" style="left:70px;top:1420px;font-size:52px;color:#fff;background:rgba(255,255,255,.10);border:3px solid rgba(255,255,255,.25);opacity:0">La bonne réponse est…</div>')
    visuel_html(n, q.get("visuel", {}))
    F.html('</div>')
    # --- animation
    F.A(f'tl.set("{g}",{{opacity:1}},{t0-0.4:.3f});')
    pin(f"#lv{n}x", t0 - 0.2)
    lets = []
    for k in range(4):
        tt = P(qs, f"opt{k}")[0]; lets.append(tt)
        F.A(f'tl.fromTo("#o{n}{k}",{{opacity:0,x:-160,filter:"blur(14px)"}},{{opacity:1,x:0,filter:"blur(0px)",duration:0.34,ease:"power3.out"}},{tt-0.08:.3f});')
        F.A(f'tl.set("#o{n}{k}",{{filter:"none"}},{tt+0.3:.3f});')
        F.S("whoosh-short", tt, 0.22); F.S("pop", tt + 0.12, 0.16); EVT.append(tt)
    for k in range(3):
        PHASES.append((lets[k] + 0.4, lets[k + 1] - 0.1, f"#o{n}{k}"))
    PHASES.append((lets[3] + 0.4, tq_end - 0.1, f"#o{n}0,#o{n}1,#o{n}2,#o{n}3"))
    PHASES.append((t0, q0 - 0.1, f"#lv{n}x"))
    PHASES.append((q0 + 0.3, P(qs, "opt0")[0] - 0.2, f"#qt{n}"))
    ti = tq_end - 0.15
    F.iris(ti, JAUNE, NUIT, cx=300, cy=1300); EVT += [ti, ti + 0.6, ti + 1.0]
    tsw = ti + 1.04
    F.A(f'tl.set("#bgD",{{opacity:1}},{tsw:.3f});')
    F.A(f'tl.set("#qt{n}",{{color:"#ffffff"}},{tsw:.3f});')
    for k in range(len(mots)):
        F.A(f'tl.set("#qt{n}w{k}",{{color:"{JAUNE if k in acc else "#ffffff"}"}},{tsw:.3f});')
    F.A(f'tl.set("#o{n}0,#o{n}1,#o{n}2,#o{n}3",{{backgroundColor:"rgba(255,255,255,0.08)",color:"#ffffff",borderColor:"rgba(255,255,255,0.18)",boxShadow:"0 0 0 rgba(0,0,0,0)"}},{tsw:.3f});')
    if has(qs, "relance"): F.A(f'tl.set("#te{n}",{{opacity:0}},{tsw:.3f});')
    F.A(f'tl.set("#cd{n}",{{opacity:1}},{tsw:.3f});')
    pin(f"#cl{n}", tsw + 0.1)
    v0, v1 = tsw + 0.05, cd0 + cdd
    nb = int(round(cdd))
    F.A(f'tl.fromTo("#cr{n}",{{strokeDashoffset:0}},{{strokeDashoffset:628.3,duration:{v1-v0:.2f},ease:"none",immediateRender:false}},{v0:.3f});')
    step = (v1 - v0) / nb
    for k in range(nb):
        val = nb - k; ts = v0 + k * step
        F.A(f'tl.fromTo("#cn{n}_{val}",{{opacity:0,scale:1.7,filter:"blur(10px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.28,ease:"back.out(2)",immediateRender:false}},{ts:.3f});')
        F.A(f'tl.set("#cn{n}_{val}",{{filter:"none"}},{ts+0.3:.3f});')
        F.A(f'tl.to("#cn{n}_{val}",{{opacity:0,scale:0.6,duration:0.16}},{ts+step-0.16:.3f});')
        F.S("click", ts, 0.38); F.S("thump", ts + 0.02, 0.18); EVT += [ts, ts + step / 2]
        F.A(f'tl.fromTo("#cd{n}",{{scale:1}},{{scale:1.14,duration:0.12,yoyo:true,repeat:1,ease:"power2.out",immediateRender:false}},{ts:.3f});')
        F.A(f'tl.fromTo("#o{n}0,#o{n}1,#o{n}2,#o{n}3",{{y:0}},{{y:-10,duration:0.14,yoyo:true,repeat:1,stagger:0.05,ease:"power2.out",immediateRender:false}},{ts+step/2:.3f});')
        if val == 1: F.A(f'tl.to("#cr{n}",{{stroke:"{ROUGE}",duration:0.2}},{ts:.3f});')
    F.A(f'tl.to("#cd{n},#cl{n}",{{opacity:0,scale:0.7,duration:0.24,ease:"power2.in"}},{v1:.3f});')
    pin(f"#br{n}", C[rs]["t0"] - 0.05)
    wait = rv - C[rs]["t0"]
    if wait > 0.5:
        F.A(f'tl.fromTo("#o{n}0,#o{n}1,#o{n}2,#o{n}3",{{x:0}},{{x:6,duration:0.08,yoyo:true,repeat:{int(wait/0.16)*2-1},ease:"sine.inOut",immediateRender:false}},{C[rs]["t0"]+0.3:.3f});')
        EVT += [C[rs]["t0"] + 0.3 + k * 0.4 for k in range(int(wait / 0.4))]
    F.S("riser", rv - 1.4, 0.25)
    ok = q["bonne"]
    F.A(f'tl.to("#o{n}{ok}",{{backgroundColor:"{VERT}",borderColor:"{JAUNE}",scale:1.05,x:0,duration:0.22,ease:"back.out(2)"}},{rv-0.04:.3f});')
    F.pop(f"#ck{n}{ok}", rv + 0.08, son=None)
    for k in range(4):
        if k != ok: F.A(f'tl.to("#o{n}{k}",{{opacity:0.28,x:0,scale:0.96,duration:0.25}},{rv:.3f});')
    F.A(f'tl.to("#br{n}",{{opacity:0,y:-40,duration:0.22}},{rv:.3f});')
    if n in (1, 5): F.impact_secousse("#cam", rv, 8)
    else: F.S("impact-bass-1", rv, 0.3)
    F.S("sparkle", rv + 0.15, 0.3); EVT += [rv, rv + 0.4]
    SCORE_T.append(round(rv + 0.1, 3))
    F.A(f'tl.to("#pg{n}",{{scaleX:1,duration:0.4,ease:"power3.out"}},{rv+0.1:.3f});')
    F.A(f'tl.fromTo("#scp",{{scale:1}},{{scale:1.18,duration:0.14,yoyo:true,repeat:1,immediateRender:false}},{rv+0.1:.3f});')
    tx = rv + 0.85
    sortie(f"#qt{n}", tx)
    for k in range(4):
        if k != ok: F.A(f'tl.to("#o{n}{k}",{{opacity:0,x:-200,filter:"blur(10px)",duration:0.3,ease:"power2.in"}},{tx+k*0.04:.3f});')
    F.A(f'tl.to("#o{n}{ok}",{{y:{380-ROWY[ok]},scale:1,duration:0.55,ease:"power3.inOut"}},{tx+0.1:.3f});')
    F.S("whoosh", tx + 0.2, 0.32)
    nxt = C[f"q{n+1}"]["t0"] - 0.95 if n < 5 else C["fin"]["t0"] - 1.5
    visuel_anim(n, q.get("visuel", {}), rv, nxt)
    return g

for n, q in enumerate(Q["questions"], 1):
    g = question(n, q)
    if n < 5:
        tm = C[f"q{n+1}"]["t0"] - 0.95
        mid = F.uid("mo")
        F.html(f'<div id="{mid}" class="abs" style="left:0;top:0;width:1080px;height:1920px;background:{CREME};z-index:55;clip-path:inset(380px 180px 1418px 70px round 30px);opacity:0"></div>')
        F.A(f'tl.set("#{mid}",{{opacity:1}},{tm-0.02:.3f});')
        F.A(f'tl.to("#{mid}",{{clipPath:"inset(400px 300px 1438px 190px round 30px)",duration:0.28,ease:"power3.in"}},{tm:.3f});')
        F.A(f'tl.to("#{mid}",{{clipPath:"inset(0px 0px 0px 0px round 0px)",duration:0.75,ease:"power2.inOut"}},{tm+0.28:.3f});')
        F.S("whoosh", tm + 0.4, 0.45); EVT += [tm, tm + 0.5]
        tsw = tm + 1.05
        F.A(f'tl.set("#bgD",{{opacity:0}},{tsw:.3f});')
        F.A(f'tl.set("{g}",{{opacity:0}},{tsw:.3f});')
        F.A(f'tl.to("#mapw",{{opacity:0,duration:0.01}},{tsw:.3f});')
        F.A(f'tl.to("#{mid}",{{opacity:0,duration:0.25}},{tsw+0.02:.3f});')
    else:
        F.A(f'tl.set("{g}",{{opacity:0}},{C["fin"]["t0"]-0.1:.3f});')
# toutes les épingles et lignes cachées en dehors de leur question
for n, k, _, _ in pts_vis:
    nxt = C[f"q{n+1}"]["t0"] if n < 5 else C["fin"]["t0"]
    F.A(f'tl.set("#pin{n}_{k}",{{opacity:0}},{nxt-0.1:.3f});')
for n, q in enumerate(Q["questions"], 1):
    if q.get("visuel", {}).get("ligne"):
        nxt = C[f"q{n+1}"]["t0"] if n < 5 else C["fin"]["t0"]
        F.A(f'tl.set("#li{n},#tr{n}",{{opacity:0}},{nxt-0.1:.3f});')

# =================================================================== FIN
s = "fin"; t6 = C[s]["t0"]
F.html('<div id="g6" class="grp">')
v0_, v1_ = P(s, "voila")
ligne("f1", "Et voilà !", v0_, v0_ + 0.6, 330, 110, "#ffffff", accents=(1,))
ligne("f2", "Combien sur 5 ?", v0_ + 0.8, v1_, 470, 110, "#ffffff", accents=(2,))
TIERS = [("5/5", "INCOLLABLE&nbsp;!", VERT, "#fff", "t5"), ("3 – 4/5", "BIEN JOUÉ&nbsp;!", JAUNE, NUIT, "t34"), ("&lt; 3/5", "ON APPREND&nbsp;!", ROUGE, "#fff", "t3")]
for k, (a, b, bg, fg, pid) in enumerate(TIERS):
    F.html(f'<div id="ti{k}" class="abs" style="left:70px;top:{760+k*190}px;width:840px;height:160px;border-radius:34px;background:{bg};color:{fg};display:flex;align-items:center;justify-content:space-between;padding:0 44px;font-weight:900;opacity:0"><span style="font-size:76px">{a}</span><span style="font-size:52px">{b}</span></div>')
F.html(f'''<div id="bub" class="abs" style="left:70px;top:560px;width:840px;height:330px;border-radius:44px;background:#ffffff;opacity:0;box-shadow:0 24px 50px rgba(0,0,0,.35)">
  <div class="abs" style="left:70px;top:300px;width:70px;height:70px;background:#ffffff;transform:rotate(45deg)"></div>
  <div class="abs" style="left:50px;top:44px;font-size:40px;font-weight:800;color:#6b7a70">Ton commentaire</div>
  <div id="bubt" class="abs" style="left:50px;top:110px;font-size:120px;font-weight:900;color:{VERT};white-space:nowrap;clip-path:inset(0 100% 0 0)">J'ai eu 5/5&nbsp;!</div></div>''')
for k, (lab, bg, fg) in enumerate((("COMMENTER", VERT, "#fff"), ("PARTAGER", JAUNE, NUIT))):
    F.html(f'<div id="bt{k}" class="abs" style="left:{70+k*440}px;top:1040px;width:400px;height:190px;border-radius:40px;background:{bg};color:{fg};font-size:46px;font-weight:900;display:flex;align-items:center;justify-content:center;opacity:0">{lab}</div>')
F.html(f'<div id="ami" class="chip" style="left:510px;top:1270px;color:#fff;background:rgba(255,255,255,.14);opacity:0">défie un ami&nbsp;!</div>')
F.html(f'<div id="fq" class="big" style="top:300px;font-size:82px;line-height:1;white-space:nowrap;opacity:0"><span style="color:{VERT}">QUIZ</span> <span style="color:{JAUNE}">100&nbsp;%</span> <span style="color:{ROUGE}">CONGO</span></div>')
for k, w in enumerate(["TON PAYS", "TES CONNAISSANCES", "TON DÉFI"]):
    F.html(f'<div id="fw{k}" class="big" style="top:{450+k*90}px;font-size:66px;color:#ffffff;opacity:0">{w}</div>')
F.html(f'<div id="sig" class="big" style="top:1440px;opacity:0"><div style="display:inline-block;padding:22px 60px;border-radius:40px;background:{VERT};border:6px solid {JAUNE};color:{JAUNE};font-size:96px;font-weight:900">LE RACONTEUR</div><div style="margin-top:22px;font-size:50px;color:#ffffff;font-weight:800">je ne fais que raconter</div></div>')
F.html('</div>')
F.volets(t6 - 1.5, NUIT, n=12); EVT += [t6 - 1.5, t6 - 0.8]
F.A(f'tl.set("#bgD",{{opacity:1}},{t6-0.1:.3f});')
F.A(f'tl.set("#g6",{{opacity:1}},{t6-0.1:.3f});')
F.A(f'tl.to("#mapw",{{opacity:0,duration:0.01}},{t6-0.1:.3f});')
sortie("#f1", v0_ + 0.6)
for k, (a, b, bg, fg, pid) in enumerate(TIERS):
    tt = P(s, pid)[0]
    F.A(f'tl.fromTo("#ti{k}",{{opacity:0,x:-700,skewX:-12,filter:"blur(14px)"}},{{opacity:1,x:0,skewX:0,filter:"blur(0px)",duration:0.4,ease:"power3.out",immediateRender:false}},{tt-0.08:.3f});')
    F.A(f'tl.set("#ti{k}",{{filter:"none"}},{tt+0.35:.3f});')
    F.S("whoosh-short", tt, 0.3); F.S("pop", tt + 0.2, 0.2); EVT.append(tt)
tc, tc1 = P(s, "comment")
PHASES.append((P(s, "t5")[0] + 0.5, tc - 0.5, "#ti0,#ti1,#ti2"))
sortie("#f2", tc - 0.4)
for k in range(3):
    F.A(f'tl.to("#ti{k}",{{opacity:0,x:900,filter:"blur(12px)",duration:0.3,ease:"power2.in"}},{tc-0.4+k*0.05:.3f});')
pin("#bub", tc)
F.A(f'tl.to("#bubt",{{clipPath:"inset(0 0% 0 0)",duration:0.8,ease:"steps(12)"}},{tc+0.3:.3f});')
F.S("typing", tc + 0.3, 0.3)
pin("#bt0", tc + 0.9)
F.A(f'tl.fromTo("#bt0",{{scale:1}},{{scale:1.1,duration:0.15,yoyo:true,repeat:1,immediateRender:false}},{tc+1.5:.3f});'); F.S("click", tc + 1.5, 0.35)
td = tc + (tc1 - tc) * 0.55
pin("#bt1", td)
F.A(f'tl.fromTo("#bt1",{{scale:1}},{{scale:1.1,duration:0.15,yoyo:true,repeat:1,immediateRender:false}},{td+0.4:.3f});'); F.S("click", td + 0.4, 0.35)
pin("#ami", td + 0.3)
tf, tf1 = P(s, "titre")
for sel in ("#bub", "#bt0", "#bt1", "#ami"): sortie(sel, tf - 0.35)
F.A(f'tl.fromTo("#fq",{{opacity:0,scale:1.6,filter:"blur(16px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.36,ease:"back.out(1.8)",immediateRender:false}},{tf-0.05:.3f});')
F.A(f'tl.set("#fq",{{filter:"none"}},{tf+0.4:.3f});'); F.S("impact-bass-1", tf + 0.25, 0.32)
F.A(f'tl.set("#mapw",{{x:0,y:-40,scale:0.3,opacity:0}},{tf-0.1:.3f});')
F.A(f'tl.to("#mapw",{{opacity:1,scale:0.7,y:-20,duration:0.7,ease:"back.out(1.4)"}},{tf+0.1:.3f});')
F.A(f'tl.set("#dBzv",{{opacity:1}},{tf+0.6:.3f});')
for k in range(3):
    tt = tf + (tf1 - tf) * (0.35 + 0.3 * k)
    F.A(f'tl.fromTo("#fw{k}",{{opacity:0,y:40,filter:"blur(10px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.32,ease:"power3.out",immediateRender:false}},{tt-0.05:.3f});')
    F.A(f'tl.set("#fw{k}",{{filter:"none"}},{tt+0.3:.3f});'); F.S("pop", tt, 0.2); EVT.append(tt)
tr0, tr1 = P(s, "raconteur")
pin("#sig", tr0); F.S("sparkle", tr0 + 0.5, 0.3)
F.fin_vivante("#g6", tr0 + 0.6, TOTAL)
F.flotte("#mapw", tf + 0.8, TOTAL, amp=14, periode=1.6, rot=2)

F.html('</div>')
F.camera("#cam", 0, TOTAL, 1.0, 1.05, 0.4)

# ------------------------------------------------------------------ HUD
F.html(f'''<div id="hud" class="abs" style="left:0;top:0;width:1080px;height:300px;z-index:40;opacity:0">
  <div class="pill" style="left:60px;top:150px;font-size:34px;color:{ENCRE};background:#ffffff;box-shadow:0 8px 20px rgba(0,0,0,.15)">
    <span style="width:44px;height:30px;border-radius:6px;background:linear-gradient(135deg,{VERT} 0 42%,{JAUNE} 42% 58%,{ROUGE} 58%)"></span>QUIZ 100&nbsp;% CONGO · ÉP.&nbsp;{EP}</div>
  <div id="scp" class="pill" style="left:700px;top:150px;font-size:34px;color:#ffffff;background:{VERT};transform-origin:50% 50%">SCORE&nbsp;: <span id="sc" style="display:inline-block;min-width:24px;text-align:center">0</span>/5</div>
  {"".join(f'<div class="abs" style="left:{60+k*196}px;top:240px;width:180px;height:12px;border-radius:6px;background:rgba(120,130,120,.28)"><div id="pg{k+1}" style="width:100%;height:100%;border-radius:6px;background:{[VERT,VERT,JAUNE,ORANGE,ROUGE][k]};transform-origin:0 50%"></div></div>' for k in range(5))}
</div>''')
F.A('tl.set("#pg1,#pg2,#pg3,#pg4,#pg5",{scaleX:0},0);')
F.peintres.append('const SCT=' + json.dumps(SCORE_T) + '; CNT.push({el:document.getElementById("sc"),st:0,d:1,a:0,b:0,f:(v)=>String(SCT.filter(x=>_ck>=x).length)});')
for x in SCORE_T: F.sons_en_rafale("click-soft", x, 3, 0.1, 0.28, 0.14)
F.A(f'tl.fromTo("#hud",{{opacity:0,y:-60}},{{opacity:1,y:0,duration:0.4,ease:"power3.out",immediateRender:false}},{b0-0.1:.3f});')
F.A(f'tl.fromTo("#scp",{{scale:1}},{{scale:1.2,duration:0.16,yoyo:true,repeat:3,immediateRender:false}},{k0:.3f});')
F.S("click-soft", k0, 0.3)
F.A(f'tl.to("#hud",{{opacity:0,y:-60,duration:0.3}},{tf-0.3:.3f});')

# ------------------------------------------------------------------ anti-figé : un petit geste toutes les 0,75 s là où rien ne bouge
EVT.sort(); npulse = 0
def libre(t): return all(abs(t - e) > 0.4 for e in EVT)
for (a, b, sel) in PHASES:
    tt, last = a, -9
    while tt < b - 0.3:
        if tt - last >= 0.75 and libre(tt):
            F.A(f'tl.fromTo("{sel}",{{scale:1,y:0}},{{scale:1.06,y:-8,duration:0.16,yoyo:true,repeat:1,ease:"power2.out",immediateRender:false,overwrite:"auto"}},{tt:.3f});')
            last = tt; npulse += 1
        tt += 0.1
n_js, n_sfx = F.ecrire(HERE, morph=False)
print(f"IMAGE OK : {TOTAL} s, {n_js} animations, {n_sfx} sons, {npulse} gestes anti-figé")
