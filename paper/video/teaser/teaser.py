# 30-second teaser: animated cards + three montage shots from the clean demo render, captions, music with a pulse.
import json, sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
T, V2, CLEAN, OUT = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
FPS, OW, OH, XF = 30, 1920, 1080, 0.35
tm = json.load(open(f"{T}/vo/timing.json")); dtl = json.load(open(f"{V2}/timeline.json")); dm = json.load(open(f"{V2}/marks.json"))
F = lambda n, s: ImageFont.truetype(f"{V2}/fonts/{n}.ttf", s)
PAGE, LIME, INK, CREAM, MUTED, CHAR = (11, 59, 44), (203, 239, 106), (11, 46, 34), (238, 242, 226), (181, 204, 188), (35, 38, 35)
s0 = dtl["segs"][1]["start"]; rs = dm["marks"]["home"]
clip_at = lambda scene, off: s0 + dm["marks"][scene] - rs + off
plan = [("t1", "card"), ("t2", "card"), ("t3", ("claims", 6.0)), ("t4", ("leads", 0.6)), ("t5", ("score", 5.2)), ("t6", "card"), ("t7", "card")]
segs, t = [], 0.0
for sid, kind in plan:
    dur = tm[sid]["dur"] + (0.55 if sid != "t7" else 1.6); segs.append(dict(id=sid, kind=kind, start=t, dur=dur)); t += dur - XF
TOTAL = segs[-1]["start"] + segs[-1]["dur"]
ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
def tin(d, xy, txt, font, fill, t, delay, dy=30, anchor="la"):
    k = ease((t - delay) / 0.45)
    if k > 0: d.text((xy[0], xy[1] + (1 - k) * dy), txt, font=font, fill=tuple(int(PAGE[i] + (fill[i] - PAGE[i]) * k) for i in range(3)), anchor=anchor)
def card(sid, t):
    im = Image.new("RGB", (OW, OH), PAGE); d = ImageDraw.Draw(im); C = OW / 2
    if sid == "t1":
        tin(d, (C, 420), "You've got a startup idea.", F("Fraunces-400", 120), CREAM, t, 0.05, anchor="mm")
        tin(d, (C, 590), "So you ask an AI chatbot.", F("Fraunces-400", 120), LIME, t, 1.3, anchor="mm")
    elif sid == "t2":
        w, h = 1100, 260; x0, y0 = C - w / 2, 300; k = ease(t / 0.4)
        d.rounded_rectangle((x0, y0 + (1 - k) * 30, x0 + w, y0 + h + (1 - k) * 30), radius=28, fill=tuple(int(PAGE[i] + (CHAR[i] - PAGE[i]) * k) for i in range(3)))
        tin(d, (x0 + 60, y0 + 70), "“This is a strong idea with huge potential.”", F("Inst-400", 50), CREAM, t, 0.2)
        tin(d, (x0 + 60, y0 + 160), "SOURCES CHECKED: ?", F("Mono-500", 30), MUTED, t, 0.6)
        tin(d, (C, 720), "Sounds sure. Shows nothing.", F("Fraunces-400", 96), LIME, t, 1.4, anchor="mm")
        tin(d, (C, 820), "(illustrative)", F("Inst-400", 26), MUTED, t, 1.4, anchor="mm")
    elif sid == "t6":
        tin(d, (C, 380), "16 / 18", F("Fraunces-400", 220), LIME, t, 0.1, anchor="mm")
        tin(d, (C, 560), "study participants found VistaDex more honest", F("Inst-400", 50), CREAM, t, 0.5, anchor="mm")
        tin(d, (C, 625), "about uncertainty than the chatbot they normally use", F("Inst-400", 50), CREAM, t, 0.6, anchor="mm")
    else:
        s = 120; x, y = C - s / 2, 260; k = ease(t / 0.4)
        if k > 0: d.rounded_rectangle((x, y, x + s, y + s), radius=30, fill=LIME); d.text((C, y + s / 2 + 3), "V", font=F("Fraunces-400", 76), fill=INK, anchor="mm")
        tin(d, (C, 510), "VistaDex", F("Fraunces-400", 140), CREAM, t, 0.2, anchor="mm")
        tin(d, (C, 650), "Evidence before judgement.", F("Fraunces-400", 80), LIME, t, 0.7, anchor="mm")
        tin(d, (C, 790), "vistadex-app.pages.dev  ·  narration: AI-generated voice", F("Mono-500", 28), MUTED, t, 1.0, anchor="mm")
    return im
# clean demo frames for montage shots
def clip_frames(at, dur):
    p = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{at:.2f}", "-i", CLEAN, "-t", f"{dur:.2f}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    n = len(p) // (OW * OH * 3); return [Image.frombytes("RGB", (OW, OH), p[i * OW * OH * 3:(i + 1) * OW * OH * 3]) for i in range(n)]
clips = {sg["id"]: clip_frames(clip_at(*sg["kind"]), sg["dur"] + 0.1) for sg in segs if sg["kind"] != "card"}
labels = {"t3": "CLAIMS, CHECKED AGAINST SOURCES", "t4": "LEADS TO CHECK", "t5": "A SCORE YOU CAN TAKE APART"}
CAPF = F("Inst-600", 44); LF = F("Mono-500", 26)
caps = []
for sg in segs:
    for ln in tm[sg["id"]]["lines"]: caps.append((sg["start"] + 0.25 + ln["start"], sg["start"] + 0.25 + ln["end"] + 0.1, ln["text"]))
def frame(sg, t):
    lt = t - sg["start"]
    if sg["kind"] == "card": return card(sg["id"], lt)
    fr = clips[sg["id"]]; im = fr[min(len(fr) - 1, int(lt * FPS))].copy(); d = ImageDraw.Draw(im, "RGBA")
    k = min(1, lt / 0.3); w = d.textlength(labels[sg["id"]], font=LF) + 48
    d.rounded_rectangle((60, 54, 60 + w, 54 + 62), radius=8, fill=LIME + (int(245 * k),)); d.text((84, 85), labels[sg["id"]], font=LF, fill=INK + (int(255 * k),), anchor="lm")
    return im
ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", f"{T}/teaser_video.mp4"], stdin=subprocess.PIPE)
for i in range(int(TOTAL * FPS)):
    t = i / FPS; act = [sg for sg in segs if sg["start"] <= t < sg["start"] + sg["dur"]]
    im = frame(act[0], t) if len(act) == 1 else Image.blend(frame(act[0], t), frame(act[1], t), max(0, min(1, (t - act[1]["start"]) / XF)))
    d = ImageDraw.Draw(im, "RGBA")
    for a, b, txt in caps:
        if a <= t <= b:
            k = min(1, (t - a) / 0.12, (b - t) / 0.12); tw = d.textlength(txt, font=CAPF)
            if tw > 1500:
                words = txt.split(); half = len(words) // 2; lines = [" ".join(words[:half]), " ".join(words[half:])]
            else: lines = [txt]
            bw = max(d.textlength(l, font=CAPF) for l in lines) + 60; bh = 58 * len(lines) + 30; x0 = (OW - bw) / 2; y0 = OH - 80 - bh
            d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=14, fill=CHAR + (int(230 * k),))
            for j, l in enumerate(lines): d.text((OW / 2, y0 + 15 + 58 * j + 29), l, font=CAPF, fill=CREAM + (int(255 * k),), anchor="mm")
    if t > TOTAL - 0.6: im = Image.blend(im, Image.new("RGB", (OW, OH), PAGE), (t - (TOTAL - 0.6)) / 0.6)
    ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait()
json.dump(dict(total=TOTAL, vo=[(sg["id"], sg["start"] + 0.25) for sg in segs], segs=segs), open(f"{T}/timeline.json", "w"), indent=1)
print("teaser video", TOTAL)
