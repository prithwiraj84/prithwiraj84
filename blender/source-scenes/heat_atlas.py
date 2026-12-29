"""Delhi NCR Heat Atlas: the 2025 daytime temperature field as a physical model.

Column height and colour are the project's own measured values (data/heat_atlas_2025_day.json,
aggregated from its published raster). Eight sheets: one per observed frame, 1990 to 2025;
the columns stand on the newest one.
"""
import json
import math
import os

import bmesh
import bpy
import rig

NAME = "PD_HeatAtlas"
FLOOR_Z = -1.40
CELL = 0.0555
SHEETS = 8


def heat_material():
    m, done = rig._mat("PD_heat")
    if done:
        return m
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "heat"
    nt.links.new(at.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.42
    p.inputs["Coat Weight"].default_value = 0.2
    return m


def ramp(t):
    """Mint (cool) to ivory to signal orange (hot), in linear light."""
    stops = [(0.0, rig.lin("#6DB8A1")), (0.35, rig.lin("#B4DDCF")), (0.60, rig.lin("#F8F1E2")),
             (0.80, rig.lin("#FFA88C")), (1.0, rig.lin("#FF6A45"))]
    t = max(0.0, min(1.0, t))
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if t <= b:
            k = (t - a) / (b - a)
            return tuple(x + (y - x) * k for x, y in zip(ca, cb))
    return stops[-1][1]


def prism(bm, x, y, s, z0, z1, layer=None, col=None):
    v = [bm.verts.new((x + dx * s / 2, y + dy * s / 2, z)) for z in (z0, z1)
         for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    faces = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    for f in faces:
        face = bm.faces.new([v[i] for i in f])
        if layer:
            for lp in face.loops:
                lp[layer] = col


def sheet_bm(cells, z0, z1):
    """One solid sheet with the study area's outline: tops, bottoms and outer walls only."""
    bm = bmesh.new()
    cache = {}

    def vert(i, j, z):
        k = (i, j, z)
        if k not in cache:
            cache[k] = bm.verts.new((i * CELL, j * CELL, z))
        return cache[k]

    for (i, j) in cells:
        c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        bm.faces.new([vert(*p, z1) for p in c])
        bm.faces.new([vert(*p, z0) for p in reversed(c)])
        for (di, dj), (a, b) in (((0, -1), (0, 1)), ((1, 0), (1, 2)), ((0, 1), (2, 3)), ((-1, 0), (3, 0))):
            if (i + di, j + dj) not in cells:
                bm.faces.new([vert(*c[a], z0), vert(*c[b], z0), vert(*c[b], z1), vert(*c[a], z1)])
    return bm


def build():
    sc = rig.new_scene(NAME)
    m = rig.palette()
    here = os.path.dirname(os.path.abspath(__file__))
    grid = json.load(open(os.path.join(here, "data", "heat_atlas_2025_day.json"), encoding="utf-8"))["grid"]
    h, w = len(grid), len(grid[0])
    cells = {(x, h - 1 - y): v for y, row in enumerate(grid) for x, v in enumerate(row) if v is not None}
    vals = sorted(cells.values())
    lo, hi = vals[int(len(vals) * 0.02)], vals[int(len(vals) * 0.98)]
    root = rig.empty(sc, "root", rot=(0, 0, math.radians(152)))
    off = rig.empty(sc, "offset", root, (-w * CELL / 2, -h * CELL / 2, 0))

    bm = bmesh.new()
    layer = bm.loops.layers.float_color.new("heat")
    for (i, j), v in cells.items():
        t = (v - lo) / (hi - lo)
        prism(bm, (i + 0.5) * CELL, (j + 0.5) * CELL, CELL * 0.86, 0.0, 0.05 + 0.86 * max(0.0, min(1.05, t)) ** 1.35,
              layer, ramp(t))
    me = bpy.data.meshes.new("columns")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(heat_material())
    rig.link(sc, bpy.data.objects.new("columns", me), off)

    for s in range(SHEETS):
        top = -s * 0.17
        mat = m["ivory"] if s == 0 else m["steel"]
        rig.mesh_object(sc, f"sheet_{s}", sheet_bm(set(cells), top - (0.07 if s == 0 else 0.028), top), mat, parent=off, angle=20)
    corners = [(1.35, 0.9), (3.45, 1.0), (2.9, 3.9), (1.5, 3.6)]
    for x, y in corners:
        rig.cylinder(sc, "post", 0.03, SHEETS * 0.17, m["steel"], 0.006, 24, parent=off, loc=(x, y, -SHEETS * 0.085))

    rig.studio(sc, 1.2, power=0.85)
    rig.camera(sc, (3.2, -15.5, 9.8), (0, 0, -0.38), lens=54, shift=(-0.215, 0.004))
    return sc
