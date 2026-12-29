"""UltraSecure Archiver: an armoured vault. The lock ring turns through one tooth pitch per loop."""
import math

import bmesh
from mathutils import Matrix

import kit as k

FRAMES = 40


def build():
    sc = k.scene("vault", 10, FRAMES)
    dark, steel, black = k.metal("dark", "#565C66", .27), k.metal("steel", "#B9C1CB", .22), k.metal("black", "#1C2026", .33)
    green, soft = k.emit("green", "#3FEE3A", 2.8), k.emit("soft", "#3FEE3A", .9)
    root = k.empty(sc, "root", rot=(0, 0, math.radians(33)))
    k.box(sc, "body", (2, 2, 2), dark, .07, 3, parent=root)
    s = 1.0
    for x in (-s, s):  # corner armour
        for y in (-s, s):
            for z in (-s, s):
                for d in ((.52, .2, .2), (.2, .52, .2), (.2, .2, .52)):
                    k.box(sc, "corner", d, steel, .03, parent=root, loc=(x - math.copysign(d[0] / 2 - .07, x), y - math.copysign(d[1] / 2 - .07, y), z - math.copysign(d[2] / 2 - .07, z)))
                k.cyl(sc, "bolt", .045, .05, black, .008, 6, parent=root, loc=(x - math.copysign(.06, x), y + math.copysign(.075, y), z - math.copysign(.06, z)), rot=(math.pi / 2, 0, 0))
    for x in (-1, 1):
        k.box(sc, "rail", (.12, .12, 1.5), black, .02, parent=root, loc=(x * .98, -.98, 0))
        k.box(sc, "rail", (1.5, .12, .12), black, .02, parent=root, loc=(0, -.98, x * .98))
        k.box(sc, "rail", (.12, 1.5, .12), black, .02, parent=root, loc=(-.98, 0, x * .98))
    # door on -Y
    door = k.empty(sc, "door", root, loc=(0, -1.0, 0), rot=(math.pi / 2, 0, 0))
    k.slab(sc, "d1", 1.52, 1.52, .16, .2, black, .03, parent=door)
    k.slab(sc, "d2", 1.40, 1.40, .24, .22, steel, .04, parent=door)
    k.slab(sc, "d3", 1.20, 1.20, .30, .2, dark, .03, parent=door)
    k.rect_tube(sc, "d_neon", 1.27, 1.27, .2, .010, soft, parent=door, loc=(0, 0, .125))
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        k.cyl(sc, "dbolt", .06, .1, steel, .012, 6, parent=door, loc=(.70 * math.cos(a), .70 * math.sin(a), .16))
    k.cyl(sc, "well", .47, .1, black, .02, 96, parent=door, loc=(0, 0, .15))
    teeth = bmesh.new()
    for i in range(16):
        bmesh.ops.create_cube(teeth, size=1, matrix=Matrix.Rotation(i * k.TAU / 16, 4, "Z") @ Matrix.Translation((.43, 0, 0)) @ Matrix.Diagonal((.07, .085, .07, 1)))
    ring = k.obj(sc, "teeth", teeth, steel, parent=door, loc=(0, 0, .22))
    k.spin(ring, 2, 1 / 16, FRAMES)
    n = 96
    halo = k.tube(sc, "halo", [(.345 * math.cos(k.TAU * i / n), .345 * math.sin(k.TAU * i / n), .22) for i in range(n)], .026, green, closed=True, parent=door)
    head = k.cyl(sc, "key_head", .095, .03, green, .008, 40, parent=door, loc=(0, .075, .22))
    stem = k.box(sc, "key_stem", (.085, .19, .03), green, .01, parent=door, loc=(0, -.075, .22))
    for i, ob in enumerate((halo, head, stem)):
        k.wave(ob, "color", 0, .85, .3, FRAMES, i * .6)
    for z in (-.42, .42):  # hinges
        k.cyl(sc, "hinge", .07, .34, steel, .015, 32, parent=root, loc=(-.86, -1.12, z))
    # side with a hexagonal service hatch
    side = k.empty(sc, "side", root, loc=(-1.0, 0, 0), rot=(0, -math.pi / 2, 0))
    k.slab(sc, "s1", 1.4, 1.4, .08, .16, black, .02, parent=side)
    k.cyl(sc, "hex", .46, .16, steel, .03, 6, parent=side, rot=(0, 0, math.pi / 6), smooth=20)
    k.cyl(sc, "hex2", .34, .2, black, .03, 6, parent=side, rot=(0, 0, math.pi / 6), smooth=20)
    k.camera(sc, (0, -10, 2.0), (0, 0, .12), 50, ortho=4.55)
    k.world(sc, [((-1, -.3, .5), "#C9D8F5", 1.8, 6), ((1, -.6, .3), "#E8EEF8", 1.2, 7), ((0, -.4, 1), "#FFFFFF", 1.4, 9), ((1, .3, 0), k.ORANGE, 1.4, 6)], "#07090C", 1, strips=.6)
    k.area(sc, (-5, -4, 3.5), (0, 0, 0), 1.6, 700, "#C9D9FF")
    k.area(sc, (3, -6, 4), (0, 0, 0), 1.6, 760, "#FFFFFF")
    k.area(sc, (2, 4, 5), (0, 0, .5), 1.6, 700, "#FFD9B8")
    return sc
