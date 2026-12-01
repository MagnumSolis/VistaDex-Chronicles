# Builds the demo timeline from the narration word timings and the shot assets.
# python build_timeline.py TAG [--no-captions]  -> remo/public/timeline-demo.json, audio/voice-demo.wav, edit/demo.srt
import sys, json, re, os, numpy as np, soundfile as sf
S = os.path.dirname(os.path.abspath(__file__)); V3 = os.path.join(S, "../v3")
tag = sys.argv[1]; FPS = 30
W = json.load(open(f"{S}/voice/full/{tag}/words.json"))
META = json.load(open(f"{V3}/shots4/meta.json"))
LOG = json.load(open(f"{V3}/rec/run1/log.json"))
T0 = LOG["T0"] / 1000
FR = [{"n": f["n"], "ts": round(f["ts"] - T0, 3)} for f in LOG["frames"]]
MARK = {}
for m in LOG["marks"]: MARK.setdefault(m["k"] + ("_" + m["name"] if "name" in m else ""), m["t"])

# ---- assemble the voice track: block clips + gaps
ORDER = [str(i) for i in range(1, 16)]
GAP = {"1": 1.3, "4": 0.5, "5": 1.0, "6": 0.5, "8": 0.6, "9": 1.8, "12": 0.7, "13": 0.9, "14": 1.1}
LEAD = 0.6; TAIL = 4.5
start = {}; t = LEAD; clips = []
for b in ORDER:
    start[b] = t; y, sr = sf.read(f"{S}/voice/full/{tag}/blocks/{b}.wav"); clips.append((t, y))
    t += len(y) / sr + GAP.get(b, 0.55)
DUR = t - GAP.get("15", 0.55) + TAIL
voice = np.zeros(int(DUR * sr) + sr)
for (t0, y) in clips: voice[int(t0 * sr): int(t0 * sr) + len(y)] += y
os.makedirs(f"{S}/audio", exist_ok=True); sf.write(f"{S}/audio/voice-demo.wav", voice[: int(DUR * sr)], sr)
end = {b: start[b] + W[b]["dur"] for b in ORDER}

def norm(w): return re.sub(r"[^a-z0-9]", "", w.lower())
def at(b, word, n=1, off=0.0, edge="t0"):
    """absolute time of the n-th occurrence of `word` in block b"""
    k = 0
    for w in W[b]["words"]:
        if norm(w["w"]).startswith(norm(word)):
            k += 1
            if k == n: return round(start[b] + w[edge] + off, 3)
    raise KeyError(f"{word} not in block {b}: {' '.join(w['w'] for w in W[b]['words'])}")

def at_any(b, words, **kw):
    for w in words:
        try: return at(b, w, **kw)
        except KeyError: pass
    raise KeyError(f"{words} not in block {b}")

def box(shot, key):
    m = META[shot]; bx = (m.get("boxes") or m.get("boxesAtEnd") or {})[key]
    return {"x": bx["x"], "y": bx["y"], "w": bx["w"], "h": bx["h"]}
def B(x, y, w, h): return {"x": x, "y": y, "w": w, "h": h}
def nframes(shot): return META[shot]["frames"] - 1

SH = "v3/shots4s/"
shots, wipes, chapters = [], [], []
def still(id, s, e, name, **kw): shots.append({"id": id, "start": s, "end": e, "kind": "still", "src": f"{SH}{name}/still.jpg", **kw})
def scroll(id, s, e, name, t0, t1, **kw): shots.append({"id": id, "start": s, "end": e, "kind": "scroll", "dir": f"{SH}{name}", "segs": [{"t0": t0, "t1": t1, "f0": 0, "f1": nframes(name)}], **kw})
def scroll_dur(name, px_per_s=430):  # eased scroll duration from distance
    d = abs(META[name]["y1"] - META[name]["y0"]) * 1.25; return max(1.0, min(2.6, d / px_per_s))
def clip(id, s, e, mp, **kw): shots.append({"id": id, "start": s, "end": e, "kind": "clip", "dir": "v3/rec/run1/frames", "frames": FR, "map": mp, **kw})
def hl(t0, t1, b, dim=True): return {"t0": t0, "t1": t1, "box": b, "dim": dim}
def push(t0, t1, t2, t3, b, scale=1.18): return {"t0": t0, "t1": t1, "t2": t2, "t3": t3, "box": b, "scale": scale}

# 1 Hook (card) -> lands into the window
land = end["1"] + 0.25
shots.append({"id": "hook", "start": 0, "end": land + 1.15, "kind": "hook", "props": {
    "img": f"{SH}01-report-top/still.jpg", "land": land,
    "lines": [{"text": "We asked an AI for six new startup ideas.", "at": at("1", "We") - 0.05},
              {"text": "It called every one of them novel.", "at": at("1", "It")},
              {"text": "Every one already had funded competitors.", "at": at("1", "Every", n=2)}]}})
still("report-landed", land + 1.0, start["2"] + 0.4, "01-report-top")

# 2 Problem: Home, then one slow scroll
s2 = start["2"]; sd = scroll_dur("02-home-scroll")
still("home", s2 + 0.3, at("2", "VistaDex", off=-0.2) if False else at("2", "Vista"), "02-home", fadeIn=0.35)
scroll("home-scroll", at("2", "Vista"), start["3"], "02-home-scroll", at("2", "Vista"), at("2", "Vista") + sd)

# 3 Consent: Welcome notice; cursor moves to "Use without recording" and clicks on "skip"
s3 = start["3"]; nb = box("03-welcome-btn", "norec"); cx, cy = nb["x"] + 40, nb["y"] + nb["h"] / 2
still("welcome", s3, start["4"], "03-welcome-btn", fadeIn=0.3, chapterless=True,
      hl=[hl(at("3", "say"), at("3", "skip", off=0.2), B(nb["x"], nb["y"], nb["w"], nb["h"]), dim=False)],
      cursor=[{"t": at("3", "tells"), "x": 760, "y": 520}, {"t": at("3", "skip", off=-0.1), "x": cx, "y": cy, "click": True}])
chapters.append({"t": s3, "label": "1 · Describe"})

# 4 Idea: real-time typing of title and pitch, then the other fields faster
s4, e4 = start["4"], start["5"]
a = MARK["form"] - 0.2; b_ = MARK["click_problem"]
k = at("4", "Minute", off=-0.6)  # the title should be typed while "Our example is MinuteMate" is said
clip("form", s4, e4, [{"t0": s4, "t1": k, "s0": a, "s1": MARK["type_title"]},
                      {"t0": k, "t1": k + (MARK["click_pitch"] - MARK["type_title"]) * 0.9, "s0": MARK["type_title"], "s1": MARK["click_pitch"]},
                      {"t0": k + (MARK["click_pitch"] - MARK["type_title"]) * 0.9, "t1": e4, "s0": MARK["click_pitch"], "s1": MARK["click_industry"] if "click_industry" in MARK else 17.0}],
     fadeIn=0.3)

# 5 Run: context chips and Run (real time ~1.3x), then the live progress sped up, with an honest timer chip
s5, e5 = start["5"], start["6"]
run_t = at("5", "Run", off=0.05)
mk = [m for m in LOG["marks"] if m["k"] == "click"]
s_ctx = 17.0; s_run = MARK["run"] - 0.25
clip("run", s5, e5, [{"t0": s5, "t1": run_t, "s0": s_ctx, "s1": s_run},
                     {"t0": run_t, "t1": e5 - 0.35, "s0": s_run, "s1": MARK["report"] + 0.6}],
     chip={"t0": run_t + 0.3, "t1": e5 - 0.3, "text": "Live run", "from": 0, "to": round(MARK["report"] - MARK["run"])})
chapters.append({"t": s5, "label": "2 · Run"})
wipes.append(round(e5 - 0.05, 3))

# 6 Summary: settle into the summary, outline "We checked 4 claims against 9 independent sources"
s6 = start["6"]; sd = scroll_dur("06-summary-in")
scroll("summary-in", s6 - 0.3, s6 + sd + 0.2, "06-summary-in", s6 - 0.2, s6 + sd)
rt = box("06-summary", "relyText")
still("summary", s6 + sd + 0.2, start["7"] + 0.2, "06-summary", hl=[hl(at("6", "four", off=-0.2), start["7"], rt)])
chapters.append({"t": s6, "label": "3 · Evidence"})

# 7 Score: click "How this was calculated" on "breakdown", scroll the breakdown, push in on the Market row on "lacked"
s7 = start["7"]; how = box("06-summary", "how"); sc = box("06-summary", "score")
click_t = at("7", "breakdown", off=-0.05)
still("score", start["7"] + 0.2, click_t + 0.15, "06-summary", hl=[hl(at("7", "number", off=-0.1), at("7", "Open", off=-0.2), sc, dim=True)],
      cursor=[{"t": at("7", "code"), "x": 900, "y": 520}, {"t": click_t, "x": how["x"] + 60, "y": how["y"] + how["h"] / 2, "click": True}])
bs = scroll_dur("07-breakdown-scroll")
scroll("bd-scroll", click_t + 0.15, at("7", "Market", off=-0.1), "07-breakdown-scroll", click_t + 0.5, click_t + 0.5 + bs)
MKT = json.load(open(f"{S}/boxes.json"))["market_row"]
still("bd-a", at("7", "Market", off=-0.1), start["8"], "07-breakdown-a",
      push=[push(at("7", "Market"), at("7", "Market", off=0.8), start["8"] - 0.6, start["8"] - 0.1, MKT, 1.18)],
      hl=[hl(at("7", "lacked", off=-0.1), start["8"] - 0.6, MKT, dim=False)])

# 8 Claims: jump to claims, outline the contradicted tag, scroll to claim 3 and outline "Unverified"
s8 = start["8"]
still("claims", s8, at("8", "label", n=2, off=-0.1), "08-claims", fadeIn=0.3,
      hl=[hl(at("8", "contradicted"), at("8", "disputed", off=0.2), box("08-claims", "tag1"), dim=False),
          hl(at("8", "word"), at("8", "colo", off=0.4), box("08-claims", "tag1"), dim=False)])
cs = scroll_dur("08-claims-scroll")
scroll("claims-scroll", at("8", "label", n=2, off=-0.1), start["9"], "08-claims-scroll", at("8", "label", n=2, off=-0.1), at("8", "label", n=2, off=-0.1) + cs,
       hl=[hl(at("8", "stays", off=-0.3), start["9"] - 0.1, box("08-claims-scroll", "c3"))])

# 9 Sources (the money shot): claim 1, click "Show sources" on "tap", push in on a contradicting quote, long hold
s9 = start["9"]; c1 = box("09-sources-before", "c1"); sh = box("09-sources-before", "show")
tap = at("9", "tap", off=-0.05)
still("src-before", s9, tap + 0.12, "09-sources-before", fadeIn=0.3,
      hl=[hl(at("9", "first"), at("9", "sources", off=0.3), c1)],
      cursor=[{"t": at("9", "contradicted"), "x": 900, "y": 300}, {"t": tap, "x": sh["x"] + 60, "y": sh["y"] + sh["h"] / 2, "click": True}])
Q = json.load(open(f"{S}/boxes.json"))["source_quote"]
still("src-after", tap + 0.12, start["10"], "09-sources-after",
      push=[push(at("9", "read", off=-0.2), at("9", "read", off=0.7), start["10"] - 0.7, start["10"] - 0.05, Q, 1.2)],
      hl=[hl(at("9", "quote", off=-0.2), start["10"] - 0.7, Q, dim=True)])
wipes.append(round(start["10"] - 0.1, 3))

# 10 Leads + growing graveyard: leads, scroll to the graveyard, outline cause of death, then the Home counter
s10 = start["10"]; ls = scroll_dur("10-leads-scroll"); st = at("10", "Similar")
still("leads", s10, st + 0.4, "10-leads")
scroll("leads-scroll", st + 0.4, st + 0.4 + ls + 0.3, "10-leads-scroll", st + 0.4, st + 0.4 + ls)
keeps = at("10", "keeps", off=-0.4)
still("graveyard", st + 0.4 + ls + 0.3, keeps, "10-graveyard",
      hl=[hl(at("10", "killed", off=-0.1), at("10", "words", off=-0.2), box("10-graveyard", "cause1")),
          hl(at("10", "words", off=-0.1), keeps - 0.2, box("10-graveyard", "words1"))])
GC = json.load(open(f"{S}/boxes.json"))["graveyard_counter"]
still("gy-counter", keeps, start["11"], "02-home", fadeIn=0.3,
      hl=[hl(at("10", "every", off=-0.2), start["11"] - 0.1, GC)])
chapters.append({"t": s10, "label": "4 · Leads & objections"})

# 11 Objections
s11 = start["11"]
still("obj", s11, start["12"], "11-objections", fadeIn=0.3)

# 12 Big Tech, then "Named by one source only: check it"
s12 = start["12"]; one = box("12-legal-rule", "one")
still("bigtech", s12, at("12", "where", off=-0.1), "12-bigtech", fadeIn=0.3,
      hl=[hl(at("12", "two"), at("12", "where", off=-0.3), box("12-bigtech", "badge"), dim=False)])
still("legal", at("12", "where", off=-0.1), start["13"], "12-legal-rule", fadeIn=0.3,
      push=[push(at("12", "names", off=-0.1), at("12", "names", off=0.7), start["13"] - 0.5, start["13"], B(one["x"] - 20, one["y"] - 60, one["w"] + 40, 140), 1.18)],
      hl=[hl(at("12", "check", off=-0.2), start["13"] - 0.4, B(one["x"] - 16, one["y"] - 10, one["w"] + 32, one["h"] + 120), dim=False)])

# 13 Reports
s13 = start["13"]
ser = at("13", "serial", off=-0.5)
still("reports", s13, ser, "13-reports", fadeIn=0.35)
still("use-case", ser, start["14"] + 0.4, "06-summary", fadeIn=0.35,
      hl=[hl(at("13", "dead", off=-0.2), start["14"], box("06-summary", "score"))])
chapters.append({"t": s13, "label": "5 · Your reports"})
wipes.append(round(start["14"] - 0.05, 3))

# 14 Findings card
s14 = start["14"]
shots.append({"id": "findings", "start": s14, "end": start["15"] - 0.1, "kind": "findings",
              "props": {"tA": at_any("14", ["Thirty", "30"]) - s14 - 0.1, "tB": at_any("14", ["Eighteen", "18"]) - s14 - 0.1, "tC": at_any("14", ["three", "3"]) - s14 - 0.1}})
chapters.append({"t": s14, "label": "What we found"})

# 15 End card with QR
qr = open(f"{S}/qr.svg").read()
shots.append({"id": "end", "start": start["15"] - 0.1, "end": DUR, "kind": "end", "fadeIn": 0.5, "props": {"qr": qr, "tag": "Before you spend a year on an idea, spend a minute on the evidence."}})

# ---- captions: sentence chunks, <= 2 lines of <= 42 characters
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
    lines.append(cur); return lines
NB = {b["id"]: b for b in json.load(open("/home/user/VistaDex-Chronicles/paper/video/narration.json"))["blocks"]}
caps = []
for b in ORDER:
    words = W[b]["words"]; disp = NB[b]["text"].split()  # display words from the script (correct spelling), timed by ASR words
    # map display words onto ASR word timings proportionally by index
    times = [(start[b] + words[min(len(words) - 1, int(i * len(words) / len(disp)))]["t0"]) for i in range(len(disp))]
    # sentences -> captions; a long sentence is split into balanced parts, preferring a break after a comma
    sents, cur = [], []
    for i, w in enumerate(disp):
        cur.append(i)
        if w[-1] in ".?!" or i == len(disp) - 1: sents.append(cur); cur = []
    def parts(idx):
        txt = " ".join(disp[i] for i in idx)
        if len(wrap(txt)) <= 2: return [idx]
        n = len(idx); best, cut = 1e9, n // 2
        for c in range(2, n - 1):
            left = " ".join(disp[i] for i in idx[:c]); score = abs(len(left) - len(txt) / 2) - (12 if disp[idx[c - 1]][-1] in ",:;" else 0)
            if score < best: best, cut = score, c
        return parts(idx[:cut]) + parts(idx[cut:])
    for sidx in sents:
        for pidx in parts(sidx):
            t0 = times[pidx[0]]; lastw = pidx[-1]
            t1 = (times[lastw + 1] - 0.05) if lastw + 1 < len(disp) else end[b] + 0.25
            caps.append({"t0": round(t0, 3), "t1": round(t1, 3), "text": "\n".join(wrap(" ".join(disp[i] for i in pidx)))})
tl = {"fps": FPS, "duration": round(DUR, 3), "shots": shots, "wipes": wipes, "chapters": chapters, "captions": caps,
      "showCaptions": "--no-captions" not in sys.argv}
os.makedirs(f"{S}/remo/public", exist_ok=True)
json.dump(tl, open(f"{S}/remo/public/timeline-demo{'-clean' if '--no-captions' in sys.argv else ''}.json", "w"))
def ts(x): h, r = divmod(x, 3600); m, s = divmod(r, 60); return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", ",")
os.makedirs(f"{S}/out", exist_ok=True)
open(f"{S}/out/VistaDex-demo-v4.srt", "w").write("\n".join(f"{i+1}\n{ts(c['t0'])} --> {ts(c['t1'])}\n{c['text']}\n" for i, c in enumerate(caps)))
json.dump({"start": start, "end": end, "duration": DUR, "clicks": [s for s in shots if s.get("cursor")] and len(shots)}, open(f"{S}/edit-times.json", "w"), indent=1)
print("duration", round(DUR, 2), "shots", len(shots), "captions", len(caps))
