# Timeline checks: python qa.py remo/public/timeline-demo.json
import sys, json, re
tl = json.load(open(sys.argv[1])); meta = json.load(open("../v3/shots4/meta.json")); bad = []
pushes = [p for s in tl["shots"] for p in s.get("push", [])]
print("push-ins:", len(pushes), "max scale:", max([p["scale"] for p in pushes] or [1]))
if len(pushes) > 4: bad.append("more than 4 push-ins")
if any(p["scale"] > 1.2 for p in pushes): bad.append("push-in > 1.2x")
for s in tl["shots"]:
    d = s["end"] - s["start"]
    if d < 1.0 and s["kind"] != "still": bad.append(f"short shot {s['id']} {d:.2f}s")
    for sg in s.get("segs", []):
        name = s["dir"].split("/")[-1]; px = abs(meta[name]["y1"] - meta[name]["y0"]) * 1.25
        v = px / max(0.01, sg["t1"] - sg["t0"])
        if v > 650: bad.append(f"scroll {s['id']} {v:.0f}px/s")
        for p in pushes:
            if not (p["t3"] < sg["t0"] or p["t0"] > sg["t1"]): bad.append(f"scroll during push {s['id']}")
short = [f"{s['id']} {s['end']-s['start']:.1f}s" for s in tl["shots"] if s["end"] - s["start"] < 3]
print("shots under 3 s (cuts inside a block):", short)
text = json.dumps(tl["captions"]) + open("/home/user/VistaDex-Chronicles/paper/video/SCRIPT-v3.md").read()
hits = re.findall(r"demo mode|mock|sample|offline|AI voice|synthetic|generated", text, re.I)
if hits: bad.append(f"forbidden words: {hits}")
print("PROBLEMS:" if bad else "OK", bad)
