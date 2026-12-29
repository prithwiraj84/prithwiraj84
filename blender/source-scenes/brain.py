"""AI Humanizer: a folded glass brain over a light table, swaying as pulses travel through it."""
import math
import os

import bpy
import numpy as np

import kit as k

FRAMES = 48


def build():
    sc = k.scene("brain", 10, FRAMES)
    d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "brain.npz"))
    me = bpy.data.meshes.new("brain")
    me.from_pydata(d["v"].tolist(), [], d["f"].tolist())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    at = me.attributes.new("fold", "FLOAT", "POINT")
    at.data.foreach_set("value", d["g"])
    m = bpy.data.materials.new("cortex")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    out, em, gl, add, mix, clear = (N(n) for n in ("ShaderNodeOutputMaterial", "ShaderNodeEmission", "ShaderNodeBsdfGlossy", "ShaderNodeAddShader", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent"))
    atn, lw, ramp, geo = N("ShaderNodeAttribute"), N("ShaderNodeLayerWeight"), N("ShaderNodeValToRGB"), N("ShaderNodeNewGeometry")
    atn.attribute_name = "fold"
    lw.inputs["Blend"].default_value = .55
    # bright where a fold turns away from us or its wall falls into a groove
    wall = N("ShaderNodeValToRGB")
    wall.color_ramp.interpolation = "B_SPLINE"
    for pos, val in ((0, .9), (.12, .55), (.38, .10), (.7, .10), (1, .30)):
        e = wall.color_ramp.elements[0] if pos == 0 else wall.color_ramp.elements[-1] if pos == 1 else wall.color_ramp.elements.new(pos)
        e.position, e.color = pos, (val, val, val, 1)
    L(atn.outputs["Fac"], wall.inputs[0])
    pw, s1, s2 = N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeMath")
    pw.operation, pw.inputs[1].default_value = "POWER", 2.2
    L(lw.outputs["Facing"], pw.inputs[0])
    s1.operation, s1.inputs[1].default_value = "MULTIPLY_ADD", .85
    L(wall.outputs[0], s1.inputs[0])
    L(pw.outputs[0], s1.inputs[2])
    # a pulse that sweeps from back to front once per loop
    sep, sub, cos, mad, pp, boost = N("ShaderNodeSeparateXYZ"), *(N("ShaderNodeMath") for _ in range(5))
    tc = N("ShaderNodeTexCoord")
    L(tc.outputs["Object"], sep.inputs[0])
    sub.operation, sub.inputs[1].default_value = "MULTIPLY_ADD", 2.4
    L(sep.outputs["Y"], sub.inputs[0])
    dr = sub.inputs[2].driver_add("default_value").driver
    dr.type, dr.expression = "SCRIPTED", f"frame*{k.TAU / FRAMES}"
    cos.operation = "COSINE"
    L(sub.outputs[0], cos.inputs[0])
    mad.operation, mad.inputs[1].default_value, mad.inputs[2].default_value = "MULTIPLY_ADD", .5, .5
    L(cos.outputs[0], mad.inputs[0])
    pp.operation, pp.inputs[1].default_value = "POWER", 6
    L(mad.outputs[0], pp.inputs[0])
    boost.operation, boost.inputs[1].default_value, boost.inputs[2].default_value = "MULTIPLY_ADD", 1.5, 1.0
    L(pp.outputs[0], boost.inputs[0])
    s2.operation = "MULTIPLY"
    L(s1.outputs[0], s2.inputs[0])
    L(boost.outputs[0], s2.inputs[1])
    L(s1.outputs[0], ramp.inputs[0])
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = k.lin("#0B2F9E"), k.lin("#A9E6FF")
    ramp.color_ramp.elements.new(.45).color = k.lin("#2E8CFF")
    L(ramp.outputs[0], em.inputs["Color"])
    g2 = N("ShaderNodeMath")
    g2.operation, g2.inputs[1].default_value = "MULTIPLY", 1.25
    L(s2.outputs[0], g2.inputs[0])
    L(g2.outputs[0], em.inputs["Strength"])
    gl.inputs["Roughness"].default_value, gl.inputs["Color"].default_value = .18, k.lin("#3C6FB5")
    L(em.outputs[0], add.inputs[0])
    L(gl.outputs[0], add.inputs[1])
    mix.inputs[0].default_value = .86
    L(clear.outputs[0], mix.inputs[1])
    L(add.outputs[0], mix.inputs[2])
    L(mix.outputs[0], out.inputs[0])
    me.materials.append(m)
    root = k.empty(sc, "root")
    k.wave(root, "rotation_euler", 2, math.radians(62), math.radians(16), FRAMES)
    ob = bpy.data.objects.new("brain", me)
    k.link(sc, ob, root)
    glow, soft, white = k.emit("glow", "#2E7BFF", 2.2), k.emit("soft", "#4FA8FF", 1.4), k.emit("white", "#9FD4FF", 2.2)
    # cerebellum: thin horizontal leaves
    prof, n = [], 60
    for i in range(n + 1):
        t = math.pi * i / n
        prof.append((max(0, .36 * math.sin(t) * (1 + .05 * math.cos(i * math.pi))) if 0 < i < n else 0, -.22 * math.cos(t)))
    cb = k.lathe(sc, "cerebellum", prof, m, 72, smooth=80, parent=root, loc=(0, .50, -.40), rot=(.35, 0, 0))
    st = k.lathe(sc, "stem", [(0, .3), (.21, .3), (.19, .05), (.13, -.2), (.10, -.62), (0, -.62)], m, 48, parent=root, loc=(0, .20, -.50), rot=(-.16, 0, 0))
    for part, leaf in ((cb, True), (st, False)):
        z = np.empty(len(part.data.vertices) * 3)
        part.data.vertices.foreach_get("co", z)
        at = part.data.attributes.new("fold", "FLOAT", "POINT")
        rad = np.hypot(z[0::3], z[1::3])
        at.data.foreach_set("value", np.where(np.arange(len(rad)) // 72 % 2 == 0, .12, .5) if leaf else np.full(len(rad), .5))
    for i, (r, w, mt) in enumerate(((.42, .012, white), (.78, .010, glow), (1.22, .012, glow), (1.75, .007, soft), (2.3, .006, soft))):
        c = k.tube(sc, "table", [(r * math.cos(k.TAU * j / 160), r * math.sin(k.TAU * j / 160), -1.16) for j in range(160)], w, mt, closed=True)
        k.wave(c, "color", 0, .75, .35, FRAMES, -i * 1.1, 2)
    for j in range(48):
        a, r = j * k.TAU / 48, 1.45 + .16 * (j % 3)
        k.box(sc, "tick", (.10, .012, .006), soft, 0, loc=(r * math.cos(a), r * math.sin(a), -1.16), rot=(0, 0, a))
    k.camera(sc, (0, -10, 2.0), (0, 0, -.24), 50, ortho=3.9)
    k.world(sc, [((-1, -.4, .5), "#6FB0FF", 1.6, 5), ((1, -.4, .6), "#7F9BFF", 1.2, 5)], "#030712", 1)
    k.area(sc, (-4, -5, 4), (0, 0, 0), 2, 240, "#8FC4FF")
    k.area(sc, (3, 4, 3), (0, 0, 0), 2, 360, "#5F8CFF")
    return sc
