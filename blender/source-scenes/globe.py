"""Capabilities: a wire globe with dotted land, one turn per loop. part=sat renders the satellite."""
import json
import math
import os

import bmesh
import numpy as np
from mathutils import Matrix, Vector

import kit as k

FRAMES = 96


def on(lon, lat, r=1.0):
    a, b = math.radians(lon), math.radians(lat)
    return (r * math.cos(b) * math.cos(a), r * math.cos(b) * math.sin(a), r * math.sin(b))


def inside(pts, ring):
    x, y = pts[:, 0], pts[:, 1]
    c = np.zeros(len(pts), bool)
    r = np.asarray(ring)
    for (x0, y0), (x1, y1) in zip(r, np.roll(r, -1, 0)):
        hit = (y0 > y) != (y1 > y)
        if y1 != y0:
            c ^= hit & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return c


def satellite(sc):
    dark, steel, gold = k.metal("dark", "#8A92AE", .3), k.metal("steel", "#AEB6CC", .2), k.metal("gold", "#9A93A8", .35)
    cell, line, lamp = k.metal("cell", "#6A74C8", .3, .3), k.metal("line", "#C5CCF0", .25), k.emit("lamp", k.CYAN, 5)
    root = k.empty(sc, "sat", rot=(math.radians(28), math.radians(34), math.radians(24)))
    k.box(sc, "bus", (.5, .5, .62), dark, .05, 3, parent=root)
    k.box(sc, "wrap", (.54, .54, .34), gold, .03, 2, parent=root)
    k.cyl(sc, "head", .2, .16, steel, .03, 48, parent=root, loc=(0, 0, .38))
    k.lathe(sc, "dish", [(0, -.02), (.18, .01), (.33, .10), (.35, .12), (.33, .13), (.17, .04), (0, .01)], steel, 64, parent=root, loc=(0, -.36, -.18), rot=(math.radians(110), 0, 0))
    k.cyl(sc, "horn", .025, .24, dark, .005, 16, parent=root, loc=(0, -.5, -.15), rot=(math.radians(110), 0, 0))
    k.box(sc, "eye", (.10, .03, .06), lamp, .01, parent=root, loc=(0, -.28, .16))
    for s in (-1, 1):
        k.box(sc, "arm", (.36, .06, .06), steel, .01, parent=root, loc=(s * .42, 0, 0))
        for p in range(3):
            x = s * (.86 + p * .56)
            k.box(sc, "panel", (.52, .025, .74), cell, .008, parent=root, loc=(x, 0, 0))
            for i in range(5):
                k.box(sc, "grid", (.012, .034, .74), line, 0, parent=root, loc=(x - .26 + i * .13, 0, 0))
            for i in range(4):
                k.box(sc, "grid", (.52, .034, .012), line, 0, parent=root, loc=(x, 0, -.37 + i * .2467))
    k.camera(sc, (0, -10, 0), (0, 0, 0), 50, ortho=5.0)
    k.world(sc, [((-1, -.5, .5), "#C4CEFF", 2.4, 5), ((1, -.6, .2), "#8FA0E8", 1.2, 5), ((0, -.5, 1), "#FFFFFF", 1.6, 8)], "#0A0C16", 1)
    k.area(sc, (-4, -5, 4), (0, 0, 0), 1.5, 900, "#FFFFFF")
    k.area(sc, (4, -3, -2), (0, 0, 0), 1.5, 420, "#9FB0FF")
    return sc


def crystal(sc, kind):
    steel, lamp = k.metal("steel", "#8D97A6", .12), k.emit("lamp", "#E8801E", .75)
    pane = k.metal("pane", "#39424E", .16, .95, 0)
    bm = bmesh.new()
    if kind == "cube":
        bmesh.ops.create_cube(bm, size=1.5)
    elif kind == "gem":
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.05)
        bmesh.ops.scale(bm, vec=(1.45, .8, .8), verts=bm.verts)
    else:
        bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=1, radius2=1, depth=1.3)
    edges = [(e.verts[0].co.copy(), e.verts[1].co.copy()) for e in bm.edges]
    ob = k.obj(sc, "body", bm, lamp if kind == "hex" else pane, smooth=5, rot=(math.radians(28), math.radians(22), math.radians(33)))
    for a, b in edges:
        k.tube(sc, "edge", [a, b], .035 if kind != "gem" else .02, steel, parent=ob)
    k.camera(sc, (0, -10, 0), (0, 0, 0), 50, ortho=3.6)
    k.world(sc, [((-1, -.4, .6), "#C9D8FF", 2.0, 5), ((1, -.5, -.2), k.ORANGE, 2.6, 5), ((0, -.6, 1), "#FFFFFF", 1.6, 9)], "#07090D", 1, strips=.5)
    k.area(sc, (-4, -5, 4), (0, 0, 0), 1.5, 380, "#DCE6FF")
    k.area(sc, (4, -3, -2), (0, 0, 0), 1.5, 260, k.ORANGE)
    return sc


def build(part="globe"):
    sc = k.scene("globe", 10, FRAMES)
    if part == "sat":
        return satellite(sc)
    if part in ("cube", "gem", "hex"):
        return crystal(sc, part)
    wire, coast, dots = k.emit("wire", "#6FA8E8", .35), k.emit("coast", "#CFEAFF", 1.5), k.emit("dots", "#8FC9F5", .85)
    tilt = k.empty(sc, "tilt", rot=(math.radians(14), math.radians(-10), 0))
    g = k.empty(sc, "globe", tilt)
    k.spin(g, 2, 1, FRAMES, math.radians(-10))
    for lat in range(-75, 90, 15):
        k.tube(sc, "par", [on(x, lat, .995) for x in range(0, 360, 4)], .0022, wire, closed=True, res=1, parent=g)
    for lon in range(0, 180, 15):
        k.tube(sc, "mer", [on(lon, x, .995) for x in range(0, 360, 4)], .0022, wire, closed=True, res=1, parent=g)
    land = json.load(open(os.path.join(os.environ["PD_TEX"], "land.geojson")))
    rings = []
    for f in land["features"]:
        geo = f["geometry"]
        for poly in ([geo["coordinates"]] if geo["type"] == "Polygon" else geo["coordinates"]):
            rings.append(poly[0])
    n = 5200
    i = np.arange(n) + .5
    lat = np.degrees(np.arcsin(1 - 2 * i / n))
    lon = (np.degrees(math.pi * (1 + 5 ** .5) * i) + 180) % 360 - 180
    pts, hit = np.c_[lon, lat], np.zeros(n, bool)
    for r in rings:
        hit |= inside(pts, r)
        if len(r) > 8:
            k.tube(sc, "coast", [on(x, y, 1.002) for x, y in r[:-1]], .0052, coast, closed=True, res=2, parent=g)
    bm = bmesh.new()
    for x, y in pts[hit]:
        d = Vector(on(x, y))
        bmesh.ops.create_circle(bm, cap_ends=True, segments=6, radius=.0125, matrix=Matrix.Translation(d) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4())
    k.obj(sc, "land", bm, dots, parent=g)
    k.ball(sc, "sea", .985, k.metal("sea", "#050B14", .35, 0, 0), 128)
    k.ball(sc, "air", 1.03, k.glass("air", "#8FD0FF", .10, .35, 0, "#59B8FF", 3.2, 5.5), 160)
    k.camera(sc, (0, -10, 0), (0, 0, 0), 50, ortho=2.5)
    k.world(sc, [((-.6, -.5, 1), "#9FD0FF", .5, 4)], "#02050A", 1)
    k.area(sc, (-3, -5, 4), (0, 0, 0), 1, 60, "#BFE0FF")
    return sc
