# Voice placement + voice chain + music bed ducked under the voice (sidechain) -> final stereo mix, then mux.
import json, sys, subprocess, os
D, VIDEO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]; MUSIC_DB = float(sys.argv[4]) if len(sys.argv) > 4 else -17; ENERGY = sys.argv[5] if len(sys.argv) > 5 else "0.35"
tl = json.load(open(f"{D}/timeline.json")); total = tl["total"]
subprocess.run(["python3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "music.py"), str(total + 1), f"{D}/music.wav", ENERGY], check=True)
inp, flt = [], []
for i, (sid, at) in enumerate(tl["vo"]):
    inp += ["-i", f"{D}/vo/{sid}.wav"]; ms = int(at * 1000); flt.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=mono,adelay={ms}[v{i}]")
n = len(tl["vo"])
flt.append("".join(f"[v{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0,apad,atrim=0:{total:.2f}[vraw]")
# voice chain: rumble cut, gentle warmth + presence, de-harsh, compression, a touch of room
flt.append("[vraw]highpass=f=85,equalizer=f=180:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=2,equalizer=f=7500:t=q:w=2:g=-2.5,"
           "acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=3,aecho=0.9:0.6:28|47:0.12|0.08,asplit=2[voice][key]")
flt.append(f"[{n}:a]aresample=48000,volume={MUSIC_DB}dB[mus]")
flt.append("[mus][key]sidechaincompress=threshold=0.02:ratio=8:attack=60:release=700:makeup=1[duck]")
flt.append("[voice]pan=stereo|c0=c0|c1=c0[vs];[vs][duck]amix=inputs=2:normalize=0,loudnorm=I=-15:TP=-1.2:LRA=9[out]")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *inp, "-i", f"{D}/music.wav", "-filter_complex", ";".join(flt), "-map", "[out]", "-ar", "48000", f"{D}/mix.wav"], check=True)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", VIDEO, "-i", f"{D}/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "224k", "-shortest", "-movflags", "+faststart", OUT], check=True)
print("final", OUT)
