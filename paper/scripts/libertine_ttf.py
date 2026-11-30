#!/usr/bin/env python3
"""Linux Libertine (the acmart text face) as TrueType, so matplotlib embeds it cleanly in PDF (no Type 3, no CFF
mismatch). The family is renamed "LibertineFig" so it never shadows the system OTF.

    OUT=<cache dir> python3 paper/scripts/libertine_ttf.py /usr/share/fonts/opentype/linux-libertine/LinLibertine_{R,RB,RI}.otf
make_figures.py calls convert_all() itself; the cache lives outside the repo.
"""
import sys
from fontTools.ttLib import TTFont, newTable
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
def conv(src, dst):
    f = TTFont(src); gs = f.getGlyphSet(); glyf = newTable("glyf"); glyf.glyphs = {}; glyf.glyphOrder = f.getGlyphOrder()
    for n in f.getGlyphOrder():
        pen = TTGlyphPen(gs); gs[n].draw(Cu2QuPen(pen, 1.0, reverse_direction=True)); glyf[n] = pen.glyph()
    f["glyf"] = glyf; f["loca"] = newTable("loca"); f["maxp"].tableVersion = 0x00010000
    for k in ["maxZones","maxTwilightPoints","maxStorage","maxFunctionDefs","maxInstructionDefs","maxStackElements","maxSizeOfInstructions","maxComponentElements"]: setattr(f["maxp"], k, 0 if k!="maxZones" else 1)
    f["maxp"].maxComponentDepth = 0
    del f["CFF "]
    if "VORG" in f: del f["VORG"]
    f["post"].formatType = 2.0; f["post"].extraNames=[]; f["post"].mapping={}; f["head"].glyphDataFormat = 0
    f.sfntVersion = "\x00\x01\x00\x00"; f.save(dst)

def rename(path):
    f = TTFont(path)
    for r in f["name"].names:
        if r.nameID in (1, 4, 6, 16):
            r.string = r.toUnicode().replace("Linux Libertine O", "LibertineFig").replace("LinLibertineO", "LibertineFig")
    f.save(path)

SRC = "/usr/share/fonts/opentype/linux-libertine"
def convert_all(out):
    import os
    os.makedirs(out, exist_ok=True)
    for n in ["LinLibertine_R", "LinLibertine_RB", "LinLibertine_RI"]:
        d = os.path.join(out, n + ".ttf")
        if not os.path.exists(d):
            conv(os.path.join(SRC, n + ".otf"), d); rename(d)
    return out

if __name__ == "__main__":
    import os
    for s in sys.argv[1:]:
        d = os.path.join(os.environ["OUT"], os.path.basename(s).replace(".otf", ".ttf")); conv(s, d); rename(d)
