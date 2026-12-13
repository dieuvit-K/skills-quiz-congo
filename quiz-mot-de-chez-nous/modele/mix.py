# Voice + music + sound effects from sfx.json (aligned by gen.py)
import json, subprocess, sys
SFX, BGM = sys.argv[1], sys.argv[2]
TOTAL = float(sys.argv[3]); MUS = float(sys.argv[4]); START = float(sys.argv[5]); VO = 0.25
ev = json.load(open("sfx.json"))
inp = ["-i", "voix-bodi.wav", "-ss", str(START), "-t", str(TOTAL), "-i", BGM]
for e in ev: inp += ["-i", f"{SFX}/{e[0]}.mp3"]
f = [f"[0:a]loudnorm=I=-16:TP=-2,adelay={int(VO*1000)}:all=1,apad=whole_dur={TOTAL},aformat=sample_rates=44100:channel_layouts=stereo,asplit=2[vo][sc]",
     f"[1:a]aformat=sample_rates=44100:channel_layouts=stereo,volume={MUS},afade=t=in:d=0.3,afade=t=out:st={TOTAL-2.5}:d=2.5[mu]",
     "[mu][sc]sidechaincompress=threshold=0.05:ratio=3:attack=20:release=350[duck]"]
lab = []
for i, e in enumerate(ev):
    n, t, v = e[:3]
    extra = ",atrim=4:4.7,asetpts=PTS-STARTPTS,afade=t=in:d=0.2" if n == "riser" else ""
    if len(e) > 3: extra += f",atrim=0:{e[3]},afade=t=in:d=0.3,afade=t=out:st={max(0,e[3]-0.8)}:d=0.8"
    f.append(f"[{i+2}:a]aformat=sample_rates=44100:channel_layouts=stereo{extra},volume={v},adelay={int(t*1000)}:all=1[s{i}]"); lab.append(f"[s{i}]")
f.append("[vo][duck]" + "".join(lab) + f"amix=inputs={2+len(ev)}:normalize=0:duration=first,atrim=0:{TOTAL},loudnorm=I=-14:TP=-1.5:LRA=11[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(f), "-map", "[out]", "-ar", "44100", "../assets/mix.wav"], check=True)
print("ok", len(ev))
