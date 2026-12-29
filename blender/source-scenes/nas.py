"""ESP32 NAS: a drive enclosure with three bays. The activity bars run in a closed loop."""
import math

import bmesh
from mathutils import Matrix

import kit as k

FRAMES = 40


def build():
    sc = k.scene("nas", 10, FRAMES)
    dark, steel, black = k.metal("dark", "#4A505B", .32), k.metal("steel", "#A2ABB8", .24), k.metal("black", "#171A20", .3)
    blue, ice, green = k.emit("blue", "#1C46FF", 2.3), k.emit("ice", "#6FA6FF", 2.6), k.emit("green", k.LIME, 4)
    root = k.empty(sc, "root", rot=(0, 0, math.radians(38)))
    W, D, H = 2.25, 3.6, 1.7
    k.box(sc, "body", (W, D, H), dark, .09, 4, parent=root)
    k.box(sc, "lip", (W + .05, .14, H + .05), steel, .05, 3, parent=root, loc=(0, -D / 2 + .02, 0))
    k.box(sc, "face", (W - .1, .1, H - .1), black, .05, 3, parent=root, loc=(0, -D / 2 - .06, 0))
    y = -D / 2 - .12
    for i in range(3):
        x = -.72 + i * .56
        k.box(sc, "bay", (.49, .06, 1.38), dark, .03, 3, parent=root, loc=(x, y, .02))
        k.box(sc, "glassy", (.40, .05, 1.26), black, .02, 2, parent=root, loc=(x, y - .02, .02))
        for j in range(16):
            lamp = k.box(sc, "led", (.10, .02, .052), blue, .006, 1, parent=root, loc=(x, y - .055, -.50 + j * .070))
            f = (1, 2, 1)[i]
            d = lamp.driver_add("color", 0).driver
            d.type, d.expression = "SCRIPTED", f"0.12+1.0*max(0,min(1,6*(0.62+0.34*sin(frame*{k.TAU * f / FRAMES}+{i * 2.1})-{j / 16})))"
        k.box(sc, "tray", (.40, .03, .05), ice if i == 0 else blue, .01, 1, parent=root, loc=(x, y - .05, -.66))
    for z, r in ((.52, .10), (.12, .07)):
        k.cyl(sc, "knob", r, .1, steel, .015, 48, parent=root, loc=(.90, y, z), rot=(math.pi / 2, 0, 0))
        k.cyl(sc, "knob2", r * .6, .12, black, .01, 48, parent=root, loc=(.90, y, z), rot=(math.pi / 2, 0, 0))
    for z in (-.24, -.44):
        k.box(sc, "port", (.16, .04, .10), steel, .01, parent=root, loc=(.90, y, z))
        k.box(sc, "port_in", (.12, .05, .06), black, .004, parent=root, loc=(.90, y - .005, z))
    k.box(sc, "ok", (.05, .03, .05), green, .01, parent=root, loc=(.90, y - .01, -.62))
    vents = bmesh.new()  # perforated side
    for r in range(4):
        for c in range(26):
            bmesh.ops.create_cube(vents, size=1, matrix=Matrix.Translation((-W / 2, -1.05 + c * .082, .55 - r * .085)) @ Matrix.Diagonal((.02, .045, .05, 1)))
    k.obj(sc, "vents", vents, black, parent=root)
    k.box(sc, "groove", (.03, 3.0, .03), black, .004, parent=root, loc=(-W / 2, 0, .06))
    k.box(sc, "groove", (.03, 3.0, .03), black, .004, parent=root, loc=(-W / 2, 0, -.55))
    k.box(sc, "grip", (.05, .26, .62), steel, .02, parent=root, loc=(-W / 2, -1.45, .28))
    for x in (-.85, .85):
        k.box(sc, "foot", (.3, 3.0, .12), black, .03, parent=root, loc=(x, 0, -H / 2 - .06))
    k.camera(sc, (0, -11, 2.7), (.05, 0, .06), 50, ortho=4.55)
    k.world(sc, [((-1, -.4, .4), "#AFC4F5", 1.4, 5), ((.4, -.8, .6), "#DCE6FF", .9, 7), ((0, .2, 1), "#FFFFFF", 1.6, 7)], "#07090E", 1, strips=.4)
    k.area(sc, (-6, -4, 3), (0, 0, 0), 1.8, 760, "#C6D5FF")
    k.area(sc, (0, 3, 6), (0, 0, 0), 2.2, 420, "#E9F0FF")
    k.area(sc, (5, -6, 2), (0, 0, 0), 1.6, 620, "#A8BEFF")
    return sc
