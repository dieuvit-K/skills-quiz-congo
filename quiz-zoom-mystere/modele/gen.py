# Quiz 100 % Congo · « ZOOM MYSTÈRE » (le vendredi) · modèle du skill quiz-zoom-mystere (2026-12-12)
# Concept : 4 lieux du Congo. Chaque vraie photo arrive pixelisée et zoomée sur un détail, puis se dévoile en 3 paliers
# (3 pts, 2 pts, 1 pt), chacun avec un indice parlé et un chrono LED de 2 s. Roulement de tambour, révélation
# (tampon du nom), déplacement de carte globe -> Afrique -> Congo -> point exact (d3-geo, Natural Earth), un fait court.
# Casting (différent de Vrai ou Faux 242) :
#   A mots : décodage (brouillage) pour les indices et faits, volet gauche-droite pour l'animateur, slam pour STOP
#   B sorties : écrasement vertical (scaleY 0) · C transitions : cercle qui s'ouvre depuis l'épingle de la carte,
#   extinction / allumage de télé cathodique, changement de chaîne (glitch + neige), iris tricolore final
#   D chiffres : badge de points qui roule 3 -> 2 -> 1, barre LED du chrono, loupe ×3,2 -> ×1,0, coordonnées qui défilent
#   E objet central : le grand écran de surveillance (une seule image qui se dévoile, devient carte, redevient écran)
#   F fond : mur d'écrans du plateau qui clignotent, vert nuit · G accents : loupe qui balaie, ligne de scanner,
#   viseur, REC, tampon rouge · H couleurs : drapeau du Congo (#009543, #fcd116, #dc241f) sur vert nuit
#
# Usage :
#   python3 gen.py --faux-mots   -> écrit audio/mots.json (horaires inventés, pour prototyper sans voix)
#   python3 gen.py --pauses      -> lit audio/voix-brute-rapide.wav + audio/mots-brut.json, insère 2,2 s de silence
#                                   après chaque indice (le chrono), écrit audio/voix-bodi.wav et audio/mots.json
#   python3 gen.py               -> index.html, compositions/film.html, audio/sfx.json
import json, math, os, re, subprocess, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
SK = os.path.expanduser("~/.claude/skills/video-plan-continu")
ZM = os.path.expanduser("~/.claude/skills/quiz-zoom-mystere")
sys.path.insert(0, SK + "/scripts")
from gestes import Film

NUIT, NUIT2 = "#03170c", "#0a3a1f"
VERT, JAUNE, ROUGE, BLANC = "#009543", "#fcd116", "#dc241f", "#ffffff"
VERTV = "#1fc463"
IMG = "assets/img/"
EMO = "font-family:'Noto Color Emoji'"
CHRONO = 2.0          # durée du chrono LED après chaque indice (silence dans la voix)
PAUSE_VOIX = 2.25     # silence inséré dans la voix après chaque indice (--pauses)
PAUSE_FAIT = 1.1      # silence inséré après chaque fait (place de la transition vers le lieu suivant)
VO = 0.25             # décalage de la voix dans le mix (mix.py)

# ================================================================== LE SPEECH (une entrée = un segment)
# (id, voix, écran). « écran » = texte affiché (chiffres en chiffres), *mot* = couleur d'accent. None = pas de texte.
# Les segments « ...a / ...b / ...c » sont les 3 indices : un chrono de 2 s suit chacun.
EPISODE = 1
LIEUX = [
    dict(nom="TOUR NABEMBA", affiche="Tour Nabemba", ville="Brazzaville", photo="nabemba.jpg", foc=(0.54, 0.52), lon=15.2891, lat=-4.27212, zoom_fin=38000,
         credit="NGOULOU BATALA Ryddhel · CC BY-SA 4.0"),
    dict(nom="MÉMORIAL BRAZZA", affiche="Mémorial Brazza", ville="Brazzaville", photo="memorial.jpg", foc=(0.555, 0.40), lon=15.2793, lat=-4.27811, zoom_fin=38000,
         credit="Africany · CC0"),
    dict(nom="GARE DE POINTE-NOIRE", affiche="Gare de Pointe-Noire", ville="Pointe-Noire", photo="gare-pn.jpg", foc=(0.615, 0.33), lon=11.84007, lat=-4.80124, zoom_fin=26000,
         credit="David Stanley · CC BY 2.0"),
    dict(nom="GORGES DE DIOSSO", affiche="Gorges de Diosso", ville="Kouilou", photo="diosso.jpg", foc=(0.30, 0.36), lon=11.8693, lat=-4.6319, zoom_fin=20000,
         credit="David Stanley · CC BY 2.0"),
]
SEG = [
    ("hook", "Stop ! Cette photo a été prise au Congo. Je te parie que tu ne trouves pas où !",
             "Cette photo a été prise au *Congo.* | Je te parie que tu ne trouves *pas&nbsp;où&nbsp;!*"),
    ("titre", "Bienvenue dans Zoom Mystère !", None),
    ("regles", "Quatre lieux, trois indices. Trouve vite : trois points. Trop tard : un seul !",
               "*4* lieux, *3* indices. | Trouve vite&nbsp;: *3&nbsp;points.* | Trop tard&nbsp;: *1&nbsp;seul&nbsp;!*"),
    ("l1a", "Lieu numéro un. Indice un : je suis en plein centre de Brazzaville.", "Je suis en plein centre de *Brazzaville.*"),
    ("l1b", "On dézoome ! Indice deux : je porte le nom du plus haut sommet du pays.", "Je porte le nom du plus haut *sommet* du pays."),
    ("l1c", "Dernier indice : on m'appelle aussi la tour Elf.", "On m’appelle aussi la *tour&nbsp;Elf.*"),
    ("l1r", "C'est la tour Nabemba !", None),
    ("l1f", "Cent six mètres de haut, construite en mille neuf cent quatre-vingt-six.", "*106&nbsp;m* de haut, | construite en *1986.*"),
    ("l2a", "Lieu numéro deux. Ça se corse ! Indice un : ici repose un explorateur, avec toute sa famille.",
            "Ici repose un *explorateur,* | avec toute sa famille."),
    ("l2b", "Indice deux : sa statue blanche mesure environ six mètres.", "Sa statue blanche mesure environ *6&nbsp;mètres.*"),
    ("l2c", "Dernier indice : il a donné son nom à notre capitale.", "Il a donné son nom à notre *capitale.*"),
    ("l2r", "Le mémorial Pierre Savorgnan de Brazza !", None),
    ("l2f", "Ses restes sont venus d'Alger en deux mille six, un siècle après sa mort.",
            "Ses restes sont venus d’*Alger* en *2006,* | un siècle après sa mort."),
    ("pause", "Stop ! Tu as combien sur six ? Écris-le en commentaire. Et ne triche pas, je te vois !",
              "Tu as combien sur *6&nbsp;?* | Écris-le en commentaire. | Ne triche pas, *je&nbsp;te&nbsp;vois&nbsp;!*"),
    ("l3a", "Lieu numéro trois. Indice un : je suis le kilomètre zéro d'une très longue ligne.",
            "Je suis le *kilomètre&nbsp;zéro* | d’une très longue ligne."),
    ("l3b", "Indice deux : au bout de mes rails, Brazzaville, à plus de cinq cents kilomètres.",
            "Au bout de mes rails, *Brazzaville,* | à plus de *500&nbsp;km.*"),
    ("l3c", "Dernier indice : mes quatre lettres, C, F, C, O.", "Mes quatre lettres&nbsp;: *C.F.C.O.*"),
    ("l3r", "La gare de Pointe-Noire !", None),
    ("l3f", "Même architecte que la gare de Deauville, en France. Inaugurée en mille neuf cent trente-quatre.",
            "Même architecte que la gare de *Deauville,* en France. | Inaugurée en *1934.*"),
    ("l4a", "Dernier lieu. Les tontons de Pointe-Noire, c'est pour vous ! Indice un : personne ne m'a construit.",
            "*Personne* ne m’a construit."),
    ("l4b", "Indice deux : mes falaises sont rouges, dans le Kouilou.", "Mes falaises sont *rouges,* | dans le Kouilou."),
    ("l4c", "Dernier indice : on me compare parfois au Grand Canyon.", "On me compare parfois | au *Grand&nbsp;Canyon.*"),
    ("l4r", "Les gorges de Diosso !", None),
    ("l4f", "Ce sont les pluies de la côte qui creusent ces grands cirques dans la latérite.",
            "Ce sont les *pluies* de la côte | qui creusent la *latérite.*"),
    ("score", "Alors, ton score sur douze ? Douze : tu es un vrai guide du Congo ! Huit à onze : solide ! Moins de huit : il faut sortir de la maison !", None),
    ("cta", "Écris ton score sur douze en commentaire et identifie l'ami qui n'aurait rien trouvé ! Abonne-toi ! Partage la vidéo à un ami ! Et enregistre-la pour rejouer. Rendez-vous vendredi pour un nouveau Zoom Mystère !",
            "Écris ton *score sur 12* en commentaire | et identifie l’ami qui n’aurait *rien trouvé&nbsp;!*"),
    ("sig", "Moi, le Raconteur, je ne fais que raconter !", None),
]
SEGD = {s[0]: s for s in SEG}
INDICES = [f"l{n}{p}" for n in range(1, 5) for p in "abc"]
FAITS = [f"l{n}f" for n in range(1, 5)]
def silence_apres(sid): return PAUSE_VOIX if sid in INDICES else PAUSE_FAIT if sid in FAITS else 0.0

# ================================================================== MOTS : normalisation, faux horaires, pauses, alignement
def norm(w):
    w = unicodedata.normalize("NFD", w.lower().replace("’", "'"))
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9']", "", w)
def tokens(txt): return [w for w in txt.split() if norm(w)]

def faux_mots():
    W, t = [], 0.15
    for sid, voix, _ in SEG:
        for w in tokens(voix):
            d = min(0.45, max(0.12, 0.042 * len(norm(w)) + 0.07))
            W.append({"mot": w, "debut": round(t, 3), "fin": round(t + d, 3)}); t += d + 0.03
            if w[-1] in ",;:": t += 0.08
            if w[-1] in ".!?": t += 0.16
        t += 0.12 + silence_apres(sid)
    json.dump(W, open(os.path.join(HERE, "audio", "mots.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("faux mots.json :", len(W), "mots,", round(t, 2), "s")

def aligne(W):
    """Associe chaque mot du speech à un mot de Whisper (glouton, fenêtre de 4). Mots manqués : interpolés + signalés."""
    nw = [norm(x["mot"]) for x in W]
    T, j, manques = {}, 0, []
    for sid, voix, _ in SEG:
        T[sid] = []
        for w in tokens(voix):
            k = next((k for k in range(j, min(j + 5, len(W))) if nw[k] == norm(w)), None)
            if k is None:
                prev = T[sid][-1][1] if T[sid] else (W[j - 1]["fin"] if j else 0.0)
                T[sid].append((prev, prev + 0.2)); manques.append(f"{sid}:{w}")
            else:
                T[sid].append((W[k]["debut"], W[k]["fin"])); j = k + 1
    if manques: print("ATTENTION mots non retrouvés (interpolés) :", " ".join(manques[:40]))
    return T

def pauses():
    """Insère PAUSE_VOIX s de silence après chaque indice (place du chrono) dans la voix et décale les horaires."""
    A = os.path.join(HERE, "audio")
    W = json.load(open(os.path.join(A, "mots-brut.json"), encoding="utf-8"))
    T = aligne(W)
    cuts = []   # (instant de coupe, durée du silence)
    for sid in INDICES + FAITS:
        fin = T[sid][-1][1]
        suiv = next((x["debut"] for x in W if x["debut"] > fin + 0.01), fin + 0.1)
        cuts.append((round((fin + suiv) / 2, 3), silence_apres(sid)))
    cuts.sort()
    src = os.path.join(A, "voix-brute-rapide.wav")
    n = len(cuts) + 1
    f = ["[0:a]aformat=sample_rates=44100:channel_layouts=mono,asplit=" + str(n) + "".join(f"[s{i}]" for i in range(n))]
    parts, prev = [], 0.0
    for i, cd in enumerate(cuts + [None]):
        fin = f":{cd[0]}" if cd else ""
        f.append(f"[s{i}]atrim={prev}{fin},asetpts=PTS-STARTPTS[p{i}]"); parts.append(f"[p{i}]")
        if cd:
            f.append(f"anullsrc=r=44100:cl=mono,atrim=0:{cd[1]}[z{i}]"); parts.append(f"[z{i}]"); prev = cd[0]
    f.append("".join(parts) + f"concat=n={len(parts)}:v=0:a=1[out]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", ";".join(f), "-map", "[out]", "-ar", "44100", "-ac", "1",
                    os.path.join(A, "voix-bodi.wav")], check=True)
    for x in W:
        dec = sum(d for c, d in cuts if x["debut"] > c)
        x["debut"] = round(x["debut"] + dec, 3); x["fin"] = round(x["fin"] + dec, 3)
    json.dump(W, open(os.path.join(A, "mots.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("voix-bodi.wav + mots.json :", len(cuts), "pauses insérées")

if "--faux-mots" in sys.argv: faux_mots(); sys.exit()
if "--pauses" in sys.argv: pauses(); sys.exit()

W = json.load(open(os.path.join(HERE, "audio", "mots.json"), encoding="utf-8"))
TT = aligne(W)
def tw(sid, k=0):
    """Heure (dans la vidéo) du k-ième mot du segment (k négatif : depuis la fin)."""
    return round(TT[sid][k][0] + VO, 3)
def tfin(sid): return round(TT[sid][-1][1] + VO, 3)
def tm(sid, mot, n=0):
    """Heure du mot « mot » dans le segment (n-ième occurrence)."""
    voix = tokens(SEGD[sid][1]); hits = [i for i, w in enumerate(voix) if norm(w) == norm(mot)]
    return tw(sid, hits[n])

TOTAL = round(tfin("sig") + 2.6, 2)
F = Film(total=TOTAL, fond=NUIT, police="Barlow Condensed")

# ================================================================== GÉOMÉTRIE DE L'ÉCRAN
SX, SY, SW, SH = 60, 290, 960, 920          # le grand écran (coordonnées page)
SCX, SCY = SW / 2, SH / 2                    # centre de l'écran (coordonnées écran)
LT = 1300                                    # haut de la zone de texte (bas de l'écran + chrono)

# vignettes pixelisées tirées de la VRAIE photo (simple traitement, pas une image fabriquée)
def prepare_photo(nom):
    from PIL import Image
    src = os.path.join(HERE, IMG, nom); im = Image.open(src).convert("RGB")
    out = {}
    for tag, larg in (("pix1", 26), ("pix2", 64)):
        p = os.path.join(HERE, IMG, nom.replace(".jpg", f"-{tag}.png"))
        if not os.path.exists(p):
            sm = im.resize((larg, max(1, round(larg * im.height / im.width))), Image.BOX)
            sm.resize((larg * 24, round(larg * 24 * im.height / im.width)), Image.NEAREST).save(p)
        out[tag] = os.path.basename(p)
    return im.size, out

def cover(w, h):
    """Taille et position d'une image « cover » dans l'écran."""
    k = max(SW / w, SH / h); dw, dh = w * k, h * k
    return dw, dh, (SW - dw) / 2, (SH - dh) / 2

F.style(f"""
  @font-face {{ font-family:'Noto Color Emoji'; src:url('assets/fonts/NotoColorEmoji.ttf') format('truetype'); }}
  .grp {{ position:absolute; left:0; top:0; width:1080px; height:1920px; }}
  .ln {{ position:absolute; left:80px; width:840px; font-weight:800; line-height:1.0; white-space:nowrap; color:{BLANC};
         text-shadow:0 6px 24px rgba(0,0,0,.6); z-index:10; }}
  .ln .m {{ display:inline-block; margin-right:.22em; opacity:0; }}
  .ac {{ color:{JAUNE}; }}
  .pill {{ position:absolute; white-space:nowrap; font-weight:800; border-radius:60px; padding:8px 30px; }}
  .hid {{ opacity:0; }}
  .emo {{ {EMO}; position:absolute; line-height:1; text-align:center; }}
  .feed, .lensw, .z {{ position:absolute; left:0; top:0; width:{SW}px; height:{SH}px; }}
  .feed img, .lensw img {{ position:absolute; }}
  .pix {{ image-rendering:pixelated; }}
  .mon {{ position:absolute; border-radius:14px; background:linear-gradient(160deg,#0c3a20,#041a0d); border:3px solid rgba(31,196,99,.22);
          box-shadow:inset 0 0 30px rgba(0,0,0,.7); }}
  .hudtxt {{ position:absolute; font-family:'Barlow Condensed',monospace; font-weight:700; color:{JAUNE}; letter-spacing:.06em; white-space:nowrap; }}
""")
H = []

# ================================================================== PLATEAU : le mur d'écrans
H.append('<div id="cam" style="position:absolute;inset:0;transform-origin:540px 760px">')
H.append('<div id="push" style="position:absolute;inset:0;transform-origin:540px 760px">')
H.append(f'<div id="bg" style="position:absolute;inset:-60px;background:radial-gradient(ellipse at 50% 40%, #0d4a27 0%, {NUIT2} 45%, {NUIT} 80%)"></div>')
MONS = []
H.append('<div id="mur" style="position:absolute;left:-40px;top:-40px;width:1160px;height:2000px;z-index:1;opacity:.55">')
k = 0
for r in range(9):
    for c in range(5):
        x, y = c * 232 + (r % 2) * 40, r * 222
        H.append(f'<div class="mon" id="mon{k}" style="left:{x}px;top:{y}px;width:212px;height:200px"></div>'); MONS.append(k); k += 1
H.append('</div>')
# halo tricolore derrière l'écran
H.append(f'<div id="halo" style="position:absolute;left:{SX-60}px;top:{SY-60}px;width:{SW+120}px;height:{SH+120}px;border-radius:60px;'
         f'background:conic-gradient(from 0deg,{VERT},{JAUNE},{ROUGE},{VERT});filter:blur(40px);opacity:.45;z-index:2"></div>')
# sol de lumière sous l'écran
H.append(f'<div style="position:absolute;left:0;top:{SY+SH-40}px;width:1080px;height:240px;background:radial-gradient(ellipse at 50% 30%, rgba(252,209,22,.22), transparent 70%);z-index:2"></div>')

# ================================================================== LE GRAND ÉCRAN
H.append(f'<div id="scw" style="position:absolute;left:{SX}px;top:{SY}px;width:{SW}px;height:{SH}px;z-index:5;transform-origin:{SW/2}px {SH/2}px">')
H.append(f'<div id="sc" style="position:absolute;inset:0;border-radius:26px;overflow:hidden;background:#020b05">')
FEEDS = {}
for n, L in enumerate(LIEUX, 1):
    (w, h), pix = prepare_photo(L["photo"])
    dw, dh, ox, oy = cover(w, h)
    fx, fy = ox + L["foc"][0] * dw, oy + L["foc"][1] * dh
    L.update(dw=dw, dh=dh, ox=ox, oy=oy, fx=fx, fy=fy)
    def lay(scale, kk):
        # décalage qui ramène le détail vers le centre, limité pour que l'image couvre toujours l'écran
        x, y = (SCX - fx) * kk, (SCY - fy) * kk
        x = min(x, -(fx - (fx - ox) * scale) + 0); x = max(x, SW - (fx + (ox + dw - fx) * scale))
        y = min(y, -(fy - (fy - oy) * scale)); y = max(y, SH - (fy + (oy + dh - fy) * scale))
        return round(x, 1), round(y, 1)
    L["etat"] = [(3.2, *lay(3.2, 1.0)), (1.9, *lay(1.9, 0.75)), (1.35, *lay(1.35, 0.4)), (1.0, 0, 0)]
    im = f'left:{ox:.1f}px;top:{oy:.1f}px;width:{dw:.1f}px;height:{dh:.1f}px'
    H.append(f'<div class="feed" id="f{n}" style="opacity:0">'
             f'<div class="z z{n}" style="transform-origin:{fx:.1f}px {fy:.1f}px">'
             f'<img class="pix" id="f{n}a" src="{IMG}{pix["pix1"]}" style="{im}">'
             f'<img class="pix" id="f{n}b" src="{IMG}{pix["pix2"]}" style="{im};opacity:0">'
             f'<img id="f{n}c" src="{IMG}{L["photo"]}" style="{im};opacity:0"></div>'
             f'<div class="lensw" id="f{n}L" style="clip-path:circle(0px at 0px 0px)"><div class="z z{n}" style="transform-origin:{fx:.1f}px {fy:.1f}px">'
             f'<img src="{IMG}{L["photo"]}" style="{im}"></div></div></div>')
# la carte (globe -> Afrique -> Congo -> point), peinte à l'horloge avec d3-geo
H.append(f'<div id="mapw" style="position:absolute;inset:0;opacity:0;background:radial-gradient(ellipse at 50% 50%, #08321b, #010a04 75%)">'
         f'<svg id="map" width="{SW}" height="{SH}" style="position:absolute;left:0;top:0">'
         f'<path id="mSph" fill="#051f10" stroke="rgba(252,209,22,.55)" stroke-width="3"/>'
         f'<path id="mGrat" fill="none" stroke="rgba(252,209,22,.16)" stroke-width="1.2"/>'
         f'<path id="mLand" fill="#0e4426" stroke="rgba(160,230,180,.35)" stroke-width="1.2"/>'
         f'<path id="mCod" fill="#11502c" stroke="rgba(160,230,180,.45)" stroke-width="1.5"/>'
         f'<path id="mCog" fill="{VERT}" stroke="{JAUNE}" stroke-width="3" stroke-linejoin="round"/>'
         f'<path id="mRiv" fill="none" stroke="#3aa0ff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" opacity=".9"/>'
         f'</svg>'
         + "".join(f'<div id="cv{i}" style="position:absolute;left:0;top:0;opacity:0"><div style="position:absolute;left:-9px;top:-9px;width:18px;height:18px;border-radius:50%;background:#fff;border:3px solid {NUIT}"></div>'
                   f'<div style="position:absolute;left:16px;top:-22px;font-size:34px;font-weight:700;color:#fff;white-space:nowrap;text-shadow:0 2px 8px #000">{v}</div></div>'
                   for i, v in enumerate(("Brazzaville", "Kinshasa", "Pointe-Noire")))
         + f'<div id="pinw" style="position:absolute;left:0;top:0">'
           f'<div id="pinR" style="position:absolute;left:-90px;top:-90px;width:180px;height:180px;border-radius:50%;border:5px solid {JAUNE};opacity:0"></div>'
           f'<div id="pin" style="position:absolute;left:-36px;top:-96px;width:72px;height:72px;border-radius:50% 50% 50% 0;transform:rotate(-45deg);background:{ROUGE};border:5px solid #fff;box-shadow:0 10px 24px rgba(0,0,0,.6);opacity:0"></div>'
           f'</div>'
         + f'<div class="hudtxt" id="mapT" style="left:28px;top:{SH-62}px;font-size:34px;color:{VERTV}">● SAT · LOCALISATION</div></div>')
# polaroïds (la photo révélée qui se range dans le coin pendant la carte)
for n, L in enumerate(LIEUX, 1):
    H.append(f'<div id="po{n}" style="position:absolute;left:24px;top:24px;width:300px;height:250px;background:#fff;padding:10px 10px 36px;border-radius:6px;'
             f'box-shadow:0 14px 30px rgba(0,0,0,.6);opacity:0;transform:rotate(-5deg);z-index:3">'
             f'<img src="{IMG}{L["photo"]}" style="width:280px;height:204px;object-fit:cover;display:block">'
             f'<div style="position:absolute;left:0;width:300px;bottom:4px;text-align:center;font-size:24px;font-weight:800;color:{NUIT}">{L["nom"]}</div></div>')
# neige télé (feTurbulence dont la graine change à chaque image)
H.append(f'<svg id="neige" width="{SW}" height="{SH}" style="position:absolute;left:0;top:0;opacity:0;z-index:6">'
         f'<filter id="fN"><feTurbulence id="turb" type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="1"/><feColorMatrix type="saturate" values="0"/></filter>'
         f'<rect width="{SW}" height="{SH}" filter="url(#fN)"/></svg>')
# lignes de balayage, barre de scanner, viseur, réticule, REC, chrono, zoom, coordonnées
H.append(f'<div style="position:absolute;inset:0;z-index:7;pointer-events:none;background:repeating-linear-gradient(0deg, rgba(0,0,0,.22) 0 2px, transparent 2px 5px)"></div>')
H.append(f'<div id="scan" style="position:absolute;left:0;top:-80px;width:{SW}px;height:80px;z-index:7;background:linear-gradient(180deg,transparent,rgba(31,196,99,.35) 80%,rgba(180,255,200,.9));"></div>')
for (cx, cy, rx, ry) in ((30, 30, 1, 1), (SW - 30, 30, -1, 1), (30, SH - 30, 1, -1), (SW - 30, SH - 30, -1, -1)):
    H.append(f'<div style="position:absolute;left:{cx - (60 if rx < 0 else 0)}px;top:{cy - (60 if ry < 0 else 0)}px;width:60px;height:60px;z-index:8;'
             f'border-{"left" if rx > 0 else "right"}:6px solid {JAUNE};border-{"top" if ry > 0 else "bottom"}:6px solid {JAUNE}"></div>')
H.append(f'<div id="reti" style="position:absolute;left:{SCX-70}px;top:{SCY-70}px;width:140px;height:140px;z-index:8;opacity:.8">'
         f'<div style="position:absolute;left:68px;top:0;width:4px;height:140px;background:rgba(255,255,255,.7)"></div>'
         f'<div style="position:absolute;left:0;top:68px;width:140px;height:4px;background:rgba(255,255,255,.7)"></div>'
         f'<div style="position:absolute;left:30px;top:30px;width:80px;height:80px;border-radius:50%;border:4px solid {ROUGE}"></div></div>')
H.append(f'<div class="hudtxt" style="left:110px;top:36px;font-size:36px;color:#fff;z-index:8"><span id="rec" style="color:{ROUGE}">●</span> REC · <span id="cam1">CAM 01</span></div>')
H.append(f'<div class="hudtxt" id="tc" style="left:{SW-300}px;top:36px;width:200px;text-align:right;font-size:36px;z-index:8">00:00:00</div>')
H.append(f'<div class="hudtxt" style="left:{SW-330}px;top:{SH-66}px;width:240px;text-align:right;font-size:44px;z-index:8">ZOOM ×<span id="zr">3,2</span></div>')
H.append(f'<div class="hudtxt" id="coord" style="left:{SW-420}px;top:84px;width:320px;text-align:right;font-size:34px;color:#fff;z-index:8;opacity:0">00°00′S 00°00′E</div>')
# la loupe (anneau + manche) : sa position est peinte à l'horloge, l'intérieur est la photo nette
H.append(f'<div id="lensR" style="position:absolute;left:0;top:0;z-index:8;opacity:0">'
         f'<div id="lensC" style="position:absolute;left:-130px;top:-130px;width:260px;height:260px;border-radius:50%;border:12px solid {JAUNE};box-shadow:0 0 0 4px {NUIT},0 0 30px rgba(252,209,22,.6),inset 0 0 30px rgba(255,255,255,.25)"></div>'
         f'<div style="position:absolute;left:80px;top:80px;width:40px;height:150px;border-radius:20px;background:linear-gradient(90deg,{ROUGE},#8a120d);transform:rotate(-45deg);transform-origin:20px 0"></div></div>')
H.append(f'<div id="scFl" style="position:absolute;inset:0;background:#fff;opacity:0;z-index:9"></div>')
H.append('</div>')   # fin #sc
H.append(f'<div id="scB" style="position:absolute;inset:-8px;border-radius:32px;border:8px solid {JAUNE};box-shadow:0 0 30px rgba(252,209,22,.5),inset 0 0 20px rgba(0,0,0,.6);pointer-events:none"></div>')
H.append('</div>')   # fin #scw

# chrono LED sous l'écran
NSEG = 10
LEDX, LEDY, LEDW = 80, SY + SH + 26, 820
H.append(f'<div id="led" style="position:absolute;left:{LEDX}px;top:{LEDY}px;width:{LEDW}px;height:44px;z-index:6;opacity:0">'
         + "".join(f'<div id="ld{i}" style="position:absolute;left:{i*LEDW/NSEG:.0f}px;top:0;width:{LEDW/NSEG-10:.0f}px;height:44px;border-radius:8px;'
                   f'background:{(VERTV if i < 4 else JAUNE if i < 7 else ROUGE)};box-shadow:0 0 18px {(VERTV if i < 4 else JAUNE if i < 7 else ROUGE)}"></div>' for i in range(NSEG))
         + '</div>')

# HUD : logo, lieu n/4, points en jeu
LOUPE = (f'<svg width="54" height="54" viewBox="0 0 24 24" style="vertical-align:-10px"><circle cx="10" cy="10" r="6.5" fill="none" stroke="{JAUNE}" stroke-width="2.8"/>'
         f'<path d="M15 15l6 6" stroke="{ROUGE}" stroke-width="3.4" stroke-linecap="round"/></svg>')
H.append(f'<div id="hudT" class="pill" style="left:60px;top:150px;font-size:50px;color:#fff;border:4px solid {JAUNE};background:rgba(3,23,12,.75);z-index:11;opacity:0">'
         f'{LOUPE} ZOOM <span style="color:{JAUNE}">MYSTÈRE</span></div>')
col = "".join(f'<div style="height:60px;line-height:60px">{i}</div>' for i in range(1, 5))
H.append(f'<div id="hudL" style="position:absolute;left:84px;top:232px;height:60px;display:flex;gap:10px;font-size:44px;font-weight:800;color:#fff;z-index:11;opacity:0">'
         f'<div>LIEU</div><div style="height:60px;overflow:hidden;width:30px;flex:none"><div id="hudLc">{col}</div></div><div style="color:{JAUNE}">/4</div></div>')
colp = "".join(f'<div style="height:110px;line-height:110px;flex:none">{i}</div>' for i in (3, 2, 1, 3))
H.append(f'<div id="hudP" style="position:absolute;left:760px;top:142px;width:250px;height:128px;border-radius:64px;background:{ROUGE};border:5px solid #fff;'
         f'display:flex;align-items:center;justify-content:center;gap:10px;z-index:11;opacity:0;box-shadow:0 10px 30px rgba(0,0,0,.5)">'
         f'<div style="height:110px;overflow:hidden;width:60px;flex:none;font-size:110px;font-weight:800;color:#fff;text-align:center"><div id="hudPc">{colp}</div></div>'
         f'<div style="font-size:50px;font-weight:800;color:{JAUNE};line-height:.9">PTS<br><span style="font-size:30px;color:#fff">EN JEU</span></div></div>')
H.append(f'<div id="moins" style="position:absolute;left:830px;top:290px;font-size:90px;font-weight:800;color:{ROUGE};text-shadow:0 0 20px #000;opacity:0;z-index:12">−1</div>')

# ================================================================== TEXTE (mots alignés sur la voix)
ENT = []   # (sélecteur, heure, style)
def wrap(words, size, maxw=830):
    lines, cur, w = [], [], 0
    for wd in words:
        if wd[0] == "|":
            if cur: lines.append(cur)
            cur, w = [], 0; continue
        cw = (len(re.sub(r"&\w+;", " ", wd[0])) * 0.43 + 0.22) * size
        if cur and w + cw > maxw: lines.append(cur); cur, w = [], 0
        cur.append(wd); w += cw
    if cur: lines.append(cur)
    return lines
def debut_ecran(sid, txt=None):
    """Index du mot de la voix où commence le texte affiché (le texte reprend souvent la fin de la phrase)."""
    txt = txt or SEGD[sid][2]
    first = norm(re.sub(r"&\w+;", " ", txt.split()[0].replace("*", "")).split()[0])
    voix = [norm(w) for w in tokens(SEGD[sid][1])]
    return voix.index(first) if first in voix else 0
def bloc(sid, size=78, top=LT + 70, style="deco", lh=1.12, ecran=None):
    """Texte d'un segment : mots de l'écran répartis sur les mots de la voix (même ordre)."""
    txt = ecran or SEGD[sid][2]
    raw = txt.split()
    words = [w for w in raw if w != "|"]
    i0 = debut_ecran(sid, txt); nv = len(TT[sid]) - i0
    out_words, i = [], 0
    for w in raw:
        if w == "|": out_words.append(("|",)); continue
        k = min(nv - 1, round(i * (nv - 1) / max(1, len(words) - 1))) if len(words) > 1 else 0
        ac = w.startswith("*") or w.endswith("*") or w.endswith("*,") or w.endswith("*.")
        out_words.append((w.replace("*", ""), tw(sid, i0 + k), ac)); i += 1
    lines = wrap(out_words, size)
    bid = f"tx_{sid}"
    out = [f'<div class="grp" id="{bid}" style="z-index:10">']
    for li, ln in enumerate(lines):
        sp = []
        for kk, wd in enumerate(ln):
            wid = f"{bid}l{li}w{kk}"
            sp.append(f'<span class="m{" ac" if wd[2] else ""}" id="{wid}">{wd[0]}</span>')
            ENT.append((wid, wd[1], style))
        out.append(f'<div class="ln" style="top:{top + li*size*lh:.0f}px;font-size:{size}px">{"".join(sp)}</div>')
    out.append('</div>')
    H.append("".join(out))
    return bid
def sortie(bid, tt):   # écrasement vertical (B4)
    F.A(f'tl.to("#{bid}",{{scaleY:0,opacity:0,transformOrigin:"50% {LT+120}px",filter:"blur(6px)",duration:0.26,ease:"power2.in"}},{tt-0.26:.3f});')
def pill_indice(pid, label, tt, tfin_, coul=JAUNE, txt=NUIT):
    H.append(f'<div class="pill" id="{pid}" style="left:80px;top:{LT}px;font-size:48px;background:{coul};color:{txt};opacity:0;z-index:10">{label}</div>')
    F.A(f'tl.fromTo("#{pid}",{{opacity:0,x:-200,filter:"blur(10px)"}},{{opacity:1,x:0,filter:"blur(0px)",duration:0.32,ease:"back.out(1.6)",immediateRender:false}},{tt-0.3:.3f});')
    F.A(f'tl.set("#{pid}",{{filter:"none"}},{tt+0.05:.3f});')
    F.A(f'tl.to("#{pid}",{{opacity:0,x:200,filter:"blur(8px)",duration:0.24,ease:"power2.in"}},{tfin_-0.24:.3f});')
    F.S("whoosh-short", tt - 0.25, 0.2)

def popin(sel, tt, son="pop", vol=0.22, y=40):
    F.A(f'tl.fromTo("{sel}",{{opacity:0,scale:0.4,y:{y},filter:"blur(10px)"}},{{opacity:1,scale:1,y:0,filter:"blur(0px)",duration:0.34,ease:"back.out(2)",immediateRender:false}},{tt:.3f});')
    F.A(f'tl.set("{sel}",{{filter:"none"}},{tt+0.35:.3f});')
    if son: F.S(son, tt, vol)
def fade_out(sel, tt, d=0.28):
    F.A(f'tl.to("{sel}",{{opacity:0,scale:0.9,filter:"blur(10px)",duration:{d}}},{tt:.3f});')
def zr(tt, txt):  # lecture du zoom (petit brouillage)
    F.A(f'tl.set("#zr",{{textContent:"{txt}"}},{tt:.3f});')
    F.A(f'tl.fromTo("#zr",{{opacity:0.2}},{{opacity:1,duration:0.2,immediateRender:false}},{tt:.3f});')

# ================================================================== CHRONO LED (2 s)
def chrono(t0, final=False):
    F.A(f'tl.set("#led",{{opacity:1}},{t0-0.05:.3f});tl.set("#led div",{{opacity:1,scaleY:1}},{t0-0.05:.3f});')
    F.A(f'tl.fromTo("#led",{{scaleX:0.6,opacity:0}},{{scaleX:1,opacity:1,duration:0.2,ease:"back.out(2)",immediateRender:false}},{t0-0.05:.3f});')
    for i in range(NSEG - 1, -1, -1):
        td = t0 + (NSEG - 1 - i) * CHRONO / NSEG
        F.A(f'tl.to("#ld{i}",{{opacity:0.12,scaleY:0.5,duration:0.08}},{td+0.15:.3f});')
    for s in range(2):
        F.S("tic-chrono", t0 + s * 1.0, 0.4)
    F.S("alarme-chrono", t0 + CHRONO - 0.35, 0.25)
    F.A(f'tl.to("#scB",{{borderColor:"{ROUGE}",duration:0.12,yoyo:true,repeat:3}},{t0+CHRONO-0.7:.3f});')
    F.A(f'tl.to("#led",{{opacity:0,duration:0.15}},{t0+CHRONO+0.05:.3f});')
    if final: F.S("roulement-tambour", t0 - 0.1, 0.32)

# ================================================================== LES 4 LIEUX
# moments où l'écran passe au lieu suivant (caché par la transition) et où la carte s'éteint
TON = {1: 0.0, 2: round(tfin("l1f") + 1.0, 3), 3: round(tw("l3a") - 0.75, 3), 4: round(tfin("l3f") + 0.42, 3)}
T_OFF = {1: TON[2], 2: round(tfin("l2f") + 0.45, 3), 3: TON[4], 4: round(tfin("l4f") + 1.05, 3)}
MAPKF = []    # clés de la caméra de carte [t0, t1, [lon,lat,logS], [lon,lat,logS]]
LENS = []     # passages de la loupe [n, t0, t1, graine]
PINS = []     # [t_pin, x_ecran, y_ecran] calculés en JS
POINTS_T = []
for n, L in enumerate(LIEUX, 1):
    a, b, c, r, f = (f"l{n}{p}" for p in "abcrf")
    E = L["etat"]
    t_on, t_off = TON[n], T_OFF[n]                     # le lieu 1 est à l'écran dès la 1re image (le crochet)
    c1, c2, c3 = tfin(a) + 0.12, tfin(b) + 0.12, tfin(c) + 0.12     # départs des chronos
    tr, tf0, tf1 = tw(r), tw(f), tfin(f)
    L.update(t_on=t_on, tr=tr, tf1=tf1)
    z = f".z{n}"
    # état de départ (palier 1) puis entrée
    F.A(f'tl.set("{z}",{{scale:{E[0][0]},x:{E[0][1]},y:{E[0][2]}}},0);')
    F.A(f'tl.set("#f{n}a",{{filter:"blur(3px)"}},0);')
    F.A(f'tl.set("#f{n}",{{opacity:1}},{t_on:.3f});')
    if n > 1: zr(t_on, "3,2")
    if n > 1: F.A(f'tl.set("#f{n-1}",{{opacity:0}},{t_on:.3f});')
    # dérive continue de la caméra dans l'image (rien de figé)
    F.A(f'tl.fromTo("#f{n}",{{scale:1,x:0}},{{scale:1.05,x:-18,duration:{max(1,tr-t_on):.2f},ease:"none",immediateRender:false}},{t_on:.3f});')
    # HUD : lieu n, points 3
    if n > 1:
        F.A(f'tl.to("#hudLc",{{y:{-(n-1)*60},duration:0.4,ease:"back.out(1.8)"}},{tw(a):.3f});'); F.S("click", tw(a), 0.25)
        F.A(f'tl.to("#hudPc",{{y:-330,duration:0.4,ease:"back.out(1.6)"}},{tw(a)-0.2:.3f});tl.set("#hudPc",{{y:0}},{tw(a)+0.3:.3f});')
        F.A(f'tl.to("#hudP",{{opacity:1,scale:1,duration:0.3}},{tw(a)-0.3:.3f});')
    # pastilles « INDICE n · x PTS » et textes
    for k, (sid, pts) in enumerate(((a, 3), (b, 2), (c, 1)), 1):
        voixn = [norm(w) for w in tokens(SEGD[sid][1])]
        deb = tw(sid, voixn.index("indice")) if "indice" in voixn else tw(sid)
        pill_indice(f"pi{n}{k}", f"INDICE {k} · {pts} PT{'S' if pts > 1 else ''}", deb, (c1, c2, c3)[k - 1] + CHRONO + 0.1)
        bid = bloc(sid)
        sortie(bid, (c1, c2, c3)[k - 1] + CHRONO + 0.12)
    chrono(c1); chrono(c2); chrono(c3)
    F.sfx.append(("roulement-tambour", round(c3 - 0.1, 3), 0.34, round(tr - c3 + 0.15, 2)))   # tambour coupé pile à la révélation
    # palier 2 : mise au point qui recule, pixels moins gros, on perd 1 point
    for (tp, (sc, x, y), old, new, zt, yp) in ((tw(b) - 0.2, E[1], f"#f{n}a", f"#f{n}b", "1,9", -110), (tw(c) - 0.2, E[2], f"#f{n}b", f"#f{n}c", "1,35", -220)):
        F.A(f'tl.to("{z}",{{scale:{sc},x:{x},y:{y},duration:0.75,ease:"power3.inOut"}},{tp:.3f});')
        F.A(f'tl.fromTo("#f{n}",{{filter:"blur(0px)"}},{{filter:"blur(14px)",duration:0.35,ease:"sine.in",yoyo:true,repeat:1,immediateRender:false}},{tp:.3f});')
        F.A(f'tl.set("#f{n}",{{filter:"none"}},{tp+0.72:.3f});')
        F.A(f'tl.to("{old}",{{opacity:0,duration:0.3}},{tp+0.3:.3f});tl.to("{new}",{{opacity:1,duration:0.3}},{tp+0.25:.3f});')
        if new.endswith("c"): F.A(f'tl.set("{new}",{{filter:"blur(5px)"}},0);')
        zr(tp + 0.4, zt)
        F.S("whoosh-short", tp + 0.3, 0.3); F.S("bip-scan", tp + 0.7, 0.25)
        F.A(f'tl.to("#hudPc",{{y:{yp},duration:0.38,ease:"back.out(1.8)"}},{tp:.3f});')
        F.A(f'tl.fromTo("#moins",{{opacity:1,y:0,scale:1.3}},{{opacity:0,y:120,scale:0.8,duration:0.8,ease:"power2.in",immediateRender:false}},{tp:.3f});')
        F.A(f'tl.to("#hudP",{{x:-10,duration:0.05,yoyo:true,repeat:5}},{tp:.3f});')
        F.S("point-perdu", tp + 0.05, 0.35)
    LENS.append([n, round(t_on + (0.4 if n == 1 else 0.6), 3), round(tw(c) - 0.3, 3), n * 1.7])
    # RÉVÉLATION : tambour (pendant le 3e chrono), flash d'écran, image nette, tampon du nom
    F.A(f'tl.to("{z}",{{scale:1,x:0,y:0,duration:0.5,ease:"power3.out"}},{tr-0.12:.3f});')
    F.A(f'tl.to("#f{n}c",{{filter:"blur(0px)",duration:0.3}},{tr-0.12:.3f});tl.set("#f{n}c",{{filter:"none"}},{tr+0.2:.3f});')
    F.A(f'tl.fromTo("#scFl",{{opacity:0.9}},{{opacity:0,duration:0.45,ease:"power2.out",immediateRender:false}},{tr-0.08:.3f});')
    zr(tr, "1,0")
    F.S("revelation", tr, 0.35); F.S("impact-bass-1", tr, 0.3)
    F.pousse_camera("#push", tr, 0.03)
    H.append(f'<div id="st{n}" style="position:absolute;left:60px;width:960px;top:{SY+SH-300}px;text-align:center;z-index:13;opacity:0">'
             f'<span style="display:inline-block;padding:10px 34px;border:10px solid {ROUGE};border-radius:18px;color:#fff;background:rgba(220,36,31,.88);'
             f'font-size:{96 if len(L["nom"]) < 17 else 84}px;font-weight:800;letter-spacing:.03em;white-space:nowrap;box-shadow:0 18px 40px rgba(0,0,0,.6)">{L["nom"]}</span></div>')
    F.A(f'tl.fromTo("#st{n}",{{opacity:0,scale:2.4,rotation:-14,filter:"blur(12px)"}},{{opacity:1,scale:1,rotation:-6,filter:"blur(0px)",duration:0.3,ease:"back.out(1.7)",immediateRender:false}},{tr-0.05:.3f});')
    F.A(f'tl.set("#st{n}",{{filter:"none"}},{tr+0.3:.3f});')
    F.impact_secousse("#cam", tr + 0.22, 10) if n in (1, 4) else None
    for kk in range(10):
        ang = kk / 10 * 2 * math.pi; cc = (VERTV, JAUNE, ROUGE)[kk % 3]
        H.append(f'<div id="cf{n}_{kk}" style="position:absolute;left:526px;top:{SY+SH-240}px;width:28px;height:28px;border-radius:{"50%" if kk%2 else "4px"};background:{cc};opacity:0;z-index:12"></div>')
        F.A(f'tl.fromTo("#cf{n}_{kk}",{{opacity:1,x:0,y:0}},{{opacity:0,x:{math.cos(ang)*460:.0f},y:{math.sin(ang)*330:.0f},rotation:220,duration:0.85,ease:"power3.out",immediateRender:false}},{tr:.3f});')
    # nom dans la zone de texte + ville
    H.append(f'<div id="nm{n}" class="ln" style="top:{LT+10}px;font-size:110px;color:{JAUNE};opacity:0">{L["affiche"]}</div>')
    F.A(f'tl.fromTo("#nm{n}",{{opacity:0,y:60,filter:"blur(10px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.32,ease:"back.out(1.6)",immediateRender:false}},{tw(r, 1 if len(TT[r]) > 1 else 0):.3f});')
    F.A(f'tl.set("#nm{n}",{{filter:"none"}},{tw(r, 1 if len(TT[r]) > 1 else 0)+0.3:.3f});')
    F.A(f'tl.to("#nm{n}",{{y:-30,scale:0.62,transformOrigin:"0 0",duration:0.4,ease:"power3.inOut"}},{max(tr+0.5, tf0-0.35):.3f});')
    # CARTE : la photo se range en polaroïd, l'écran devient satellite
    tm0 = max(tr + 0.75, tf0 - 0.6)
    F.A(f'tl.to("#st{n}",{{opacity:0,y:-80,scale:0.7,filter:"blur(10px)",duration:0.3}},{tm0-0.2:.3f});')
    F.A(f'tl.to("#f{n}",{{opacity:0,duration:0.3}},{tm0+0.25:.3f});')
    F.A(f'tl.fromTo("#po{n}",{{opacity:1,x:300,y:300,scale:3.2,rotation:0}},{{opacity:1,x:0,y:0,scale:1,rotation:-5,duration:0.6,ease:"power3.inOut",immediateRender:false}},{tm0:.3f});')
    F.S("papier-glisse", tm0 + 0.2, 0.3)
    F.A(f'tl.to("#mapw",{{opacity:1,duration:0.35}},{tm0+0.1:.3f});')
    F.A(f'tl.set("#cam1",{{textContent:"SAT 0{n}"}},{tm0+0.1:.3f});tl.set("#cam1",{{textContent:"CAM 0{n+1 if n < 4 else 1}"}},{t_off:.3f});')
    lon0 = L["lon"] + (70, -60, 90, -80)[n - 1]
    k0 = tm0 + 0.15
    st = [[lon0, 12, math.log(300)], [L["lon"], 2, math.log(330)], [18, 0, math.log(780)], [14.8, -1.6, math.log(3600)], [L["lon"], L["lat"], math.log(L["zoom_fin"])]]
    durs = [0.75, 0.6, 0.6, 0.75]
    tk = k0
    for i in range(4):
        MAPKF.append([round(tk, 3), round(tk + durs[i], 3), st[i], st[i + 1]]); tk += durs[i]
        F.S("whoosh-short", tk - durs[i] * 0.5, 0.22)
    t_pin = tk
    MAPKF.append([round(t_pin, 3), t_off, st[4], [L["lon"], L["lat"], math.log(L["zoom_fin"] * 1.15)]])
    PINS.append([n, round(t_pin, 3), L["lon"], L["lat"]])
    F.A(f'tl.fromTo("#pin",{{opacity:0,y:-200}},{{opacity:1,y:0,duration:0.45,ease:"bounce.out",immediateRender:false}},{t_pin-0.1:.3f});')
    F.A(f'tl.fromTo("#pinR",{{opacity:1,scale:0.2}},{{opacity:0,scale:1.6,duration:0.8,ease:"power2.out",repeat:1,immediateRender:false}},{t_pin+0.25:.3f});')
    F.S("thump", t_pin + 0.3, 0.3); F.S("pop", t_pin + 0.3, 0.2)
    F.A(f'tl.set("#coord",{{opacity:1}},{k0:.3f});tl.set("#coord",{{opacity:0}},{t_off:.3f});')
    POINTS_T.append([round(k0, 3), round(t_pin, 3), L["lon"], L["lat"]])
    bid = bloc(f, size=74, top=LT + 100)
    sortie(bid, tf1 + 0.45)
    F.A(f'tl.to("#nm{n}",{{opacity:0,filter:"blur(8px)",duration:0.25}},{tf1+0.4:.3f});')
    F.A(f'tl.set("#pin",{{opacity:0}},{t_off:.3f});')
    F.A(f'tl.set("#mapw,#po{n}",{{opacity:0}},{t_off:.3f});')
    H.append(f'<div class="hudtxt" id="cr{n}" style="left:80px;top:{LT+300}px;font-size:26px;color:rgba(255,255,255,.55);opacity:0;z-index:10">Photo : {L["credit"]} (Wikimedia Commons)</div>')
    F.A(f'tl.to("#cr{n}",{{opacity:1,duration:0.3}},{tr+0.2:.3f});tl.to("#cr{n}",{{opacity:0,duration:0.3}},{tf1+0.3:.3f});')

# ================================================================== INTRO (le crochet dès la 1re image)
# 1re image : l'écran est déjà allumé sur la photo 1 pixelisée, loupe qui balaie, STOP qui claque.
H.append(f'<div id="stop" style="position:absolute;left:0;width:1080px;top:{SY+300}px;text-align:center;font-size:300px;font-weight:800;color:{JAUNE};'
         f'line-height:1;z-index:13;text-shadow:0 0 50px rgba(0,0,0,.8),0 12px 0 {ROUGE}">STOP&nbsp;!</div>')
t_stop = tw("hook")
F.A(f'tl.fromTo("#stop",{{opacity:1,scale:2.2,filter:"blur(8px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.22,ease:"back.out(2)"}},0);')
F.A('tl.set("#stop",{filter:"none"},0.23);')
F.S("impact-bass-1", 0.05, 0.35); F.S("static-tv", 0.0, 0.25)
F.impact_secousse("#cam", 0.2, 14)
F.A(f'tl.to("#stop",{{opacity:0,scale:0.5,y:-300,filter:"blur(10px)",duration:0.3,ease:"power2.in"}},{tw("hook",1)-0.2:.3f});')
F.A(f'tl.fromTo("#neige",{{opacity:0.7}},{{opacity:0,duration:0.5,immediateRender:false}},0);')
hb = bloc("hook", size=84, top=LT + 40, style="volet")
sortie(hb, tw("titre"))
# titre : ZOOM / MYSTÈRE au-dessus de l'écran, puis il se range dans le HUD
H.append(f'<div id="tit" style="position:absolute;left:0;top:{SY+250}px;width:1080px;text-align:center;z-index:13;opacity:0">'
         f'<div style="font-size:84px;font-weight:700;color:#fff;text-shadow:0 6px 20px #000">Bienvenue dans</div>'
         f'<div id="tit1" style="font-size:250px;font-weight:800;color:{JAUNE};line-height:.95;text-shadow:0 12px 0 {VERT},0 0 50px rgba(0,0,0,.8)">ZOOM</div>'
         f'<div id="tit2" style="font-size:190px;font-weight:800;color:#fff;line-height:.95;text-shadow:0 12px 0 {ROUGE},0 0 50px rgba(0,0,0,.8)">MYSTÈRE</div></div>')
tt0 = tw("titre")
F.A(f'tl.fromTo("#tit",{{opacity:0,scale:0.6,filter:"blur(12px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.34,ease:"back.out(1.8)",immediateRender:false}},{tt0-0.05:.3f});')
F.A(f'tl.set("#tit",{{filter:"none"}},{tt0+0.3:.3f});')
F.A(f'tl.fromTo("#tit1",{{scale:1.6,opacity:0}},{{scale:1,opacity:1,duration:0.3,ease:"back.out(2.4)",immediateRender:false}},{tm("titre","Zoom")-0.05:.3f});')
F.A(f'tl.fromTo("#tit2",{{y:120,opacity:0}},{{y:0,opacity:1,duration:0.3,ease:"back.out(2)",immediateRender:false}},{tm("titre","Mystère")-0.05:.3f});')
F.S("whoosh-impact", tm("titre", "Zoom"), 0.35); F.S("impact-bass-1", tm("titre", "Mystère"), 0.3)
F.A(f'tl.to("#tit",{{scale:0.22,x:-330,y:-{SY+250-150},opacity:0,duration:0.5,ease:"power3.inOut",transformOrigin:"540px 0px"}},{tfin("titre")+0.05:.3f});')
F.A(f'tl.fromTo("#hudT",{{opacity:0,scale:1.4}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(2)",immediateRender:false}},{tfin("titre")+0.4:.3f});')
F.A(f'tl.fromTo("#hudL",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:0.3,immediateRender:false}},{tfin("titre")+0.5:.3f});')
F.S("whoosh-short", tfin("titre") + 0.2, 0.3)
# règles : 4 · 3 · échelle de points 3 / 2 / 1
rb = bloc("regles", size=84, top=LT + 40, style="volet")
sortie(rb, tw("l1a") - 0.1)
F.A(f'tl.fromTo("#hudP",{{opacity:0,scale:0.3,rotation:-20}},{{opacity:1,scale:1,rotation:0,duration:0.4,ease:"back.out(2.2)",immediateRender:false}},{tm("regles","trois",1)-0.05:.3f});')
F.S("ding-vrai", tm("regles", "trois", 1), 0.25)
F.A(f'tl.to("#hudPc",{{y:-220,duration:0.4,ease:"back.out(1.6)"}},{tm("regles","seul")-0.1:.3f});tl.to("#hudPc",{{y:0,duration:0.4,ease:"back.out(1.6)"}},{tw("l1a")-0.2:.3f});')
F.S("point-perdu", tm("regles", "seul"), 0.3)

# ================================================================== PAUSE « tu as combien sur 6 ? » : la télé s'éteint
tp0 = tw("pause")
L2 = LIEUX[1]
def crt_off(tt):
    F.A(f'tl.to("#sc",{{scaleY:0.012,filter:"brightness(3)",duration:0.22,ease:"power3.in"}},{tt:.3f});')
    F.A(f'tl.to("#sc",{{scaleX:0.0,duration:0.16,ease:"power3.in"}},{tt+0.22:.3f});')
    F.A(f'tl.set("#sc",{{scaleX:1,scaleY:1,filter:"none"}},{tt+0.42:.3f});')
    F.S("crt-off", tt + 0.1, 0.35)
def crt_on(tt):
    F.A(f'tl.fromTo("#sc",{{scaleX:0.02,scaleY:0.012,filter:"brightness(3)"}},{{scaleX:1,duration:0.16,ease:"power3.out",immediateRender:false}},{tt:.3f});')
    F.A(f'tl.to("#sc",{{scaleY:1,filter:"brightness(1)",duration:0.24,ease:"power3.out"}},{tt+0.16:.3f});')
    F.A(f'tl.set("#sc",{{filter:"none"}},{tt+0.42:.3f});')
    F.A(f'tl.fromTo("#neige",{{opacity:0.85}},{{opacity:0,duration:0.6,immediateRender:false}},{tt+0.1:.3f});')
    F.S("crt-on", tt, 0.35); F.S("static-tv", tt + 0.15, 0.25)
crt_off(tfin("l2f") + 0.05)
H.append(f'<div id="pz" style="position:absolute;left:{SX}px;top:{SY}px;width:{SW}px;height:{SH}px;z-index:6;opacity:0;text-align:center">'
         f'<div id="pzS" style="position:absolute;left:0;width:{SW}px;top:90px;font-size:230px;font-weight:800;color:{ROUGE};line-height:1;text-shadow:0 10px 0 rgba(0,0,0,.4)">STOP&nbsp;!</div>'
         f'<div id="pzN" style="position:absolute;left:0;width:{SW}px;top:360px;font-size:300px;font-weight:800;color:#fff;line-height:1;white-space:nowrap">'
         f'<span id="pzQ" style="color:{JAUNE};display:inline-block">?</span><span style="font-size:190px">/6</span></div>'
         f'<div id="pzE" class="emo" style="left:{SW/2-110}px;top:660px;width:220px;font-size:180px">👁️</div></div>')
F.A(f'tl.set("#pz",{{opacity:1}},{tp0-0.1:.3f});')
F.A(f'tl.fromTo("#pzS",{{opacity:0,scale:2}},{{opacity:1,scale:1,duration:0.25,ease:"back.out(2)",immediateRender:false}},{tp0-0.05:.3f});'); F.S("impact-bass-1", tp0, 0.3)
popin("#pzN", tm("pause", "combien") - 0.05, "pop", 0.25)
F.A(f'tl.to("#pzQ",{{rotation:18,duration:0.2,yoyo:true,repeat:7}},{tm("pause","combien")+0.3:.3f});')
F.A('tl.set("#pzE",{opacity:0},0);')
popin("#pzE", tm("pause", "vois") - 0.1, "pop", 0.3)
F.A(f'tl.to("#pzE",{{scale:1.25,duration:0.18,yoyo:true,repeat:3}},{tm("pause","vois")+0.25:.3f});')
pb = bloc("pause", size=80, top=LT + 40, style="volet")
H.append(f'<div id="pzC" class="pill" style="left:560px;top:{LT-10}px;font-size:46px;background:#fff;color:{NUIT};opacity:0;z-index:11"><span style="{EMO}">💬</span> Écris-le&nbsp;!</div>')
popin("#pzC", tm("pause", "commentaire"), "click", 0.3)
t_l3 = tw("l3a")
sortie(pb, t_l3 - 0.5)
F.A(f'tl.to("#pz,#pzC",{{opacity:0,duration:0.2}},{t_l3-0.7:.3f});')
crt_on(t_l3 - 0.75)

# transitions entre lieux
# 1 -> 2 : l'épingle de la carte devient un cercle qui ouvre le lieu 2 (forme -> forme)
F.cercle_qui_ouvre("#pin", TON[2] - 1.0, 540, 750, NUIT2)
# 3 -> 4 : changement de chaîne (glitch + neige + fouet de l'écran)
tg = TON[4] - 0.22
F.A(f'tl.fromTo("#sc",{{x:0,filter:"blur(0px)"}},{{x:-60,filter:"blur(10px) hue-rotate(90deg)",duration:0.12,ease:"power3.in",yoyo:true,repeat:3,immediateRender:false}},{tg:.3f});')
F.A(f'tl.set("#sc",{{x:0,filter:"none"}},{tg+0.5:.3f});')
F.A(f'tl.fromTo("#neige",{{opacity:0.9}},{{opacity:0,duration:0.7,immediateRender:false}},{tg:.3f});')
F.S("glitch-1", tg, 0.35); F.S("static-tv", tg + 0.1, 0.3); F.S("whoosh", tg + 0.2, 0.35)
F.A(f'tl.set("#cam1",{{textContent:"CAM 04"}},{tg+0.2:.3f});')

# ================================================================== FIN : score sur 12 (iris tricolore)
ts = tw("score")
F.S("riser", tfin("l4f") - 0.6, 0.25)
F.iris(tfin("l4f") + 0.1, JAUNE, NUIT, cx=540, cy=750)
F.A(f'tl.set("#scw,#halo,#led,#hudL,#hudP",{{opacity:0}},{tfin("l4f")+1.0:.3f});')
H.append(f'<div id="f1t" class="ln" style="top:330px;width:920px;font-size:120px;opacity:0;z-index:12">Ton score <span class="ac">sur 12&nbsp;?</span></div>')
F.A(f'tl.fromTo("#f1t",{{opacity:0,y:-80,filter:"blur(12px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.34,ease:"back.out(1.6)",immediateRender:false}},{ts:.3f});')
F.A(f'tl.set("#f1t",{{filter:"none"}},{ts+0.35:.3f});')
rows = [("12/12", "vrai guide du Congo", VERTV, tm("score", "Douze", 1)), ("8 à 11", "solide", JAUNE, tm("score", "Huit")), ("< 8", "sors de la maison&nbsp;!", "#ff5148", tm("score", "Moins"))]
H.append('<div class="grp" id="sb" style="z-index:12">' + "".join(
    f'<div id="sb{k}" style="position:absolute;left:80px;top:{620+k*210}px;width:880px;height:170px;border-radius:30px;background:rgba(0,0,0,.35);border:6px solid {c};display:flex;align-items:center;gap:30px;padding:0 36px;opacity:0">'
    f'<div style="font-size:96px;font-weight:800;color:{c};white-space:nowrap">{a}</div><div style="font-size:64px;font-weight:700;color:#fff;white-space:nowrap">{b}</div></div>'
    for k, (a, b, c, _) in enumerate(rows)) + '</div>')
for k, (a, b, c, ti) in enumerate(rows):
    F.A(f'tl.fromTo("#sb{k}",{{opacity:0,rotationX:-90,transformOrigin:"50% 0%"}},{{opacity:1,rotationX:0,duration:0.4,ease:"back.out(1.6)",immediateRender:false}},{ti-0.1:.3f});')
    F.S("ding-vrai" if k == 0 else "pop", ti, 0.25)
F.A(f'tl.to("#sb2",{{x:-12,duration:0.05,yoyo:true,repeat:5}},{tm("score","maison"):.3f});')
tc0 = tw("cta")
F.A(f'tl.to("#f1t,#sb",{{opacity:0,y:-80,filter:"blur(10px)",duration:0.3}},{tc0-0.35:.3f});')

# ================================================================== FIN : appel à l'action + photo de profil (repris du modèle validé)
cb = bloc("cta", size=84, top=300, style="volet")
H.append(f'<div id="fC" class="pill" style="left:200px;top:600px;font-size:56px;background:#fff;color:{NUIT};opacity:0;z-index:12"><span style="{EMO}">💬</span> 9/12 · @ton_ami <span style="{EMO}">😂</span></div>')
popin("#fC", tm("cta", "l'ami") - 0.1, "pop", 0.3)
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
ICON_SHARE = '<svg width="96" height="96" viewBox="0 0 24 24"><path d="M14 4l7 7-7 7v-4c-5 0-8.5 1.6-11 5 1-5 4-10 11-11V4z" fill="#fff"/></svg>'
ICON_SAVE = '<svg width="90" height="90" viewBox="0 0 24 24"><path id="svB" d="M6 3h12v18l-6-4-6 4z" fill="none" stroke="#fff" stroke-width="2.4" stroke-linejoin="round"/></svg>'
ICON_SUB = '<svg width="96" height="96" viewBox="0 0 24 24"><circle cx="10" cy="8" r="4" fill="#fff"/><path d="M2 21c0-4.4 3.6-7 8-7s8 2.6 8 7z" fill="#fff"/><path d="M19 7v6M16 10h6" stroke="#fff" stroke-width="2.4"/></svg>'
BTN = [("cS", "S’abonner", ICON_SUB, ROUGE, 110, tm("cta", "Abonne-toi")), ("cP", "Partager", ICON_SHARE, "#1d9bf0", 410, tm("cta", "Partage")),
       ("cE", "Enregistrer", ICON_SAVE, "#d9a400", 710, tm("cta", "enregistre-la"))]
for bid, lab, ico, colr, x, ti in BTN:
    H.append(f'<div id="{bid}" style="position:absolute;left:{x}px;top:1395px;width:260px;height:250px;opacity:0;z-index:12;text-align:center">'
             f'<div id="{bid}c" style="margin:0 auto;width:170px;height:170px;border-radius:50%;background:rgba(255,255,255,.14);border:5px solid rgba(255,255,255,.5);display:flex;align-items:center;justify-content:center">{ico}</div>'
             f'<div style="font-size:50px;font-weight:800;color:#fff;margin-top:10px;white-space:nowrap">{lab}</div></div>')
H.append(f'<div class="emo hid" id="hand" style="left:0;top:0;width:150px;font-size:130px;z-index:15">👆🏾</div>')
H.append(f'<div id="fE" class="pill" style="left:150px;top:620px;font-size:52px;background:{JAUNE};color:{NUIT};opacity:0;z-index:12">Vendredi prochain&nbsp;: nouveau Zoom Mystère</div>')
ta0 = tm("cta", "Abonne-toi") - 0.9
sortie(cb, tm("cta", "Abonne-toi") - 0.3)
F.A(f'tl.to("#fC",{{opacity:0,y:-40,duration:0.2}},{tm("cta","Abonne-toi")-0.3:.3f});')
F.A(f'tl.fromTo("#avR",{{opacity:0,scale:0.2,rotation:-180}},{{opacity:1,scale:1,rotation:0,duration:0.6,ease:"back.out(1.6)",immediateRender:false}},{ta0:.3f});')
F.A(f'tl.fromTo("#avP",{{opacity:0,scale:0.2}},{{opacity:1,scale:1,duration:0.55,ease:"back.out(1.8)",immediateRender:false}},{ta0+0.05:.3f});')
F.A(f'tl.to("#avR",{{rotation:360,duration:{TOTAL-ta0:.2f},ease:"none"}},{ta0+0.6:.3f});')
popin("#avN", ta0 + 0.3, None); popin("#avPlus", ta0 + 0.4, "pop", 0.3)
F.S("whoosh", ta0, 0.35)
for i_, (bid, lab, ico, colr, x, ti) in enumerate(BTN):
    popin(f"#{bid}", ta0 + 0.2 + i_ * 0.1, None)
F.A('tl.set("#hand",{x:540,y:1900},0);')
def tape(bid, x, tt, colr):
    hx, hy = x + 130 - 40, 1500
    F.A(f'tl.to("#hand",{{opacity:1,x:{hx},y:{hy},duration:0.35,ease:"power3.out"}},{tt-0.4:.3f});')
    F.A(f'tl.to("#hand",{{scale:0.82,duration:0.08}},{tt-0.04:.3f});tl.to("#hand",{{scale:1,duration:0.2,ease:"back.out(3)"}},{tt+0.06:.3f});')
    F.A(f'tl.to("#{bid}c",{{backgroundColor:"{colr}",borderColor:"#fff",scale:1.15,duration:0.15}},{tt:.3f});tl.to("#{bid}c",{{scale:1,duration:0.3,ease:"back.out(3)"}},{tt+0.15:.3f});')
    F.S("click", tt, 0.4)
    for k in range(6):
        a = -math.pi / 2 + (k - 2.5) * 0.45; c = (VERTV, JAUNE, ROUGE)[k % 3]
        H.append(f'<div id="{bid}k{k}" style="position:absolute;left:{x+130-12}px;top:1450px;width:24px;height:24px;border-radius:50%;background:{c};opacity:0;z-index:13"></div>')
        F.A(f'tl.fromTo("#{bid}k{k}",{{opacity:1,x:0,y:0}},{{opacity:0,x:{math.cos(a)*170:.0f},y:{math.sin(a)*170:.0f},duration:0.6,ease:"power3.out",immediateRender:false}},{tt:.3f});')
tape("cS", 110, BTN[0][5], ROUGE)
F.A(f'tl.to("#avPlus",{{rotation:90,opacity:0,scale:0.4,duration:0.2}},{BTN[0][5]+0.05:.3f});')
F.A(f'tl.fromTo("#avOk",{{opacity:0,scale:0.4,rotation:-90}},{{opacity:1,scale:1,rotation:0,duration:0.3,ease:"back.out(2.5)",immediateRender:false}},{BTN[0][5]+0.15:.3f});'); F.S("ding-vrai", BTN[0][5] + 0.15, 0.3)
tape("cP", 410, BTN[1][5], "#1d9bf0")
for k in range(3):
    H.append(f'<div id="shr{k}" style="position:absolute;left:500px;top:1440px;opacity:0;z-index:13">{ICON_SHARE}</div>')
    F.A(f'tl.fromTo("#shr{k}",{{opacity:1,x:0,y:0,scale:0.6}},{{opacity:0,x:{(k-1)*260},y:-420,scale:1.1,duration:0.9,ease:"power2.out",immediateRender:false}},{BTN[1][5]+0.1+k*0.08:.3f});')
F.S("whoosh-short", BTN[1][5] + 0.1, 0.3)
tape("cE", 710, BTN[2][5], "#d9a400")
F.A(f'tl.to("#svB",{{attr:{{fill:"#fff"}},duration:0.15}},{BTN[2][5]:.3f});'); F.S("sparkle", BTN[2][5] + 0.1, 0.25)
F.A(f'tl.to("#hand",{{opacity:0,y:1900,duration:0.4,ease:"power2.in"}},{BTN[2][5]+0.8:.3f});')
popin("#fE", tm("cta", "Rendez-vous"), "pop", 0.3)
F.A(f'tl.to("#fE",{{scale:1.05,duration:0.3,yoyo:true,repeat:3}},{tm("cta","Rendez-vous")+0.4:.3f});')
tsig = tw("sig")
F.A(f'tl.to("#cS,#cP,#cE,#fE,#avN,#avOk",{{opacity:0,y:-60,filter:"blur(10px)",duration:0.3}},{tsig-0.45:.3f});')
F.A(f'tl.to("#av",{{y:-490,scale:0.62,transformOrigin:"540px 1040px",duration:0.6,ease:"power3.inOut"}},{tsig-0.45:.3f});')
H.append(f'<div class="grp" id="sig" style="z-index:14">'
         f'<div id="sg1" style="position:absolute;left:0;width:1080px;top:880px;text-align:center;font-size:96px;font-weight:700;color:#fff;opacity:0">Moi, le Raconteur,</div>'
         f'<div id="sg2" style="position:absolute;left:0;width:1080px;top:1010px;text-align:center;font-size:128px;font-weight:800;color:{JAUNE};line-height:1.05;opacity:0">je ne fais que<br>raconter&nbsp;!</div>'
         f'<div id="sg3" style="position:absolute;left:300px;top:1330px;width:480px;height:14px;border-radius:7px;background:linear-gradient(90deg,{VERT} 33%,{JAUNE} 33% 66%,{ROUGE} 66%);opacity:0"></div></div>')
F.A(f'tl.fromTo("#sg1",{{opacity:0,y:-60,filter:"blur(10px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.34,ease:"back.out(1.6)",immediateRender:false}},{tsig-0.05:.3f});')
F.A(f'tl.fromTo("#sg2",{{opacity:0,scale:1.6,filter:"blur(14px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.36,ease:"back.out(1.8)",immediateRender:false}},{tm("sig","je")-0.05:.3f});')
F.A(f'tl.set("#sg1,#sg2",{{filter:"none"}},{tm("sig","je")+0.4:.3f});')
F.A(f'tl.fromTo("#sg3",{{opacity:1,scaleX:0}},{{opacity:1,scaleX:1,duration:0.5,ease:"power3.out",immediateRender:false}},{tm("sig","raconter",0)+0.1:.3f});')
F.impact_secousse("#cam", tm("sig", "je") + 0.25, 12)
F.S("sparkle", tfin("sig"), 0.3)
F.A(f'tl.fromTo("#sig",{{scale:1}},{{scale:1.06,duration:{TOTAL-tsig:.2f},ease:"none",immediateRender:false}},{tsig:.3f});')

# ================================================================== MOUVEMENTS CONTINUS
F.camera("#cam", 0, TOTAL, 1.0, 1.05, 0.3)
F.A(f'tl.fromTo("#scan",{{y:0}},{{y:{SH+80},duration:1.6,ease:"none",repeat:{int(TOTAL/1.6)},immediateRender:false}},0);')
F.A(f'tl.fromTo("#rec",{{opacity:1}},{{opacity:0.15,duration:0.5,ease:"steps(1)",yoyo:true,repeat:{int(TOTAL/0.5)},immediateRender:false}},0);')
F.A(f'tl.fromTo("#halo",{{rotation:0}},{{rotation:360,duration:{TOTAL},ease:"none"}},0);')
F.A(f'tl.fromTo("#mur",{{y:0}},{{y:-222,duration:{TOTAL},ease:"none"}},0);')
F.A(f'tl.fromTo("#reti",{{rotation:0}},{{rotation:90,duration:2.4,ease:"power2.inOut",yoyo:true,repeat:{int(TOTAL/2.4)},immediateRender:false}},0);')
t_hb = tfin("titre") + 0.8
F.A(f'tl.fromTo("#hudT",{{scale:1}},{{scale:1.04,duration:1.2,ease:"sine.inOut",yoyo:true,repeat:{int((TOTAL-t_hb)/1.2)},immediateRender:false}},{t_hb:.3f});')
import random
random.seed(7)
for k in random.sample(MONS, 14):   # quelques écrans du mur qui clignotent (couleurs du drapeau)
    c = (VERT, JAUNE, ROUGE)[k % 3]; per = 0.4 + random.random() * 1.2
    F.A(f'tl.fromTo("#mon{k}",{{backgroundColor:"#062413"}},{{backgroundColor:"{c}",duration:{per:.2f},ease:"steps(2)",yoyo:true,repeat:{int(TOTAL/per)},immediateRender:false}},{random.random()*2:.2f});')

for wid, tt, sty in ENT:
    if sty == "volet": F.mot_volet(f"#{wid}", tt); F.A(f'tl.set("#{wid}",{{opacity:1}},{tt-0.05:.3f});')
    else:
        F.A(f'tl.fromTo("#{wid}",{{opacity:0,y:20,filter:"blur(8px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.3,ease:"power3.out",immediateRender:false}},{tt-0.05:.3f});')
        F.A(f'tl.set("#{wid}",{{filter:"none"}},{tt+0.28:.3f});')
        F.brouillage(wid, tt - 0.05, 0.35)
F.sfx = [e for e in F.sfx if e[0] != "typing"]       # le brouillage de chaque mot : on garde 1 son de frappe par segment
for sid in INDICES + [f"l{n}f" for n in range(1, 5)]:
    F.S("typing", tw(sid, -min(len(TT[sid]), 6)), 0.14)

# ================================================================== HORLOGE : carte d3, loupe, coordonnées, neige, timecode
C = SK + "/assets/cartes/"
def simpl(rings, tol):
    out = []
    for r in rings:
        keep = [r[0]]
        for p in r[1:]:
            if abs(p[0] - keep[-1][0]) + abs(p[1] - keep[-1][1]) >= tol: keep.append([round(p[0], 3), round(p[1], 3)])
        if len(keep) > 3: out.append(keep + [keep[0]])
    return out
def rings(g): return g["coordinates"] if g["type"] == "Polygon" else [r for pp in g["coordinates"] for r in pp]
monde = json.load(open(C + "monde.geojson"))
land = {"type": "MultiPolygon", "coordinates": [[r] for f in monde["features"] for r in simpl(rings(f["geometry"]), 0.25)]}
n10 = {f["properties"]["ADM0_A3"]: f for f in json.load(open(C + "geo/ne_10m_admin_0_countries.geojson"))["features"] if f["properties"]["ADM0_A3"] in ("COG", "COD")}
cog = {"type": "MultiPolygon", "coordinates": [[r] for r in simpl(rings(n10["COG"]["geometry"]), 0.012)]}
cod = {"type": "MultiPolygon", "coordinates": [[r] for r in simpl(rings(n10["COD"]["geometry"]), 0.03)]}
riv = [f["geometry"] for f in json.load(open(C + "fleuves-region.geojson"))["features"] if f["properties"]["name"] in ("Congo", "Kouilou", "Niari", "Sangha", "Ubangi")]
rivm = {"type": "MultiLineString", "coordinates": [[[round(x, 3), round(y, 3)] for x, y in s] for g in riv for s in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]])]}
villes = {f["properties"]["name"]: f["geometry"]["coordinates"] for f in json.load(open(C + "villes-congo-rdc.geojson"))["features"]}
VIL = [villes["Brazzaville"], villes["Kinshasa"], villes["Pointe-Noire"]]
d3src = open(C + "js/d3-array.min.js").read() + "\n" + open(C + "js/d3-geo.min.js").read()
F.js.insert(0, d3src)
F.A("const GEO=" + json.dumps({"land": land, "cog": cog, "cod": cod, "riv": rivm}, separators=(",", ":")) + ";")
F.A("const MAPKF=" + json.dumps(MAPKF) + ";const LENS=" + json.dumps(LENS) + ";const PINS=" + json.dumps(PINS) + ";const VIL=" + json.dumps(VIL) + ";const PTS=" + json.dumps(POINTS_T) + ";")
F.A(f"const SCX={SCX},SCY={SCY},SW={SW},SH={SH};")
F.A(r"""
const PR=d3.geoOrthographic().translate([SCX,SCY]).clipAngle(90).precision(0.3), GP=d3.geoPath(PR), GRAT=d3.geoGraticule10();
const $=id=>document.getElementById(id);
const E_={sph:$("mSph"),grat:$("mGrat"),land:$("mLand"),cog:$("mCog"),cod:$("mCod"),riv:$("mRiv"),pin:$("pinw"),coord:$("coord"),tc:$("tc"),turb:$("turb"),lensR:$("lensR")};
const VILEL=[0,1,2].map(i=>$("cv"+i));
const ez=p=>p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2;
function camAt(t){let last=null;for(const k of MAPKF){if(t>=k[0]&&t<=k[1]){const p=ez((t-k[0])/(k[1]-k[0]));let l0=k[2][0],l1=k[3][0];return [l0+(l1-l0)*p,k[2][1]+(k[3][1]-k[2][1])*p,k[2][2]+(k[3][2]-k[2][2])*p];}if(t>k[1])last=k[3];}return last;}
function dms(v,pos,neg){const a=Math.abs(v),d=Math.floor(a),m=Math.floor((a-d)*60);return String(d).padStart(2,"0")+"°"+String(m).padStart(2,"0")+"′"+(v<0?neg:pos);}
let lastMap=-1;
function paintAll(t){
 const c=camAt(t);
 if(c){const key=c.map(v=>v.toFixed(4)).join();if(key!==lastMap){lastMap=key;const s=Math.exp(c[2]);PR.scale(s).rotate([-c[0],-c[1]]);
   E_.sph.setAttribute("d",GP({type:"Sphere"})||"");E_.grat.setAttribute("d",s<5000?(GP(GRAT)||""):"");
   E_.land.setAttribute("d",GP(GEO.land)||"");E_.cod.setAttribute("d",s>1500?(GP(GEO.cod)||""):"");E_.cog.setAttribute("d",GP(GEO.cog)||"");
   E_.riv.setAttribute("d",s>1500?(GP(GEO.riv)||""):"");E_.riv.setAttribute("stroke-width",Math.min(14,2+s/4000).toFixed(1));
   E_.land.style.opacity=s>9000?"0.35":"1";
   let pp=null;for(const q of PINS){if(t>=q[1]-0.2)pp=PR([q[2],q[3]]);}
   for(let i=0;i<3;i++){const p=PR(VIL[i]);const loin=!pp||!p||Math.hypot(p[0]-pp[0],p[1]-pp[1])>70;const vis=s>2500&&loin&&p&&p[0]>-50&&p[0]<SW+50&&p[1]>-50&&p[1]<SH+50;VILEL[i].style.opacity=vis?"1":"0";if(p)VILEL[i].style.transform="translate("+p[0].toFixed(1)+"px,"+p[1].toFixed(1)+"px)";}
   let pin=null;for(const q of PINS){if(t>=q[1]-0.2)pin=q;}if(pin){const p=PR([pin[2],pin[3]]);if(p)E_.pin.style.transform="translate("+p[0].toFixed(1)+"px,"+p[1].toFixed(1)+"px)";}
 }}
 for(const q of PTS){if(t>=q[0]&&t<q[1]+3){const p=Math.min(1,Math.max(0,(t-q[0])/(q[1]-q[0])));const e=ez(p);
   const la=-60+(q[3]+60)*e+(p<1?Math.sin(t*40)*3*(1-p):0), lo=120+(q[2]-120)*e+(p<1?Math.cos(t*33)*5*(1-p):0);E_.coord.textContent=dms(la,"N","S")+" "+dms(lo,"E","O");}}
 const s=Math.floor(t), fr=Math.floor((t-s)*30);E_.tc.textContent="00:"+String(s/60|0).padStart(2,"0")+":"+String(s%60).padStart(2,"0")+":"+String(fr).padStart(2,"0");
 E_.turb.setAttribute("seed",String(1+Math.floor(t*30)%97));
 let on=false;
 for(const L of LENS){const el=$("f"+L[0]+"L");if(t>=L[1]-0.05&&t<=L[2]+0.35){const a=Math.min(1,(t-L[1])/0.35),b=Math.min(1,Math.max(0,(L[2]+0.3-t)/0.3));const R=125*Math.min(a,b);
   const x=SCX+330*Math.sin(t*1.1+L[3]), y=SCY+250*Math.sin(t*1.63+L[3]*2);
   el.style.clipPath="circle("+R.toFixed(1)+"px at "+x.toFixed(1)+"px "+y.toFixed(1)+"px)";E_.lensR.style.transform="translate("+x.toFixed(1)+"px,"+y.toFixed(1)+"px) scale("+(R/125).toFixed(3)+")";on=true;}
   else el.style.clipPath="circle(0px at 0px 0px)";}
 E_.lensR.style.opacity=on?"1":"0";
}
let _zc=0;const ZC={};Object.defineProperty(ZC,"t",{get(){return _zc;},set(v){_zc=v;paintAll(v);}});paintAll(0);""")
F.A(f'tl.fromTo(ZC,{{t:0}},{{t:{TOTAL},duration:{TOTAL},ease:"none"}},0);')
for n in range(1, 5):   # le son de la loupe qui « accroche » un détail
    L_ = LENS[n - 1]
    for k in range(int((L_[2] - L_[1]) / 2.2)):
        F.S("bip-scan", L_[1] + 0.8 + k * 2.2, 0.12)

H.append('</div></div>')
F.html("\n".join(H))
print("TOTAL", TOTAL, F.ecrire(HERE, polices=("Barlow+Condensed:wght@600;700;800",)))
# moments conseillés pour les snapshots (intro, 3 paliers, révélation, carte, pause, score, fin)
M = [0.3, tm("titre", "Mystère") + 0.3, tm("pause", "combien") + 0.5, tfin("l1a") + 1.2, tfin("l2b") + 1.2, tfin("l3c") + 1.2, LIEUX[0]["tr"] + 0.35,
     PINS[2][1] - 2.4, PINS[0][1] + 0.5, tm("pause", "vois") + 0.3, tm("score", "Moins") + 0.4, BTN[1][5] + 0.1, TOTAL - 0.5]
print("SNAPS", ",".join(f"{x:.2f}" for x in M))
