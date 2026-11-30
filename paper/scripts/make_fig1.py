#!/usr/bin/env python3
"""Figure 1: two crops of a live-site report (captured at deviceScaleFactor 2 with paper/scripts/capture_fig1.cjs)
composed on the page colour, with four numbered callouts.

    python3 paper/scripts/make_fig1.py <shots dir>     # needs full-1024.png from capture_fig1.cjs
Writes paper/figures/fig-report.png (300 dpi). Crop boxes are CSS px at a 1024-px viewport.
"""
import sys, os, glob
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from libertine_ttf import convert_all
D = sys.argv[1]; K = 2
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")
full = Image.open(f"{D}/full-1024.png").convert("RGB")
box = lambda x, y, w, h: tuple(int(v * K) for v in (x, y, x + w, y + h))
# summary panel, from the caveat to the line that counts leads and objections; then the first claim card
summ = full.crop(box(232, 318 + 280, 768, 615))
claim = full.crop(box(264, 2041, 704, 541))
PAGE, CREAM, INK, LIME = (11, 59, 44), (238, 242, 226), (11, 46, 34), (203, 239, 106)
G, R = 40, 56                                  # gutter, panel radius (2x px)
# put the claim card on a cream panel like the report's own
pad = 32
cp = Image.new("RGB", (claim.width + 2 * pad, summ.height), CREAM)
cp.paste(claim, (pad, (summ.height - claim.height) // 2))
W = G + summ.width + G + cp.width + G; H = G + summ.height + G
canvas = Image.new("RGB", (W, H), PAGE)
def rounded(img, r):
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, img.width - 1, img.height - 1], r, fill=255); return m
canvas.paste(summ, (G, G), rounded(summ, R))
x2 = G + summ.width + G
canvas.paste(cp, (x2, G), rounded(cp, R))
fd = convert_all(os.path.join(D, "..", "fonts"))
font = ImageFont.truetype(os.path.join(fd, "LinLibertine_RB.ttf"), 46)
dr = ImageDraw.Draw(canvas)
def callout(n, x, y):
    r = 34
    dr.ellipse([x - r - 5, y - r - 5, x + r + 5, y + r + 5], fill=LIME)
    dr.ellipse([x - r, y - r, x + r, y + r], fill=INK)
    dr.text((x, y + 2), str(n), font=font, fill=LIME, anchor="mm")
sy = lambda y: G + (y - 280) * K               # summary: CSS y within the section -> canvas
cy = lambda y: G + (summ.height - claim.height) // 2 + y * K
callout(1, x2 + pad + 548 * K, cy(16))                       # status label on the claim
callout(2, x2 + pad + 0 * K - 4, cy(352))                    # quoted sources
callout(3, G + 8, sy(857) + 14)                          # "1 lead to check" in the summary line
callout(4, G + 640 * K, sy(630))                             # How this was calculated
callout(1, G + 18 * K, sy(686))                              # status tiles
canvas.save(f"{OUT}/fig-report.png", dpi=(300, 300))
print(canvas.size)
