# Voice polish + generated music bed + quiet SFX, ducked, -16 LUFS. python mix_v4.py timeline.json voice.wav out.wav
import sys, json, subprocess, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import butter, sosfilt
tlf, vf, out = sys.argv[1:4]; tl = json.load(open(tlf)); SR = 48000; D = tl["duration"]
def run(*a): subprocess.run(a, check=True, capture_output=True)
# 1) voice chain (ffmpeg): HPF, gentle presence, de-ess, compression, tiny room
run("ffmpeg", "-y", "-i", vf, "-af",
    "highpass=f=70:poles=2,equalizer=f=3200:t=q:w=1.2:g=1,highshelf=f=7000:g=-2:t=s:w=0.7,"
    "acompressor=threshold=-24dB:ratio=1.6:attack=15:release=220:makeup=1,aresample=48000:resampler=soxr:precision=28",
    "-ac", "1", "voice_proc.wav")
v, _ = sf.read("voice_proc.wav"); v = np.pad(v, (0, max(0, int(D * SR) - len(v))))[: int(D * SR)]
meter = pyln.Meter(SR); v = pyln.normalize.loudness(v, meter.integrated_loudness(v), -16.5)
# 2) music bed
run(sys.executable, "music_v7.py", str(D), "bed.wav"); m, _ = sf.read("bed.wav"); m = np.pad(m, ((0, max(0, int(D * SR) - len(m))), (0, 0)))[: int(D * SR)]
# duck: envelope of voice -> gain on music (-10 dB under speech), louder on the cards
env = np.convolve(np.abs(v), np.ones(int(0.25 * SR)) / int(0.25 * SR), "same"); speech = (env > 0.01).astype(float)
speech = np.convolve(speech, np.ones(int(0.4 * SR)) / int(0.4 * SR), "same")
gain_db = -13 * speech - 8  # bed sits ~-27..-29 LUFS under speech
for s in tl["shots"]:
    if s["kind"] in ("hook", "end"):
        a, b = int(s["start"] * SR), int(s["end"] * SR); gain_db[a:b] += 3
g = 10 ** (gain_db / 20); m = m * g[:, None]
# 3) SFX
rng = np.random.default_rng(3); sfx = np.zeros((int(D * SR), 2))
def click():
    n = int(0.05 * SR); t = np.arange(n) / SR
    x = (rng.standard_normal(n) * 0.5 + np.sin(2 * np.pi * 1800 * t)) * np.exp(-t / 0.006)
    return sosfilt(butter(2, [900, 6000], "bandpass", fs=SR, output="sos"), x) * 0.10
def whoosh(d=0.6):
    n = int(d * SR); t = np.linspace(0, 1, n); x = rng.standard_normal(n)
    out = np.zeros(n)
    for i in range(0, n, 2048):
        f = 400 + 3000 * np.sin(np.pi * t[i]) ; seg = x[i:i + 2048]
        out[i:i + 2048] = sosfilt(butter(2, [max(200, f * 0.6), min(15000, f * 1.6)], "bandpass", fs=SR, output="sos"), seg)
    return out * np.sin(np.pi * t) ** 2 * 0.025
def place(x, t, pan=0.0):
    a = int(t * SR); b = min(len(sfx), a + len(x)); sfx[a:b, 0] += x[: b - a] * (1 - pan); sfx[a:b, 1] += x[: b - a] * (1 + pan)
for s in tl["shots"]:
    for p in s.get("cursor") or []:
        if p.get("click"): place(click(), p["t"])
for w in tl["wipes"]: place(whoosh(), w - 0.3)
mix = m + sfx + v[:, None]
sf.write("premaster.wav", mix, SR, subtype="FLOAT")
import re as _re
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", "premaster.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
run("ffmpeg", "-y", "-i", "premaster.wav", "-af",
    f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000:resampler=soxr",
    "-ar", "48000", "-c:a", "pcm_s24le", out)
mix, _ = sf.read(out); print(out, D, "peak", round(20 * np.log10(np.abs(mix).max()), 2), "LUFS", round(meter.integrated_loudness(mix), 2))
