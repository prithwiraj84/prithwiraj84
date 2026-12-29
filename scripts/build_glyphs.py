"""Export the glyph outlines the page uses to glyphs.json, so the tiles need no web fonts and
the daily job needs no font tools. Run once: python build_glyphs.py FONT_DIR  (fonttools, uharfbuzz)."""
import io
import json
import os
import sys

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

D = sys.argv[1]
FONTS = {"body": ("MPlus1.ttf", 500), "bold": ("MPlus1.ttf", 700), "mono": ("JBMono.ttf", 500),
         "name": ("Exo2-Italic.ttf", 800), "role": ("Exo2-Italic.ttf", 600), "script": ("Caveat.ttf", 600)}
CHARS = [chr(c) for c in range(32, 127)] + list("–—•·→’…×")
out = {}
for key, (file, weight) in FONTS.items():
    f = instantiateVariableFont(TTFont(os.path.join(D, file)), {"wght": weight})
    gs, cmap, k = f.getGlyphSet(), f.getBestCmap(), 1000 / f["head"].unitsPerEm
    glyphs = {}
    for ch in CHARS:
        if ord(ch) not in cmap:
            continue
        pen = SVGPathPen(gs, ntos=lambda v: str(round(v)))
        gs[cmap[ord(ch)]].draw(TransformPen(pen, (k, 0, 0, -k, 0, 0)))
        glyphs[ch] = [round(gs[cmap[ord(ch)]].width * k), pen.getCommands()]
    buf = io.BytesIO()
    f.save(buf)
    face = hb.Font(hb.Face(buf.getvalue()))
    kern = {}
    letters = [c for c in glyphs if c.isalnum() or c in "-/.,'’&"]
    for a in letters:
        for b in letters:
            t = hb.Buffer()
            t.add_str(a + b)
            t.guess_segment_properties()
            hb.shape(face, t, {"kern": True, "liga": False, "calt": False, "clig": False})
            if len(t.glyph_positions) == 2:
                d = round(t.glyph_positions[0].x_advance * k) - glyphs[a][0]
                if abs(d) >= 4:
                    kern[a + b] = d
    out[key] = {"glyphs": glyphs, "kern": kern}
    print(key, len(glyphs), len(kern))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "glyphs.json"), "w"), separators=(",", ":"), ensure_ascii=True)
