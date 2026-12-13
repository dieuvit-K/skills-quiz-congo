# La Survie 242 · voix + musique + bruitages (sfx.json écrit par gen.py)
# La musique suit audio/musique.json (aussi écrit par gen.py) : [[début, volume, filtre passe-bas Hz], ...]
#   -> sourde et discrète au palier Touriste, plus forte et plus « ouverte » à chaque palier,
#      presque coupée pendant le compte à rebours de la question à quitte ou double, puis pleine au sommet.
# Usage (dans audio/) : python3 mix.py <dossier sfx> bgm.wav <TOTAL> <START musique>
import json, os, subprocess, sys
SFX, BGM = sys.argv[1], sys.argv[2]
TOTAL = float(sys.argv[3]); START = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0; VO = 0.25
ev = json.load(open("sfx.json"))
mus = json.load(open("musique.json")) if os.path.exists("musique.json") else [[0.0, 0.13, 20000]]
inp = ["-i", "voix-bodi.wav", "-ss", str(START), "-t", str(TOTAL), "-i", BGM]
for e in ev: inp += ["-i", f"{SFX}/{e[0]}.mp3"]
f = [f"[0:a]loudnorm=I=-16:TP=-2,adelay={int(VO*1000)}:all=1,apad=whole_dur={TOTAL},aformat=sample_rates=44100:channel_layouts=stereo,asplit=2[vo][sc]",
     f"[1:a]aformat=sample_rates=44100:channel_layouts=stereo,asplit={len(mus)}" + "".join(f"[b{i}]" for i in range(len(mus)))]
for i, (t0, vol, lp) in enumerate(mus):
    t1 = mus[i + 1][0] if i + 1 < len(mus) else TOTAL
    filt = f"lowpass=f={lp}," if lp < 19000 else ""
    f.append(f"[b{i}]atrim=start={t0}:end={t1},asetpts=PTS-STARTPTS,{filt}volume={vol},afade=t=in:d=0.04,afade=t=out:st={max(0,t1-t0-0.04):.3f}:d=0.04[m{i}]")
f.append("".join(f"[m{i}]" for i in range(len(mus))) + f"concat=n={len(mus)}:v=0:a=1,afade=t=in:d=0.3,afade=t=out:st={TOTAL-2.5}:d=2.5[mu]")
f.append("[mu][sc]sidechaincompress=threshold=0.05:ratio=3:attack=20:release=350[duck]")
lab = []
for i, e in enumerate(ev):
    n, t, v = e[:3]
    extra = ",atrim=4:4.7,asetpts=PTS-STARTPTS,afade=t=in:d=0.2" if n == "riser" else ""
    if len(e) > 3: extra += f",atrim=0:{e[3]},afade=t=in:d=0.3,afade=t=out:st={max(0,e[3]-0.8)}:d=0.8"
    f.append(f"[{i+2}:a]aformat=sample_rates=44100:channel_layouts=stereo{extra},volume={v},adelay={int(t*1000)}:all=1[s{i}]"); lab.append(f"[s{i}]")
f.append("[vo][duck]" + "".join(lab) + f"amix=inputs={2+len(ev)}:normalize=0:duration=first,atrim=0:{TOTAL},loudnorm=I=-14:TP=-1.5:LRA=11[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(f), "-map", "[out]", "-ar", "44100", "../assets/mix.wav"], check=True)
print("ok", len(ev), "bruitages,", len(mus), "paliers de musique")
