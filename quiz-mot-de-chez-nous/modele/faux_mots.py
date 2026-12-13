# PROTOTYPE SEULEMENT : fabrique un audio/mots.json plausible depuis audio/script.txt (sans voix, sans Gemini).
# À remplacer par le vrai mots.json (Whisper sur la voix) avant tout rendu.
# Usage : python3 gen.py --script && python3 faux_mots.py && python3 gen.py
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
paras = [p.split() for p in open(os.path.join(HERE, "audio", "script.txt"), encoding="utf-8").read().split("\n\n") if p.strip()]
t, out = 0.0, []
for p in paras:
    rebours = " ".join(p).lower().startswith("trois, deux, un")
    for m in p:
        if m in {"!", "?", ":", ";"}:
            t += 0.12; continue
        d = 0.75 if rebours else min(0.5, 0.10 + 0.034 * len(m))
        out.append({"mot": m, "debut": round(t, 2), "fin": round(t + d * 0.85, 2)})
        t += d
        if re.search(r"[.!?]$", m): t += 0.22
        elif re.search(r"[,:]$", m): t += 0.10
    t += 0.25
json.dump(out, open(os.path.join(HERE, "audio", "mots.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(out), "mots, fin à", round(t, 1), "s")
