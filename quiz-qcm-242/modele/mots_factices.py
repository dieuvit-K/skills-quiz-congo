# Fake word timings (prototype only, no TTS call): about 3.2 words/s, pauses on punctuation,
# slow countdown. Replace with the real mots.json (Whisper) once the Bodi voice exists.
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
txt = open(os.path.join(HERE, "script.txt"), encoding="utf-8").read()
CD = {"trois,", "deux,", "un", "cinq,", "quatre,"}
out, t = [], 0.0
toks = txt.replace("\n", " ¶ ").split()
cd_mode = False
for i, w in enumerate(toks):
    if w == "¶": t += 0.35; continue
    if w in ("!", "?", ":", "…") and out:
        out[-1]["mot"] += w; t += {"!": 0.22, "?": 0.3, ":": 0.15, "…": 0.55}[w]; continue
    low = w.lower()
    nxt = toks[i+1] if i + 1 < len(toks) else ""
    is_cd = low in CD and (nxt.lower() in CD or nxt in ("!",) or low in ("trois,", "cinq,"))
    d = 0.8 if is_cd else max(0.14, 0.052 * len(re.sub(r"\W", "", w)) + 0.08)
    out.append({"mot": w, "debut": round(t, 2), "fin": round(t + d * 0.9, 2)})
    t += d
    if w.endswith((".", ",")): t += 0.12 if w.endswith(",") else 0.3
    if w.endswith("…"): t += 0.55
json.dump(out, open(os.path.join(HERE, "mots.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(out), "mots, fin", round(t, 1), "s")
