# 30 s teaser from the same assets and voice. python build_teaser.py TAG [--no-captions]
import sys, json, re, os, numpy as np, soundfile as sf
S = os.path.dirname(os.path.abspath(__file__)); tag = sys.argv[1]
W = json.load(open(f"{S}/voice/full/{tag}/words.json")); META = json.load(open(f"{S}/../v3/shots4/meta.json"))
SH = "v3/shots4s/"
GAP = {"T1": 1.4, "T2": 2.2, "T3": 1.2}; LEAD = 0.5; TAIL = 3.6
start = {}; t = LEAD; clips = []
for b in ["T1", "T2", "T3", "T4"]:
    start[b] = t; y, sr = sf.read(f"{S}/voice/full/{tag}/blocks/{b}.wav"); clips.append((t, y)); t += len(y) / sr + GAP.get(b, 0)
DUR = t + TAIL
v = np.zeros(int(DUR * sr) + sr)
for t0, y in clips: v[int(t0 * sr): int(t0 * sr) + len(y)] += y
sf.write(f"{S}/audio/voice-teaser.wav", v[: int(DUR * sr)], sr)
end = {b: start[b] + W[b]["dur"] for b in start}
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def at(b, word, n=1, off=0.0):
    k = 0
    for w in W[b]["words"]:
        if norm(w["w"]).startswith(norm(word)):
            k += 1
            if k == n: return round(start[b] + w["t0"] + off, 3)
    raise KeyError(word + " / " + " ".join(w["w"] for w in W[b]["words"]))
def box(shot, key): bx = (META[shot].get("boxes") or META[shot].get("boxesAtEnd"))[key]; return {k: bx[k] for k in "xywh"}
Q = json.load(open(f"{S}/boxes.json"))["source_quote"]
land = end["T1"] + 0.2
def at_any(b, ws, **kw):
    for w in ws:
        try: return at(b, w, **kw)
        except KeyError: pass
    raise KeyError(str(ws))
g2 = at("T2", "graveyard", off=-0.2); src = at("T2", "sources", off=-0.3)
shots = [
 {"id": "hook", "start": 0, "end": land + 1.15, "kind": "hook", "props": {"img": f"{SH}01-report-top/still.jpg", "land": land,
   "lines": [{"text": "We asked an AI for six new startup ideas.", "at": at("T1", "We") - 0.05}, {"text": "Every one already existed.", "at": at("T1", "Every")}]}},
 {"id": "claims", "start": land + 1.0, "end": src, "kind": "still", "src": f"{SH}08-claims/still.jpg",
  "hl": [{"t0": at("T2", "every"), "t1": src - 0.1, "box": box("08-claims", "c1"), "dim": True}]},
 {"id": "src", "start": src, "end": g2, "kind": "still", "src": f"{SH}09-sources-after/still.jpg", "fadeIn": 0.25,
  "hl": [{"t0": src + 0.2, "t1": g2 - 0.1, "box": Q, "dim": True}]},
 {"id": "grave", "start": g2, "end": start["T3"] - 0.05, "kind": "still", "src": f"{SH}02-home/still.jpg", "fadeIn": 0.3,
  "hl": [{"t0": g2 + 0.3, "t1": start["T3"] - 0.3, "box": json.load(open(f"{S}/boxes.json"))["graveyard_counter"], "dim": True}]},
 {"id": "findings", "start": start["T3"], "end": start["T4"] - 0.05, "kind": "findings", "props": {"tA": 0.2, "tB": at_any("T3", ["nine", "9"]) - start["T3"] - 0.1, "tC": 99}},
 {"id": "end", "start": start["T4"] - 0.05, "end": DUR, "kind": "end", "fadeIn": 0.4, "props": {"qr": open(f"{S}/qr.svg").read(), "tag": "Before you spend a year on an idea, spend a minute on the evidence."}},
]
NB = {b["id"]: b for b in json.load(open("/home/user/VistaDex-Chronicles/paper/video/narration.json"))["blocks"]}
def wrap(text, n=42):
    ws = text.split()
    if len(text) <= n: return [text]
    best = None
    for c in range(1, len(ws)):
        a, b = " ".join(ws[:c]), " ".join(ws[c:])
        if len(a) <= n and len(b) <= n and (best is None or max(len(a), len(b)) < best[0]): best = (max(len(a), len(b)), [a, b])
    if best: return best[1]
    return wrap_greedy(text, n)
def wrap_greedy(text, n=42):
    lines, cur = [], ""
    for w in text.split():
        if len(cur) + len(w) + 1 > n and cur: lines.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    return lines + [cur]
caps = []
for b in ["T2", "T3"]:
    txt = NB[b]["text"]; parts = [txt] if len(wrap(txt)) <= 2 else [" ".join(txt.split()[:len(txt.split()) // 2]), " ".join(txt.split()[len(txt.split()) // 2:])]
    span = end[b] - start[b]; tt = start[b]
    for i, p in enumerate(parts):
        d = span * len(p) / len(txt); caps.append({"t0": round(tt, 3), "t1": round(tt + d + (0.25 if i == len(parts) - 1 else -0.05), 3), "text": "\n".join(wrap(p))}); tt += d
tl = {"fps": 30, "duration": round(DUR, 3), "shots": shots, "wipes": [round(start["T3"] - 0.05, 3)], "chapters": [], "captions": caps, "showCaptions": "--no-captions" not in sys.argv}
json.dump(tl, open(f"{S}/remo/public/timeline-teaser{'-clean' if '--no-captions' in sys.argv else ''}.json", "w")); print("teaser", round(DUR, 2))
