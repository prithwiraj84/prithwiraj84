"""Hero: the orchestration engine, its pedestal, and the planet it stands on.

part=engine renders the turning sphere and orbits; part=ground renders pedestal and planets.
The camera frames the whole hero (900 x 275 units) with the sphere at HERO_X, HERO_Y.
"""
import math
import os
import random

import bmesh
from mathutils import Matrix, Vector

import kit as k

HW, HH, HERO_X, HERO_Y, PX_R = 900, 275, 684, 106, 80  # hero units; sphere radius in those units
FRAMES = 75
FONT = os.environ.get("PD_FONT")


def strip(name, color, strength, side, lo=-0.2, hi=0.8, floor=0.02):
    """Lamp strip that is lit on one side of the machine only, whatever its rotation."""
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    out, em, geo = N("ShaderNodeOutputMaterial"), N("ShaderNodeEmission"), N("ShaderNodeNewGeometry")
    dot, mr = N("ShaderNodeVectorMath"), N("ShaderNodeMapRange")
    dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = Vector(side).normalized()
    mr.interpolation_type = "SMOOTHSTEP"
    for i, v in zip(("From Min", "From Max", "To Min", "To Max"), (lo, hi, floor * strength, strength)):
        mr.inputs[i].default_value = v
    L(geo.outputs["Position"], dot.inputs[0])
    L(dot.outputs["Value"], mr.inputs["Value"])
    L(mr.outputs[0], em.inputs["Strength"])
    em.inputs["Color"].default_value = k.lin(color)
    L(em.outputs[0], out.inputs["Surface"])
    return m


def orbit_mat(name, color, strength, bright, width, floor, frames=FRAMES, pulse=0.0, turns=1, dark=None):
    """Glowing hoop: brightest near angle `bright`, with an optional pulse that runs round it."""
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes.new, nt.links.new
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Metallic"].default_value, p.inputs["Roughness"].default_value = 1.0, 0.2
    p.inputs["Base Color"].default_value = k.lin(dark or "#8C949C")
    p.inputs["Emission Color"].default_value = k.lin(color)
    tc, sep, at = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeMath")
    at.operation = "ARCTAN2"
    L(tc.outputs["Object"], sep.inputs[0])
    L(sep.outputs["Y"], at.inputs[0])
    L(sep.outputs["X"], at.inputs[1])

    def lobe(offset, sharp, gain, driven=None):
        sub, cos, mul, pw, g = (N("ShaderNodeMath") for _ in range(5))
        sub.operation, sub.inputs[1].default_value = "SUBTRACT", offset
        if driven:
            d = sub.inputs[1].driver_add("default_value").driver
            d.type, d.expression = "SCRIPTED", f"{offset}+frame*{k.TAU * driven / frames}"
        cos.operation = "COSINE"
        mul.operation = "MULTIPLY_ADD"
        mul.inputs[1].default_value = mul.inputs[2].default_value = 0.5
        pw.operation, pw.inputs[1].default_value = "POWER", sharp
        g.operation, g.inputs[1].default_value = "MULTIPLY", gain
        L(at.outputs[0], sub.inputs[0])
        L(sub.outputs[0], cos.inputs[0])
        L(cos.outputs[0], mul.inputs[0])
        L(mul.outputs[0], pw.inputs[0])
        L(pw.outputs[0], g.inputs[0])
        return g.outputs[0]
    add = N("ShaderNodeMath")
    add.inputs[1].default_value = floor * strength
    L(lobe(bright, width, strength), add.inputs[0])
    acc = add.outputs[0]
    if pulse:
        add2 = N("ShaderNodeMath")
        L(acc, add2.inputs[0])
        L(lobe(bright + 2.2, 60, pulse, turns), add2.inputs[1])
        acc = add2.outputs[0]
    L(acc, p.inputs["Emission Strength"])
    return m


def hoop(sc, name, rx, ry, radius, mat, parent, n=220):
    return k.tube(sc, name, [(rx * math.cos(k.TAU * i / n), ry * math.sin(k.TAU * i / n), 0) for i in range(n)], radius, mat, closed=True, parent=parent)


def build_engine(sc, M):
    R = random.Random(84)
    root = k.empty(sc, "engine")
    # bands turn around the axis that points at the camera
    axis = k.empty(sc, "axis", root, rot=(math.radians(90), 0, 0))
    deg = math.radians
    bands = [  # polar from, to, inner r, outer r, repeats, segments per repeat, direction
        (21, 27, .93, .985, 8, 2, 1), (29.5, 38, .93, 1.0, 6, 3, -1), (41, 47, .90, .955, 12, 2, 1),
        (50, 60, .92, 1.03, 5, 4, -1), (63, 69, .92, .985, 9, 2, 1), (72, 84, .95, 1.09, 6, 3, 1),
        (87, 93, .96, 1.05, 10, 2, -1), (96, 110, .92, 1.06, 6, 3, 1), (114, 130, .9, 1.0, 6, 3, -1)]
    mats = [M["dark"], M["steel"], M["black"], M["dark"]]
    for bi, (t0, t1, r0, r1, rep, per, way) in enumerate(bands):
        grp = k.empty(sc, f"band{bi}", axis)
        k.spin(grp, 2, way / rep, FRAMES)
        meshes = [bmesh.new() for _ in mats]
        cuts = sorted(R.uniform(.12, .88) for _ in range(per - 1))
        edges = [0, *cuts, 1]
        for s in range(per):
            if edges[s + 1] - edges[s] < .07:
                continue
            mi, up = R.randrange(len(mats)), R.uniform(-.03, .035)
            split = R.random() < .4
            for q in range(rep):
                step = k.TAU / rep
                a0, a1 = (q + edges[s]) * step + .012, (q + edges[s + 1]) * step - .012
                if split:
                    tm = t0 + (t1 - t0) * .52
                    k.shell_block(meshes[mi], deg(t0), deg(tm - .5), a0, a1, r0, r1 + up, .008)
                    k.shell_block(meshes[(mi + 1) % 4], deg(tm + .5), deg(t1), a0 + .02, a1 - .02, r0, r1 + up - .03, .008)
                else:
                    k.shell_block(meshes[mi], deg(t0), deg(t1), a0, a1, r0, r1 + up, .011)
                    if a1 - a0 > .22:  # raised plate on long segments
                        k.shell_block(meshes[(mi + 2) % 4], deg(t0 + (t1 - t0) * .25), deg(t0 + (t1 - t0) * .75), a0 + .05, a1 - .05, r1 + up - .01, r1 + up + .02, .006)
        for bm, mt in zip(meshes, mats):
            if bm.verts:
                k.obj(sc, f"band{bi}_{mt.name}", bm, mt, parent=grp)
            else:
                bm.free()
    # light escaping between the bands
    for t, r, mt, rad in ((28, .955, "g_strip", .010), (39.5, .95, "o_strip", .011), (48.5, .93, "g_strip", .008), (61.5, .97, "o_strip", .015),
                          (70.5, .985, "o_strip", .018), (85.5, 1.03, "o_strip", .020), (94.5, 1.02, "o_strip", .018), (112, .97, "o_strip", .02)):
        n = 160
        k.tube(sc, "seam", [(r * math.sin(deg(t)) * math.cos(k.TAU * i / n), r * math.sin(deg(t)) * math.sin(k.TAU * i / n), r * math.cos(deg(t))) for i in range(n)],
               rad, M[mt], closed=True, parent=axis)
    k.ball(sc, "core", .885, M["black"], parent=root)
    # small hardware on the core, visible in the gaps
    bm = bmesh.new()
    lights = [bmesh.new(), bmesh.new()]
    for _ in range(420):
        t, a = deg(R.uniform(18, 125)), R.uniform(0, k.TAU)
        d = Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)))
        mt = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        s = Vector((R.uniform(.015, .07), R.uniform(.015, .06), R.uniform(.02, .075)))
        lamp = R.random() < .13
        target = lights[R.random() < .5] if lamp else bm
        if lamp:
            s = Vector((.008, .035, .06))
        bmesh.ops.create_cube(target, size=1, matrix=Matrix.Translation(d * .90) @ mt @ Matrix.Diagonal((*s, 1)))
    k.obj(sc, "hardware", bm, M["steel"], parent=axis)
    k.obj(sc, "lamps_g", lights[0], M["g_lamp"], parent=axis)
    k.obj(sc, "lamps_o", lights[1], M["o_strip"], parent=axis)
    # yoke: heavy outer armour that does not turn
    yoke = bmesh.new()
    trim = bmesh.new()
    for a0, a1, r1, t0, t1 in ((74, 106, 1.25, 80, 100), (112, 128, 1.19, 82, 98), (52, 70, 1.19, 82, 98), (160, 196, 1.27, 79, 101), (202, 216, 1.2, 82, 98),
                               (142, 156, 1.2, 82, 98), (-16, 14, 1.24, 80, 100), (-36, -20, 1.19, 82, 98), (18, 40, 1.17, 83, 97), (238, 302, 1.22, 78, 102)):
        k.shell_block(yoke, deg(t0), deg(t1), deg(a0), deg(a1), 1.10, r1 - .03, .014)
        k.shell_block(trim, deg(t0 + 4), deg(t1 - 4), deg(a0 + 3), deg(a1 - 3), r1 - .05, r1, .012)
    # Blender's azimuth runs the same way as the screen once the axis group is turned to face us
    k.obj(sc, "yoke", yoke, M["dark"], parent=axis)
    k.obj(sc, "yoke_trim", trim, M["steel"], parent=axis)
    # the chip
    chip = k.empty(sc, "chip", root, loc=(0, -.93, .02), rot=(math.radians(90), 0, 0))
    k.slab(sc, "chip_base", .80, .80, .10, .15, M["dark"], .02, parent=chip)
    k.slab(sc, "chip_frame", .70, .70, .10, .13, M["steel"], .025, parent=chip, loc=(0, 0, .05))
    k.slab(sc, "chip_face", .60, .60, .10, .10, M["face"], .012, parent=chip, loc=(0, 0, .075))
    rim = k.rect_tube(sc, "chip_rim", .605, .605, .10, .013, M["green"], parent=chip, loc=(0, 0, .122))
    label = k.text(sc, "AI", "AI", .47, .012, M["green_text"], FONT, parent=chip, loc=(0, 0, .145))
    for lamp, ph in ((rim, 0), (label, .6)):
        k.wave(lamp, "color", 0, .92, .16, FRAMES, ph, 2)
    pins = bmesh.new()
    for side in range(4):
        for i in range(7):
            m = Matrix.Rotation(side * math.pi / 2, 4, "Z") @ Matrix.Translation((-.24 + i * .08, .42, -.01)) @ Matrix.Diagonal((.03, .11, .03, 1))
            bmesh.ops.create_cube(pins, size=1, matrix=m)
    k.obj(sc, "pins", pins, M["steel"], parent=chip)
    # orbits
    tilt = lambda n, x, y, z: k.empty(sc, n, root, rot=[math.radians(v) for v in (x, y, z)])
    g = tilt("green_plane", 15, -11, 0)
    hoop(sc, "green_orbit", 1.78, 1.78, .026, M["g_orbit"], g)
    hoop(sc, "green_track", 1.71, 1.71, .008, M["wire"], g)
    o = tilt("orange_plane", 17, 13, 0)
    hoop(sc, "orange_orbit", 2.02, 1.86, .017, M["o_orbit"], o)
    s = tilt("silver_plane", 62, -47, 0)
    hoop(sc, "silver_orbit", 1.66, 1.12, .012, M["wire2"], s)
    # two agents riding the orbits
    for plane, rad, mt, turns, st in ((g, 1.78, "green", 1, 3.6), (o, 1.94, "amber", -1, 5.6)):
        arm = k.empty(sc, "rider", plane)
        k.spin(arm, 2, turns, FRAMES, st)
        k.box(sc, "rider_body", (.10, .07, .07), M["steel"], .015, parent=arm, loc=(rad, 0, 0))
        k.box(sc, "rider_lamp", (.045, .075, .075), M[mt], .006, parent=arm, loc=(rad, 0, 0))
    return root


def build_ground(sc, M):
    base = k.empty(sc, "pedestal")
    R = random.Random(7)
    k.lathe(sc, "neck", [(0, -1.0), (.30, -1.02), (.30, -1.12), (.20, -1.16), (.20, -1.30), (.26, -1.33), (.26, -1.38), (0, -1.38)], M["dark"], 96, parent=base)
    prof = [(0, -1.34), (.52, -1.34), (.56, -1.37), (.56, -1.43), (.74, -1.45), (.78, -1.48), (.78, -1.54), (1.12, -1.58), (1.17, -1.62), (1.17, -1.69), (1.45, -1.74), (1.48, -1.78), (1.48, -1.88), (0, -1.88)]
    k.lathe(sc, "tiers", prof, M["dark"], 160, parent=base)
    deg = math.radians
    for r0, r1, z0, z1, n, mt in ((.50, .64, -1.42, -1.355, 14, "steel"), (.72, .90, -1.555, -1.465, 12, "dark"), (1.06, 1.30, -1.70, -1.60, 11, "steel"), (1.36, 1.66, -1.88, -1.77, 13, "dark"), (1.72, 2.3, -1.98, -1.90, 9, "deck")):
        bm = bmesh.new()
        for i in range(n):
            w = k.TAU / n
            a0, a1 = i * w + R.uniform(.02, .06), (i + 1) * w - R.uniform(.02, .16)
            top = z1 + R.uniform(-.012, .03)
            m = 8
            vs = [[bm.verts.new((r * math.cos(a0 + (a1 - a0) * u / m), r * math.sin(a0 + (a1 - a0) * u / m), z)) for u in range(m + 1)] for r, z in ((r0, z0), (r0, top), (r1 - .06, top - .01), (r1, z0))]
            for p in range(4):
                q = (p + 1) % 4
                for u in range(m):
                    bm.faces.new((vs[p][u], vs[p][u + 1], vs[q][u + 1], vs[q][u]))
            for u in (0, m):
                bm.faces.new([vs[p][u] for p in range(4)])
        k.obj(sc, "ped_ring", bm, M[mt], parent=base)
    for r, z, w, mt in ((.80, -1.505, .30, "green"), (1.19, -1.655, .46, "green"), (1.50, -1.83, .5, "green")):
        k.tube(sc, "ped_lamp", [(r * math.sin(a / 20 * w), -r * math.cos(a / 20 * w), z) for a in range(-20, 21)], .017, M[mt], parent=base)
    for r, z in ((1.19, -1.655), (1.50, -1.83), (.58, -1.40)):
        k.tube(sc, "ped_lamp_o", [(r * math.sin(.75 + a / 40 * 1.1), -r * math.cos(.75 + a / 40 * 1.1), z) for a in range(41)], .012, M["amber"], parent=base)
    planet(sc, "moon", 9.0, (0.6, 6.5, -11.45), M["moon"])
    planet(sc, "far", 9.5, (11.7, 16, -11.0), M["moon2"])
    planet(sc, "left", 6.0, (-7.4, 12, -9.75), M["moon3"])


def planet(sc, name, r, loc, mat):
    k.ball(sc, name, r, mat, 384, loc=loc)


def rock(name, lit, rim, rim_strength, scale):
    """Cratered ground with a thin glowing atmosphere at the limb."""
    m, nt, p = k._nt(name)
    N, L = nt.nodes.new, nt.links.new
    tc = N("ShaderNodeTexCoord")
    acc = None
    for s, gain in ((scale, 1.0), (scale * 2.3, .55), (scale * 5.5, .3), (scale * 12, .16)):
        v, ramp, mul = N("ShaderNodeTexVoronoi"), N("ShaderNodeValToRGB"), N("ShaderNodeMath")
        v.inputs["Scale"].default_value = s
        L(tc.outputs["Object"], v.inputs["Vector"])
        cr = ramp.color_ramp  # crater: flat floor, raised lip, plain
        cr.interpolation = "B_SPLINE"
        for pos, val in ((.0, .25), (.16, .22), (.27, .95), (.36, .62), (.52, .5)):
            e = cr.elements[0] if pos == 0 else cr.elements[-1] if pos == .52 else cr.elements.new(pos)
            e.position, e.color = pos, (val, val, val, 1)
        L(v.outputs["Distance"], ramp.inputs[0])
        mul.operation, mul.inputs[1].default_value = "MULTIPLY", gain
        L(ramp.outputs[0], mul.inputs[0])
        if acc:
            add = N("ShaderNodeMath")
            L(acc, add.inputs[0])
            L(mul.outputs[0], add.inputs[1])
            acc = add.outputs[0]
        else:
            acc = mul.outputs[0]
    n1, add = N("ShaderNodeTexNoise"), N("ShaderNodeMath")
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value, n1.inputs["Roughness"].default_value = scale * .8, 14, .7
    L(tc.outputs["Object"], n1.inputs["Vector"])
    L(acc, add.inputs[0])
    L(n1.outputs[0], add.inputs[1])
    bump = N("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 1.0, .55 / scale
    L(add.outputs[0], bump.inputs["Height"])
    L(bump.outputs[0], p.inputs["Normal"])
    ramp = N("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = .35, .68
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = k.lin("#14171C"), k.lin(lit)
    L(n1.outputs[0], ramp.inputs[0])
    L(ramp.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = .9
    p.inputs["Specular IOR Level"].default_value = .15
    lw, pw, mu = N("ShaderNodeLayerWeight"), N("ShaderNodeMath"), N("ShaderNodeMath")
    lw.inputs["Blend"].default_value = .5
    pw.operation, pw.inputs[1].default_value = "POWER", 16
    mu.operation, mu.inputs[1].default_value = "MULTIPLY", rim_strength
    L(lw.outputs["Facing"], pw.inputs[0])
    L(pw.outputs[0], mu.inputs[0])
    L(mu.outputs[0], p.inputs["Emission Strength"])
    p.inputs["Emission Color"].default_value = k.lin(rim)
    return m


def build(part="all", hx=HERO_X):
    hx = float(hx)
    sc = k.scene("engine", 15, FRAMES)
    M = {"dark": k.metal("dark", "#3B4049", .2), "steel": k.metal("steel", "#8B94A0", .15), "black": k.metal("black", "#15181D", .26),
         "face": k.metal("face", "#010202", .7, 0, 0, spec=.06), "deck": k.metal("deck", "#07090C", .6, .4), "wire": k.metal("wire", "#7F8A94", .2, 1, 0), "wire2": k.metal("wire2", "#D8DEE6", .16, 1, 0),
         "green": k.emit("green", k.LIME, 3.4), "green_text": k.emit("green_text", "#74F53A", 2.4), "g_lamp": k.emit("g_lamp", k.GREEN, 2.2), "amber": k.emit("amber", k.ORANGE, 9),
         "g_strip": strip("g_strip", k.GREEN, 1.6, (-1, 0, .5), -.1, .95, .02), "o_strip": strip("o_strip", k.ORANGE, 11, (1, -.1, -.3), .12, .95, .008),
         "g_orbit": orbit_mat("g_orbit", "#5BEF2A", 4.2, -1.0, .9, .12, pulse=8, dark="#5C7A50"), "o_orbit": orbit_mat("o_orbit", k.ORANGE, 8, .1, 4, .0, pulse=8, turns=-1),
         "moon": rock("moon", "#4A515C", "#6E97FF", 1.5, 2.3), "moon2": rock("moon2", "#45546E", "#4C86FF", 3.2, 2.0), "moon3": rock("moon3", "#231E1C", "#FF9A5E", .35, 2.2)}
    engine_on = part in ("engine", "all")
    if engine_on:
        build_engine(sc, M)
    build_ground(sc, M)
    # one unit of sphere radius must land on PX_R hero units at the hero centre
    dist, lens, sensor = 11.0, 60.0, 36.0
    scale = HW / PX_R                        # frame width in scene units at the sphere
    lens = sensor * dist / scale
    el = math.radians(3.5)
    k.camera(sc, (0, -dist * math.cos(el), dist * math.sin(el)), (0, 0, 0), lens,
             shift=(-(hx - HW / 2) / HW, (HERO_Y - HH / 2) / HW))
    k.world(sc, [((1, -.35, -.1), k.ORANGE, 3.2, 5), ((.9, .5, .6), k.AMBER, 3.0, 14), ((-1, -.3, .45), "#8FB4FF", 1.6, 6), ((-.2, -.5, 1), "#DDE8FF", 2.4, 10),
                 ((0, -1, .1), "#A8B6C8", .35, 3), ((-.6, .2, -1), k.GREEN, .25, 3)], "#0A0D12", 1.0, strips=.75)
    k.area(sc, (4.6, -3, .6), (0, 0, .1), 2.0, 330, k.ORANGE)
    k.area(sc, (3.5, 3.5, 3.6), (0, 0, .4), 2.0, 420, k.AMBER)
    k.area(sc, (-4.5, -4.5, 3.2), (0, 0, .3), 1.8, 620, "#BFD2FF")
    k.area(sc, (-1.5, -7, .8), (0, 0, .2), 1.4, 380, "#E6ECFF")
    k.area(sc, (-.6, -4.6, 5.5), (0, 0, 0), 1.2, 170, "#FFFFFF")
    k.area(sc, (7, 17, 3.0), (0.9, 5, -3), 4, 1500, "#7FA6FF")
    k.area(sc, (-9, 18, 3), (-7, 9, -4), 4, 1500, "#FF9A66")
    return sc
