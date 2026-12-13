# Étape SON : voix + musique en boucle (baissée sous la voix) + bruitages (audio/sfx.json) -> assets/mix.wav
# Usage : python mix.py <quiz.json> <dossier_video>
import json, os, subprocess, sys
QUIZ, HERE = sys.argv[1], sys.argv[2]
AU = os.path.join(HERE, "audio")
SK = os.path.expanduser("~/.claude/skills/video-plan-continu/assets")
Q = json.load(open(QUIZ, encoding="utf-8"))
BGM = os.path.join(SK, "musique", Q.get("musique", "house-vibez") + ".mp3")
TOTAL = json.load(open(os.path.join(AU, "timeline.json"), encoding="utf-8"))["total"]
MUS = float(Q.get("volume_musique", 0.15))
ev = json.load(open(os.path.join(AU, "sfx.json"), encoding="utf-8"))

loop = os.path.join(AU, "bgm-loop.wav")   # musique x4 avec fondus enchaînés (assez pour 3 min)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", BGM, "-i", BGM, "-filter_complex",
                "[0][1]acrossfade=d=4[a];[a]asplit[x][y];[x][y]acrossfade=d=4", "-ar", "44100", loop], check=True)

names = sorted(set(n for n, t, v in ev))
inp = ["-i", os.path.join(AU, "voix.wav"), "-i", loop]
for n in names: inp += ["-i", os.path.join(SK, "sfx", n + ".mp3")]
f = [f"[0:a]loudnorm=I=-16:TP=-2,apad=whole_dur={TOTAL},aformat=sample_rates=44100:channel_layouts=stereo,asplit=2[vo][sc]",
     f"[1:a]atrim=0:{TOTAL},aformat=sample_rates=44100:channel_layouts=stereo,volume={MUS},afade=t=in:d=0.4,afade=t=out:st={TOTAL-2.5}:d=2.5[mu]",
     "[mu][sc]sidechaincompress=threshold=0.05:ratio=3:attack=20:release=350[duck]"]
lab = []
for j, n in enumerate(names):
    items = [(t, v) for m, t, v in ev if m == n]
    c = n.replace("-", "")
    extra = ",atrim=4:4.7,asetpts=PTS-STARTPTS,afade=t=in:d=0.2" if n == "riser" else ""
    extra += ",atrim=0:0.9,afade=t=out:st=0.6:d=0.3" if n == "typing" else ""
    k = len(items)
    head = f"[{j+2}:a]aformat=sample_rates=44100:channel_layouts=stereo{extra}"
    f.append(head + (f",asplit={k}" + "".join(f"[x{c}{i}]" for i in range(k)) if k > 1 else f"[x{c}0]"))
    for i, (t, v) in enumerate(items):
        f.append(f"[x{c}{i}]volume={v},adelay={int(max(0,t)*1000)}:all=1[s{c}{i}]"); lab.append(f"[s{c}{i}]")
f.append("[vo][duck]" + "".join(lab) + f"amix=inputs={2+len(lab)}:normalize=0:duration=first,atrim=0:{TOTAL},loudnorm=I=-14:TP=-1.5:LRA=11[out]")
script = os.path.join(AU, "mix-filter.txt")
open(script, "w", encoding="utf-8").write(";".join(f))
os.makedirs(os.path.join(HERE, "assets"), exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-/filter_complex", script, "-map", "[out]", "-ar", "44100",
                os.path.join(HERE, "assets", "mix.wav")], check=True)
print(f"SON OK : {len(ev)} bruitages, musique {os.path.basename(BGM)}")
