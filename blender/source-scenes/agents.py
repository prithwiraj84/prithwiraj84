"""Omnivra: a stack of department plates under a planning cube. Everything loops in FRAMES."""
import math

import kit as k

FRAMES = 48


def build():
    sc = k.scene("agents", 12, FRAMES)
    dark, steel, black = k.metal("dark", "#39414F", .22), k.metal("steel", "#7F8AA0", .18), k.metal("black", "#0B0D13", .3)
    blue, green, amber, white = k.emit("blue", "#2F62FF", 3.4), k.emit("green", k.LIME, 2.6), k.emit("amber", "#FF9D5C", 2.2), k.emit("white", "#BFDCFF", 2.2)
    ice = k.glass("ice", "#BFD8FF", .22, .3, .03, "#3F74FF", .7)
    lid = k.emit("lid", "#5FA2FF", 1.5)
    root = k.empty(sc, "root", rot=(0, 0, math.radians(45)))
    # landing plate
    k.slab(sc, "base", 3.1, 3.1, .12, .3, black, .03, parent=root, loc=(0, 0, -.15))
    k.slab(sc, "base2", 2.55, 2.55, .12, .26, dark, .03, parent=root, loc=(0, 0, -.04))
    k.rect_tube(sc, "base_neon", 2.72, 2.72, .28, .018, blue, parent=root, loc=(0, 0, -.075))
    for i in range(4):
        a = i * math.pi / 2
        for t in (-.62, .62):
            k.box(sc, "stud", (.5, .035, .03), blue, .008, parent=root, loc=(1.42 * math.cos(a) - t * math.sin(a), 1.42 * math.sin(a) + t * math.cos(a), -.085), rot=(0, 0, a + math.pi / 2))
    floors = [(1.95, .30, blue, .22), (1.86, .24, amber, .62), (2.0, .26, green, 1.12), (1.30, .16, blue, 1.58)]
    for i, (w, h, lamp, z) in enumerate(floors):
        f = k.empty(sc, f"floor{i}", root, loc=(0, 0, z))
        k.wave(f, "location", 2, z, .035, FRAMES, -i * .9)
        k.slab(sc, "plate_lo", w, w, h * .42, .24, dark, .03, parent=f, loc=(0, 0, -h * .32))
        k.slab(sc, "plate_hi", w, w, h * .42, .24, black if i != 2 else dark, .03, parent=f, loc=(0, 0, h * .32))
        k.slab(sc, "plate_in", w - .1, w - .1, h * .5, .2, steel, .02, parent=f)
        tube = k.rect_tube(sc, "neon", w - .03, w - .03, .23, .034 if i != 3 else .026, lamp, parent=f)
        k.wave(tube, "color", 0, .9, .25, FRAMES, -i * 1.2, 2)
        for a in range(4):  # clamps on every side
            t = a * math.pi / 2
            k.box(sc, "clamp", (.34, .10, h * 1.02), steel, .02, parent=f, loc=(w / 2 * math.cos(t), w / 2 * math.sin(t), 0), rot=(0, 0, t + math.pi / 2))
        k.slab(sc, "deck", w * .62, w * .62, .03, .12, dark, .01, parent=f, loc=(0, 0, h * .55))
    # the planner
    cube = k.empty(sc, "cube", root, loc=(0, 0, 2.28))
    k.wave(cube, "location", 2, 2.30, .05, FRAMES, 1.2)
    k.spin(cube, 2, .25, FRAMES)
    s = 1.02
    k.box(sc, "shell", (s, s, s), ice, .07, 4, parent=cube)
    k.box(sc, "heart", (.55, .55, .55), black, .06, 3, parent=cube)
    e = s / 2 - .03
    for x in (-e, e):
        for y in (-e, e):
            k.tube(sc, "edge", [(x, y, -e), (x, y, e)], .012, steel, parent=cube)
            k.tube(sc, "edge", [(x, -e, y), (x, e, y)], .012, steel, parent=cube)
            k.tube(sc, "edge", [(-e, x, y), (e, x, y)], .012, steel, parent=cube)
    k.slab(sc, "lid", .42, .42, .05, .14, lid, .015, parent=cube, loc=(0, 0, s / 2 + .01), rot=(0, 0, math.pi / 4))
    k.rect_tube(sc, "lid_ring", .74, .74, .2, .016, blue, parent=cube, loc=(0, 0, s / 2 + .01), rot=(0, 0, math.pi / 4))
    for i in range(4):  # the same sign on all four faces, so a quarter turn closes the loop
        t = i * math.pi / 2
        face = k.empty(sc, "face", cube, rot=(math.pi / 2, 0, t + math.pi / 2), loc=(.515 * math.cos(t), .515 * math.sin(t), 0))
        for j in range(3):
            a0 = j * k.TAU / 3
            k.tube(sc, "sign", [(.17 * math.cos(a0 + u * .15), .17 * math.sin(a0 + u * .15), 0) for u in range(11)], .014, white, parent=face)
            k.ball(sc, "dot", .036, white, 20, parent=face, loc=(.17 * math.cos(a0 - .28), .17 * math.sin(a0 - .28), 0))
    k.camera(sc, (0, -9, 7.0), (0, 0, 1.18), 50, ortho=4.9)
    k.world(sc, [((-1, -.5, .1), "#6F9BFF", 2.6, 4), ((.9, -.7, 0), "#8FB0FF", 1.6, 5), ((1, -.5, .4), "#8FA8FF", 1.4, 5), ((0, -.6, 1), "#DCE8FF", 1.6, 10), ((1, .4, .2), k.ORANGE, 1.0, 8)], "#06080F", 1, strips=.6)
    k.area(sc, (-4, -4, 5), (0, 0, 1), 1.6, 620, "#A9C4FF")
    k.area(sc, (4, -3, 3), (0, 0, 1), 1.4, 420, "#8FA6FF")
    k.area(sc, (0, 1.2, 8), (0, 0, 1.5), 1.4, 420, "#DCE8FF")
    return sc
