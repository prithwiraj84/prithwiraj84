"""Developer tool: extract glyph outlines so every SVG can draw its own text.

    pip install fonttools
    python scripts/build_glyphs.py Sora[wght].ttf GeistMono[wght].ttf

Writes scripts/glyphs.json. Both fonts are under the SIL Open Font License.
"""
import json
import pathlib
import sys

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 .,:;+-#%/()'&"
FACES = {"sora600": (0, 600), "sora700": (0, 700), "mono500": (1, 500)}

out = {}
for name, (index, weight) in FACES.items():
    font = instancer.instantiateVariableFont(TTFont(sys.argv[1 + index]), {"wght": weight})
    glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
    k = 1000 / font["head"].unitsPerEm
    face = {}
    for ch in CHARS:
        glyph = glyphs[cmap[ord(ch)]]
        pen = SVGPathPen(glyphs, ntos=lambda v: str(round(v)))
        glyph.draw(TransformPen(pen, (k, 0, 0, -k, 0, 0)))
        face[ch] = [round(glyph.width * k), pen.getCommands()]
    out[name] = face
path = pathlib.Path(__file__).with_name("glyphs.json")
path.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
print(path, path.stat().st_size, "bytes")
