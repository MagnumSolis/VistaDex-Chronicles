# Shorten pauses between words longer than MAX to KEEP (cut from the middle of the silence, 15 ms crossfades). No time-stretching.
import sys, json, os, numpy as np, soundfile as sf
src, dst = sys.argv[1], sys.argv[2]; MAX, KEEP = 0.42, 0.36
W = json.load(open(f"{src}/words.json")); os.makedirs(f"{dst}/blocks", exist_ok=True); out = {}
for k, v in W.items():
    y, sr = sf.read(f"{src}/blocks/{k}.wav"); ws = v["words"]; cuts = []
    for a, b in zip(ws, ws[1:]):
        g = b["t0"] - a["t1"]
        if g > MAX:
            mid = (a["t1"] + b["t0"]) / 2; rm = g - KEEP; cuts.append((mid - rm / 2, mid + rm / 2))
    xf = int(0.015 * sr); pieces = []; last = 0
    for c0, c1 in cuts:
        pieces.append(y[last:int(c0 * sr)]); last = int(c1 * sr)
    pieces.append(y[last:])
    outy = pieces[0]
    for p in pieces[1:]:
        if len(outy) > xf and len(p) > xf:
            fade = np.linspace(0, 1, xf); outy = np.concatenate([outy[:-xf], outy[-xf:] * (1 - fade) + p[:xf] * fade, p[xf:]])
        else: outy = np.concatenate([outy, p])
    sf.write(f"{dst}/blocks/{k}.wav", outy, sr)
    def remap(t):
        s = 0
        for c0, c1 in cuts:
            if t >= c1: s += (c1 - c0) - 0.015
            elif t > c0: s += t - c0
        return round(t - s, 3)
    out[k] = {"dur": round(len(outy) / sr, 3), "wer": v["wer"], "words": [{"w": w["w"], "t0": remap(w["t0"]), "t1": remap(w["t1"])} for w in ws]}
json.dump(out, open(f"{dst}/words.json", "w"), indent=1)
print("demo blocks:", round(sum(out[str(i)]["dur"] for i in range(1, 16)), 1), "s (before", round(sum(W[str(i)]["dur"] for i in range(1, 16)), 1), ")")
