# Compositor: 2x screen capture + smoothed auto-zoom camera + captions + chapter labels + animated cards + crossfades.
import json, sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = sys.argv[1]; OUT = sys.argv[2]; FACE = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != "-" else None
FPS, OW, OH = 30, 1920, 1080
m = json.load(open(f"{D}/marks.json")); tm = json.load(open(f"{D}/vo/timing.json")); sc = json.load(open(f"{D}/script.json"))["scenes"]
T0, marks, frames, focus, VW, VH = m["T0"], m["marks"], m["frames"], m["focus"], m["W"], m["H"]
F = lambda n, s: ImageFont.truetype(f"{D}/fonts/{n}.ttf", s)
PAGE, LIME, INK, CREAM, MUTED, CHAR = (11, 59, 44), (203, 239, 106), (11, 46, 34), (238, 242, 226), (181, 204, 188), (35, 38, 35)
XF = 0.6  # crossfade seconds
# ---------------- timeline ----------------
rec_start, rec_end = marks["home"], marks["end"]
segs = []; t = 0.0
def add(kind, dur, **kw):
    global t; segs.append(dict(kind=kind, start=t, dur=dur, **kw)); t += dur - XF
add("card", tm["intro"]["dur"] + 1.4, card="intro")
screen_seg = len(segs); add("screen", rec_end - rec_start + 0.3)
add("card", tm["findings"]["dur"] + 1.6, card="findings")
add("card", 4.6, card="outro")
TOTAL = segs[-1]["start"] + segs[-1]["dur"]
# voice placements (output time) and captions
vo = []; caps = []
def place(sid, at):
    vo.append((sid, at))
    for ln in tm[sid]["lines"]: caps.append((at + ln["start"], at + ln["end"] + 0.12, ln["text"]))
place("intro", segs[0]["start"] + 0.6)
s0 = segs[screen_seg]["start"]
for s in sc:
    if not s.get("card") and s["id"] in marks: place(s["id"], s0 + marks[s["id"]] - rec_start + 0.25)
place("findings", segs[screen_seg + 1]["start"] + 0.8)
chapters = [(s0 + marks[s["id"]] - rec_start, s["chapter"]) for s in sc if s.get("chapter") and s["id"] in marks]
json.dump(dict(total=TOTAL, vo=vo, caps=caps, segs=segs), open(f"{D}/timeline.json", "w"), indent=1)
# ---------------- camera ----------------
fts = np.array([f["ts"] - T0 for f in frames])
focus = sorted(focus, key=lambda f: f["t"])
def target_at(rt):
    cur = {"x": VW / 2, "y": VH / 2, "z": 1.0}
    for f in focus:
        if f["t"] <= rt + 0.15: cur = f  # anticipate slightly
        else: break
    return cur
cam_cache = {}
def camera_track():
    out = []; cx, cy, lz = VW / 2, VH / 2, 0.0; dt = 1 / FPS
    n = int((rec_end - rec_start + 0.3) * FPS) + 2
    for i in range(n):
        rt = rec_start + i * dt; tg = target_at(rt)
        z = max(1.0, min(1.42, tg["z"])); tx, ty = (tg["x"], tg["y"]) if z > 1.001 else (VW / 2, VH / 2)
        a = 1 - math.exp(-dt / 0.42); lz += (math.log(z) - lz) * a; cx += (tx - cx) * a; cy += (ty - cy) * a
        out.append((cx, cy, math.exp(lz)))
    return out
CAM = camera_track()
_src = {"i": -1, "img": None}
def src_frame(rt):
    i = int(np.searchsorted(fts, rt, side="right") - 1); i = max(0, min(i, len(frames) - 1))
    if i != _src["i"]: _src["img"] = Image.open(f"{D}/frames/{frames[i]['name']}").convert("RGB"); _src["i"] = i
    return _src["img"]
def screen_frame(lt):
    rt = rec_start + lt; img = src_frame(rt); sw, sh = img.size; k = sw / VW
    cx, cy, z = CAM[min(len(CAM) - 1, int(lt * FPS))]
    w, h = sw / z, sh / z; x0 = min(max(cx * k - w / 2, 0), sw - w); y0 = min(max(cy * k - h / 2, 0), sh - h)
    return img.resize((OW, OH), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h))
# ---------------- cards ----------------
ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
def text_in(d, xy, txt, font, fill, t, delay, dy=26):
    k = ease((t - delay) / 0.7); 
    if k <= 0: return
    col = tuple(int(PAGE[i] + (fill[i] - PAGE[i]) * k) for i in range(3)); d.text((xy[0], xy[1] + (1 - k) * dy), txt, font=font, fill=col)
def mark(d, x, y, s=86):
    d.rounded_rectangle((x, y, x + s, y + s), radius=s * 0.24, fill=LIME); fv = F("Fraunces-400", int(s * 0.62)); d.text((x + s / 2, y + s / 2 + 2), "V", font=fv, fill=INK, anchor="mm")
def card(kind, t):
    im = Image.new("RGB", (OW, OH), PAGE); d = ImageDraw.Draw(im); X = 190
    if kind == "intro":
        if t > 0.1: mark(d, X, 250)
        text_in(d, (X, 380), "DEMO  ·  HUMAN-AI INTERACTION", F("Mono-500", 26), MUTED, t, 0.2)
        fe = F("Fraunces-400", 150); text_in(d, (X, 430), "Evidence", fe, CREAM, t, 0.4); text_in(d, (X + d.textlength("Evidence ", font=fe), 430), "before", fe, LIME, t, 0.55)
        text_in(d, (X, 600), "judgement.", F("Fraunces-400", 150), CREAM, t, 0.7)
        text_in(d, (X, 820), "VistaDex: an evidence-linked screener for startup ideas.", F("Inst-400", 40), MUTED, t, 1.1)
    elif kind == "findings":
        text_in(d, (X, 170), "WHAT WE FOUND  ·  18 PARTICIPANTS, WITHIN-SUBJECTS", F("Mono-500", 26), MUTED, t, 0.1)
        rows = [("16 / 18", "said VistaDex was more honest about uncertainty than their usual chatbot", 0.5),
                ("−15", "points: average drop in confidence after the chatbot, larger for people who trust AI more", tm["findings"]["lines"][1]["start"] + 0.8),
                ("½", "of participants opened VistaDex's evidence; they became more cautious, not more confident", tm["findings"]["lines"][2]["start"] + 0.8)]
        for i, (big, small, dl) in enumerate(rows):
            y = 270 + i * 235; text_in(d, (X, y), big, F("Fraunces-400", 120), LIME, t, dl)
            ft = F("Inst-400", 38); words = small.split(); lines = [""]
            for w_ in words:
                if d.textlength(lines[-1] + " " + w_, font=ft) > 1000: lines.append(w_)
                else: lines[-1] = (lines[-1] + " " + w_).strip()
            for j, l in enumerate(lines): text_in(d, (X + 560, y + 28 + j * 50), l, ft, CREAM, t, dl + 0.15)
    else:
        mark(d, X, 300); text_in(d, (X, 430), "The evidence is shown.", F("Fraunces-400", 120), CREAM, t, 0.1); text_in(d, (X, 570), "You decide.", F("Fraunces-400", 120), LIME, t, 0.35)
        text_in(d, (X, 760), "vistadex-app.pages.dev", F("Mono-500", 34), LIME, t, 0.7)
        text_in(d, (X, 850), "Recorded on the real interface (key-free demo mode + a hand-checked sample report). Narration: AI-generated voice.", F("Inst-400", 26), MUTED, t, 0.9)
    return im
# ---------------- overlays ----------------
CAPF = F("Inst-600", 40); CHF = F("Mono-500", 24)
def wrap(d, txt, font, maxw):
    lines = [""]
    for w_ in txt.split():
        if d.textlength((lines[-1] + " " + w_).strip(), font=font) > maxw: lines.append(w_)
        else: lines[-1] = (lines[-1] + " " + w_).strip()
    return lines
def overlays(im, t):
    import os
    if os.environ.get("CLEAN"): return im
    d = ImageDraw.Draw(im, "RGBA")
    for (a, b, txt) in caps:
        if a <= t <= b:
            k = min(1, (t - a) / 0.15, (b - t) / 0.15); lines = wrap(d, txt, CAPF, 1400); lh = 54
            bw = max(d.textlength(l, font=CAPF) for l in lines) + 56; bh = lh * len(lines) + 30; x0 = (OW - bw) / 2; y0 = OH - 70 - bh
            d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=14, fill=CHAR + (int(228 * k),))
            for j, l in enumerate(lines): d.text((OW / 2, y0 + 15 + j * lh + lh / 2), l, font=CAPF, fill=CREAM + (int(255 * k),), anchor="mm")
    for i, (a, label) in enumerate(chapters):
        b = a + 3.6
        if a <= t <= b and segs[screen_seg]["start"] + XF < t:
            k = min(1, (t - a) / 0.3, (b - t) / 0.4); w = d.textlength(label.upper(), font=CHF) + 44
            y = OH - 330; d.rounded_rectangle((60, y, 60 + w, y + 54), radius=8, fill=LIME + (int(245 * k),)); d.text((60 + 22, y + 27), label.upper(), font=CHF, fill=INK + (int(255 * k),), anchor="lm")
    return im
# ---------------- face cam (optional) ----------------
def face_overlay(im, t, fr):
    if fr is None: return im
    s = 360; f = fr.resize((s, s)); mask = Image.new("L", (s, s), 0); ImageDraw.Draw(mask).ellipse((0, 0, s, s), fill=255)
    ring = Image.new("RGBA", (s + 16, s + 16), (0, 0, 0, 0)); ImageDraw.Draw(ring).ellipse((0, 0, s + 15, s + 15), fill=LIME + (255,))
    im.paste(ring, (OW - s - 64, OH - s - 200), ring); im.paste(f, (OW - s - 56, OH - s - 192), mask); return im
# ---------------- render ----------------
N = int(TOTAL * FPS)
ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
def seg_frame(sg, t):
    lt = t - sg["start"]
    return screen_frame(lt) if sg["kind"] == "screen" else card(sg["card"], lt)
for i in range(N):
    t = i / FPS; act = [sg for sg in segs if sg["start"] <= t < sg["start"] + sg["dur"]]
    if len(act) == 1: im = seg_frame(act[0], t)
    else:
        a, b = act[0], act[1]; k = (t - b["start"]) / XF; im = Image.blend(seg_frame(a, t), seg_frame(b, t), max(0, min(1, k)))
    if t > TOTAL - 0.8: im = Image.blend(im, Image.new("RGB", (OW, OH), PAGE), (t - (TOTAL - 0.8)) / 0.8)
    im = overlays(im, t)
    ff.stdin.write(im.tobytes())
    if i % 300 == 0: print(f"frame {i}/{N}", flush=True)
ff.stdin.close(); ff.wait(); print("video", OUT, TOTAL)
