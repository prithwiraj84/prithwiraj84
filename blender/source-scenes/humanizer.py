"""AI Humanizer Pro: a forme of metal type, with one word being re-set.

Six by three sorts reading SAY IT / LIKE A / PERSON; the last word is lifted and lacquered.
Needs a font file for the letters: set PD_FONT to a Sora Bold .ttf (OFL).
"""
import math
import os

import rig

NAME = "PD_Humanizer"
FLOOR_Z = -0.30
ROWS = ["SAY IT", "LIKE A", "PERSON"]


def build():
    sc = rig.new_scene(NAME)
    m = rig.palette()
    font = os.environ.get("PD_FONT", "")
    root = rig.empty(sc, "root", rot=(0, 0, math.radians(16)))
    px, py = 0.80, 1.06
    w, d = 6 * px, 3 * py

    # galley tray and locking furniture
    rig.box(sc, "tray", (w + 0.95, d + 0.95, 0.14), m["dark"], 0.05, 4, parent=root, loc=(0, 0, -0.21))
    for y in (-1, 1):
        rig.box(sc, "wall", (w + 0.95, 0.16, 0.52), m["dark"], 0.03, 4, parent=root, loc=(0, y * (d / 2 + 0.395), 0.02))
    for x in (-1, 1):
        rig.box(sc, "wall", (0.16, d + 0.95, 0.52), m["dark"], 0.03, 4, parent=root, loc=(x * (w / 2 + 0.395), 0, 0.02))
    rig.box(sc, "furniture", (w + 0.55, 0.22, 0.34), m["mint"], 0.02, parent=root, loc=(0, d / 2 + 0.16, 0.02))
    rig.box(sc, "furniture", (0.22, d + 0.1, 0.34), m["mint"], 0.02, parent=root, loc=(-w / 2 - 0.16, 0, 0.02))
    for i in range(3):
        y = -d / 2 + py * (i + 0.5)
        rig.cylinder(sc, "quoin", 0.10, 0.40, m["steel"], 0.015, 6, parent=root, loc=(w / 2 + 0.17, y, 0.05))
        l = rig.cylinder(sc, "quoin_lamp", 0.04, 0.42, m["orange"] if i == 0 else m["black"], 0.01, 24, parent=root,
                         loc=(w / 2 + 0.17, y, 0.05))
        l.color = (1.2,) * 3 + (1,)

    lift = [0.34, 0.20, 0.44, 0.27, 0.52, 0.36]
    pull = [-0.20, -0.34, -0.12, -0.28, -0.06, -0.22]
    tilt = [0.03, -0.04, 0.05, -0.02, 0.04, -0.05]
    for r, row in enumerate(ROWS):
        y = d / 2 - py * (r + 0.5)
        for c, ch in enumerate(row):
            x = -w / 2 + px * (c + 0.5)
            hot = r == 2
            h = 0.62 if ch != " " else 0.34
            z = lift[c] if hot else 0.0
            s = rig.empty(sc, f"sort_{r}{c}", root, (x, y + (pull[c] if hot else 0), z), (tilt[c] if hot else 0, tilt[-c - 1] if hot else 0, 0))
            body = m["lime_solid"] if hot else (m["steel"] if ch != " " else m["black"])
            rig.box(sc, "body", (px - 0.05, py - 0.06, h), body, 0.03, 3, parent=s, loc=(0, 0, h / 2 - 0.14))
            if ch == " ":
                continue
            # the nick every real sort has, on its lower face
            rig.box(sc, "nick", (px - 0.03, 0.03, 0.05), m["black"], 0.008, 1, parent=s, loc=(0, -(py - 0.06) / 2, 0.02))
            rig.text(sc, "face", ch, font, 0.80, 0.045, m["black"] if hot else m["dark"], 0.008, parent=s,
                     loc=(0, 0, h - 0.14 + 0.045))

    rig.studio(sc, 1.15, power=0.8)
    rig.camera(sc, (2.6, -10.8, 14.6), (0, -0.05, 0.1), lens=55, shift=(-0.21, 0.0))
    return sc
