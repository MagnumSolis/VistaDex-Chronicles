# 30 s teaser from the same assets and voice. python build_teaser.py TAG [--no-captions]
import sys, json, re, os, numpy as np, soundfile as sf
S = os.path.dirname(os.path.abspath(__file__)); tag = sys.argv[1]
W = json.load(open(f"{S}/voice/full/{tag}/words.json")); META = json.load(open(f"{S}/../v3/shots4/meta.json"))
SH = "v3/shots4s/"
GAP = {"T1": 1.4, "T2": 3.6, "T3": 0.9}; LEAD = 0.5; TAIL = 3.6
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
shots = [
 {"id": "hook", "start": 0, "end": land + 1.15, "kind": "hook", "props": {"img": f"{SH}01-report-top/still.jpg", "land": land,
   "lines": [{"text": "Is your startup idea new?", "at": at("T1", "Is") - 0.05}, {"text": "Or has it already died once?", "at": at("T1", "Or")}]}},
 {"id": "claims", "start": land + 1.0, "end": at("T2", "proof", off=-0.25), "kind": "still", "src": f"{SH}08-claims/still.jpg",
  "hl": [{"t0": at("T2", "every"), "t1": at("T2", "proof", off=-0.3), "box": box("08-claims", "c1"), "dim": True}]},
 {"id": "src", "start": at("T2", "proof", off=-0.25), "end": end["T2"] + 1.6, "kind": "still", "src": f"{SH}09-sources-after/still.jpg", "fadeIn": 0.25,
  "hl": [{"t0": at("T2", "proof"), "t1": end["T2"] + 1.4, "box": Q, "dim": True}]},
 {"id": "grave", "start": end["T2"] + 1.6, "end": start["T3"] - 0.05, "kind": "still", "src": f"{SH}10-graveyard/still.jpg", "fadeIn": 0.3,
  "hl": [{"t0": end["T2"] + 1.9, "t1": start["T3"] - 0.3, "box": box("10-graveyard", "cause1"), "dim": True}]},
 {"id": "findings", "start": start["T3"], "end": start["T4"] - 0.05, "kind": "findings", "props": {"tA": 0.2, "tB": 0.7, "tC": at("T3", "9") - start["T3"] - 0.1}},
 {"id": "end", "start": start["T4"] - 0.05, "end": DUR, "kind": "end", "fadeIn": 0.4, "props": {"qr": open(f"{S}/qr.svg").read(), "tag": "The evidence, and you decide."}},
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
for b in ["T2", "T3", "T4"]:
    txt = NB[b]["text"]; parts = [txt] if len(wrap(txt)) <= 2 else [" ".join(txt.split()[:len(txt.split()) // 2]), " ".join(txt.split()[len(txt.split()) // 2:])]
    span = end[b] - start[b]; tt = start[b]
    for i, p in enumerate(parts):
        d = span * len(p) / len(txt); caps.append({"t0": round(tt, 3), "t1": round(tt + d + (0.25 if i == len(parts) - 1 else -0.05), 3), "text": "\n".join(wrap(p))}); tt += d
tl = {"fps": 30, "duration": round(DUR, 3), "shots": shots, "wipes": [round(start["T3"] - 0.05, 3)], "chapters": [], "captions": caps, "showCaptions": "--no-captions" not in sys.argv}
json.dump(tl, open(f"{S}/remo/public/timeline-teaser{'-clean' if '--no-captions' in sys.argv else ''}.json", "w")); print("teaser", round(DUR, 2))
