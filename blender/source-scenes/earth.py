"""Multi-Temporal LULC: the Earth, half risen. One full turn in FRAMES. Imagery: NASA Blue Marble."""
import math
import os

import bpy

import kit as k

FRAMES = 80


def tex_ball(sc, name, r, img, build_mat, **kw):
    ob = k.ball(sc, name, r, None, 160, **kw)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes.new, nt.links.new
    tc, sep, at, ac, u, v, comb, im = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeCombineXYZ"), N("ShaderNodeTexImage")
    im.image = bpy.data.images.load(img)
    norm = N("ShaderNodeVectorMath")
    norm.operation = "NORMALIZE"
    L(tc.outputs["Object"], norm.inputs[0])
    L(norm.outputs[0], sep.inputs[0])
    at.operation = "ARCTAN2"
    L(sep.outputs["Y"], at.inputs[0])
    L(sep.outputs["X"], at.inputs[1])
    u.operation, u.inputs[1].default_value, u.inputs[2].default_value = "MULTIPLY_ADD", 1 / k.TAU, .5
    L(at.outputs[0], u.inputs[0])
    ac.operation = "ARCSINE"
    L(sep.outputs["Z"], ac.inputs[0])
    v.operation, v.inputs[1].default_value, v.inputs[2].default_value = "MULTIPLY_ADD", 1 / math.pi, .5
    L(ac.outputs[0], v.inputs[0])
    L(u.outputs[0], comb.inputs[0])
    L(v.outputs[0], comb.inputs[1])
    L(comb.outputs[0], im.inputs[0])
    build_mat(nt, im)
    ob.data.materials.append(m)
    return ob


def build():
    sc = k.scene("earth", 10, FRAMES)
    T = os.environ["PD_TEX"]

    def land(nt, im):
        N, L = nt.nodes.new, nt.links.new
        p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        hs = N("ShaderNodeHueSaturation")
        hs.inputs["Saturation"].default_value, hs.inputs["Value"].default_value = 1.25, 1.9
        L(im.outputs["Color"], hs.inputs["Color"])
        L(hs.outputs[0], p.inputs["Base Color"])
        sep, lt, mr = N("ShaderNodeSeparateColor"), N("ShaderNodeMath"), N("ShaderNodeMapRange")
        L(im.outputs["Color"], sep.inputs[0])
        lt.operation = "SUBTRACT"
        L(sep.outputs[2], lt.inputs[0])
        L(sep.outputs[0], lt.inputs[1])
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0, .04
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = .75, .28
        L(lt.outputs[0], mr.inputs["Value"])
        L(mr.outputs[0], p.inputs["Roughness"])
        b = N("ShaderNodeBump")
        b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = .5, .02
        L(im.outputs["Color"], b.inputs["Height"])
        L(b.outputs[0], p.inputs["Normal"])

    def cloud(nt, im):
        N, L = nt.nodes.new, nt.links.new
        p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (1, 1, 1, 1), 1
        mu = N("ShaderNodeMath")
        mu.operation, mu.inputs[1].default_value = "MULTIPLY", .75
        L(im.outputs["Alpha"], mu.inputs[0])
        L(mu.outputs[0], p.inputs["Alpha"])
    tilt = k.empty(sc, "tilt", rot=(math.radians(20), math.radians(12), 0))
    e = tex_ball(sc, "earth", 1.0, os.path.join(T, "bm2048.jpg"), land, parent=tilt)
    k.spin(e, 2, 1, FRAMES, math.radians(8))
    c = tex_ball(sc, "clouds", 1.012, os.path.join(T, "earth_clouds_1024.png"), cloud, parent=tilt)
    k.spin(c, 2, 1, FRAMES, 1.1)
    k.ball(sc, "air", 1.035, k.glass("air", "#5FA8FF", 0, .4, 0, "#4F9BFF", 1.7), 160)
    k.camera(sc, (0, -10, 0), (0, 0, .31), 50, ortho=3.05)
    k.world(sc, [((0, -1, 0), "#7F9FD0", .12, 1)], "#060A12", 1)
    k.area(sc, (-3.5, -6, 5), (0, 0, 0), 1.0, 1300, "#FFF4E4")
    k.area(sc, (4, 2, 2), (0, 0, 0), 1.5, 260, "#4F8BFF")
    return sc
