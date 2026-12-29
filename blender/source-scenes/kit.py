"""Shared studio for every 3D object on the profile: palette, materials, geometry, light, render.

Data API only, so a build never depends on selection or mode. Renders linear EXR with a
transparent film; bloom and tone mapping happen later in scripts/grade.py.
"""
import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

TAU = math.tau
LIME, GREEN, ORANGE, AMBER = "#6BF02C", "#3FEE3A", "#FF7A2E", "#FFB45A"
BLUE, CYAN, WHITE = "#2F6BFF", "#59C8FF", "#FFFFFF"


def lin(h, a=1.0):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return (*[c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in v], a)


# ---------------------------------------------------------------- scene and render

def scene(name, fps=15, frames=1):
    sc = bpy.data.scenes.new(name)
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"
    sc.frame_start, sc.frame_end, sc.render.fps = 0, frames - 1, fps
    bpy.context.window.scene = sc
    return sc


def link(sc, ob, parent=None):
    sc.collection.objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


def empty(sc, name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    ob = bpy.data.objects.new(name, None)
    ob.location, ob.rotation_euler = loc, rot
    return link(sc, ob, parent)


def camera(sc, loc, target, lens=50, shift=(0, 0), ortho=None):
    cd = bpy.data.cameras.new("cam")
    cd.lens, cd.shift_x, cd.shift_y, cd.clip_end = lens, shift[0], shift[1], 500
    if ortho:
        cd.type, cd.ortho_scale = "ORTHO", ortho
    ob = bpy.data.objects.new("cam", cd)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    link(sc, ob)
    sc.camera = ob
    return ob


def area(sc, loc, target, size, power, color=WHITE, size_y=None):
    ld = bpy.data.lights.new("area", "AREA")
    ld.energy, ld.color, ld.size = power, lin(color)[:3], size
    if size_y:
        ld.shape, ld.size_y = "RECTANGLE", size_y
    ob = bpy.data.objects.new("area", ld)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    ob.visible_camera = False
    return link(sc, ob)


def world(sc, lobes, base="#05070A", base_strength=1.0, strips=0.0):
    """Light for the metal to reflect: soft lobes (direction, colour, strength, sharpness)."""
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    out, bg = N("ShaderNodeOutputWorld"), N("ShaderNodeBackground")
    L(bg.outputs[0], out.inputs[0])
    tc = N("ShaderNodeTexCoord")
    total = N("ShaderNodeRGB")
    c = lin(base)
    total.outputs[0].default_value = (c[0] * base_strength, c[1] * base_strength, c[2] * base_strength, 1)
    acc = total.outputs[0]
    for d, color, strength, sharp in lobes:
        dot = N("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        dot.inputs[1].default_value = Vector(d).normalized()
        L(tc.outputs["Generated"], dot.inputs[0])
        cl = N("ShaderNodeClamp")
        L(dot.outputs["Value"], cl.inputs[0])
        pw = N("ShaderNodeMath")
        pw.operation = "POWER"
        pw.inputs[1].default_value = sharp
        L(cl.outputs[0], pw.inputs[0])
        val = pw.outputs[0]
        if strips:
            wave = N("ShaderNodeTexWave")
            wave.inputs["Scale"].default_value = 2.2
            wave.inputs["Distortion"].default_value = 3.0
            L(tc.outputs["Generated"], wave.inputs["Vector"])
            mr = N("ShaderNodeMapRange")
            mr.inputs["To Min"].default_value = 1 - strips
            L(wave.outputs["Fac"], mr.inputs["Value"])
            m = N("ShaderNodeMath")
            m.operation = "MULTIPLY"
            L(val, m.inputs[0])
            L(mr.outputs[0], m.inputs[1])
            val = m.outputs[0]
        sc_ = N("ShaderNodeVectorMath")
        sc_.operation = "SCALE"
        col = lin(color)
        sc_.inputs[0].default_value = [x * strength for x in col[:3]]
        L(val, sc_.inputs["Scale"])
        add = N("ShaderNodeVectorMath")
        L(acc, add.inputs[0])
        L(sc_.outputs[0], add.inputs[1])
        acc = add.outputs[0]
    L(acc, bg.inputs["Color"])
    return w


def configure(sc, w, h, samples=64, engine="CYCLES", border=None, cache=True):
    r = sc.render
    r.engine = engine
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.image_settings.file_format = "OPEN_EXR"
    r.image_settings.color_mode, r.image_settings.color_depth = "RGBA", "16"
    r.image_settings.exr_codec = "ZIP"
    if border:  # x0, y0, x1, y1 as fractions from the top left
        r.use_border = r.use_crop_to_border = True
        r.border_min_x, r.border_max_x = border[0], border[2]
        r.border_min_y, r.border_max_y = 1 - border[3], 1 - border[1]
    if engine == "CYCLES":
        cy = sc.cycles
        cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = samples, True, 0.02
        cy.use_denoising, cy.max_bounces, cy.transparent_max_bounces = True, 7, 12
        cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces = 2, 4, 4
        cy.sample_clamp_indirect, cy.caustics_reflective, cy.caustics_refractive = 6, False, False
        r.use_persistent_data = cache  # faster, but blind to lamps keyed through object colour
        p = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("OPTIX", "CUDA"):
            try:
                p.compute_device_type = kind
                p.get_devices()
                for d in p.devices:
                    d.use = d.type == kind
                if any(d.use for d in p.devices):
                    cy.device = "GPU"
                    cy.denoiser = "OPTIX" if kind == "OPTIX" else "OPENIMAGEDENOISE"
                    break
            except Exception:
                continue
    else:
        sc.eevee.taa_render_samples = samples


# ---------------------------------------------------------------- materials

def _nt(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree, next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def metal(name, color, rough=0.3, metallic=1.0, grain=0.25, coat=0.0, spec=0.5):
    m, nt, p = _nt(name)
    p.inputs["Specular IOR Level"].default_value = spec
    p.inputs["Base Color"].default_value = lin(color)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Roughness"].default_value = rough
    if grain:
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = 9
        tex.inputs["Detail"].default_value = 6
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = max(0.03, rough * (1 - grain))
        mr.inputs["To Max"].default_value = rough * (1 + grain * 1.6)
        nt.links.new(tex.outputs[0], mr.inputs["Value"])
        nt.links.new(mr.outputs[0], p.inputs["Roughness"])
    return m


def emit(name, color, strength):
    """Lamp. Strength follows the object's colour (red channel) so lamps can be keyed one by one."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, em, info = (nt.nodes.new(n) for n in ("ShaderNodeOutputMaterial", "ShaderNodeEmission", "ShaderNodeObjectInfo"))
    sep, mul = nt.nodes.new("ShaderNodeSeparateColor"), nt.nodes.new("ShaderNodeMath")
    em.inputs["Color"].default_value = lin(color)
    mul.operation, mul.inputs[1].default_value = "MULTIPLY", strength
    nt.links.new(info.outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs[0], mul.inputs[0])
    nt.links.new(mul.outputs[0], em.inputs["Strength"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def glass(name, tint=WHITE, strength=0.5, blend=0.25, base=0.03, glow=None, glow_strength=0.0, falloff=2.6):
    """Clear face on, reflective at the edge, optionally glowing at the rim. Keeps film alpha."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    out, mix, clear, gloss, lw = (N(n) for n in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader",
                                  "ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeLayerWeight"))
    gloss.inputs["Roughness"].default_value = 0.08
    gloss.inputs["Color"].default_value = lin(tint)
    lw.inputs["Blend"].default_value = blend
    mr = N("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = base, strength
    L(lw.outputs["Facing"], mr.inputs["Value"])
    L(mr.outputs[0], mix.inputs[0])
    L(clear.outputs[0], mix.inputs[1])
    L(gloss.outputs[0], mix.inputs[2])
    res = mix.outputs[0]
    if glow:
        em, add, pw, mu = N("ShaderNodeEmission"), N("ShaderNodeAddShader"), N("ShaderNodeMath"), N("ShaderNodeMath")
        em.inputs["Color"].default_value = lin(glow)
        pw.operation, pw.inputs[1].default_value = "POWER", falloff
        mu.operation, mu.inputs[1].default_value = "MULTIPLY", glow_strength
        L(lw.outputs["Facing"], pw.inputs[0])
        L(pw.outputs[0], mu.inputs[0])
        L(mu.outputs[0], em.inputs["Strength"])
        L(res, add.inputs[0])
        L(em.outputs[0], add.inputs[1])
        res = add.outputs[0]
    L(res, out.inputs["Surface"])
    return m


# ---------------------------------------------------------------- geometry

def obj(sc, name, bm, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=32):
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(smooth))
    if mat:
        me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    ob.location, ob.rotation_euler = loc, rot
    return link(sc, ob, parent)


def _bevel(bm, width, seg=2, angle=40):
    if width <= 0:
        return
    es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(angle)]
    bmesh.ops.bevel(bm, geom=es, offset=width, segments=seg, affect="EDGES", profile=0.6, clamp_overlap=True)


def box(sc, name, size, mat, bevel=0.01, seg=2, **kw):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    _bevel(bm, bevel, seg)
    return obj(sc, name, bm, mat, **kw)


def rrect(w, h, r, n=10):
    pts = []
    for cx, cy, a in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        pts += [(cx + r * math.cos(math.radians(a + 90 * i / n)), cy + r * math.sin(math.radians(a + 90 * i / n))) for i in range(n + 1)]
    return pts


def slab(sc, name, w, d, h, r, mat, bevel=0.02, **kw):
    """Rounded square plate lying in XY."""
    bm = bmesh.new()
    pts = rrect(w, d, r)
    lo = [bm.verts.new((x, y, -h / 2)) for x, y in pts]
    hi = [bm.verts.new((x, y, h / 2)) for x, y in pts]
    bm.faces.new(lo[::-1])
    bm.faces.new(hi)
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    _bevel(bm, bevel, 3, 60)
    return obj(sc, name, bm, mat, **kw)


def tube(sc, name, pts, radius, mat, closed=False, res=6, **kw):
    """Round wire through points."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", radius, res
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (*q, 1)
    sp.use_cyclic_u = closed
    if mat:
        cu.materials.append(mat)
    ob = bpy.data.objects.new(name, cu)
    ob.location, ob.rotation_euler = kw.get("loc", (0, 0, 0)), kw.get("rot", (0, 0, 0))
    return link(sc, ob, kw.get("parent"))


def rect_tube(sc, name, w, d, r, radius, mat, **kw):
    return tube(sc, name, [(x, y, 0) for x, y in rrect(w, d, r)], radius, mat, closed=True, **kw)


def lathe(sc, name, profile, mat, seg=128, closed=False, smooth=32, **kw):
    """Revolve (radius, z) points around Z."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        rings.append([bm.verts.new((0, 0, z))] if r < 1e-6 else
                     [bm.verts.new((r * math.cos(TAU * i / seg), r * math.sin(TAU * i / seg), z)) for i in range(seg)])
    for a, b in list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else []):
        for i in range(seg):
            j = (i + 1) % seg
            q = list(dict.fromkeys([a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]))
            if len(q) > 2:
                bm.faces.new(q)
    return obj(sc, name, bm, mat, smooth=smooth, **kw)


def cyl(sc, name, r, h, mat, chamfer=0.01, seg=48, **kw):
    c = min(chamfer, r * 0.4, h * 0.4)
    return lathe(sc, name, [(0, -h / 2), (r - c, -h / 2), (r, -h / 2 + c), (r, h / 2 - c), (r - c, h / 2), (0, h / 2)], mat, seg, **kw)


def ball(sc, name, r, mat, seg=96, **kw):
    n = seg // 2
    return lathe(sc, name, [(r * math.sin(math.pi * i / n) if 0 < i < n else 0, -r * math.cos(math.pi * i / n)) for i in range(n + 1)], mat, seg, smooth=80, **kw)


def shell_block(bm, t0, t1, a0, a1, r0, r1, bevel=0.012):
    """One armour segment: polar angle t from +Z, azimuth a, radius r. Adds to bm."""
    nu, nv = max(1, round((a1 - a0) / math.radians(5))), max(1, round((t1 - t0) / math.radians(6)))
    tmp = bmesh.new()

    def pt(t, a, r):
        return tmp.verts.new((r * math.sin(t) * math.cos(a), r * math.sin(t) * math.sin(a), r * math.cos(t)))
    g = [[[pt(t0 + (t1 - t0) * v / nv, a0 + (a1 - a0) * u / nu, r) for u in range(nu + 1)] for v in range(nv + 1)] for r in (r0, r1)]
    for v in range(nv):
        for u in range(nu):
            for k in (0, 1):
                tmp.faces.new((g[k][v][u], g[k][v][u + 1], g[k][v + 1][u + 1], g[k][v + 1][u]))
    for u in range(nu):
        for v in (0, nv):
            tmp.faces.new((g[0][v][u], g[0][v][u + 1], g[1][v][u + 1], g[1][v][u]))
    for v in range(nv):
        for u in (0, nu):
            tmp.faces.new((g[0][v][u], g[0][v + 1][u], g[1][v + 1][u], g[1][v][u]))
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    _bevel(tmp, bevel, 1, 50)
    me = bpy.data.meshes.new("tmp")
    tmp.to_mesh(me)
    tmp.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def text(sc, name, body, size, depth, mat, font=None, **kw):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = body, size, depth, "CENTER", "CENTER"
    cu.bevel_depth = depth * 0.2
    if font:
        cu.font = bpy.data.fonts.load(font)
    cu.materials.append(mat)
    ob = bpy.data.objects.new(name, cu)
    ob.location, ob.rotation_euler = kw.get("loc", (0, 0, 0)), kw.get("rot", (0, 0, 0))
    return link(sc, ob, kw.get("parent"))


def spin(ob, axis, turns, frames, start=0.0):
    """Linear rotation that closes exactly after `frames` frames."""
    ob.rotation_mode = "XYZ"
    ob.rotation_euler[axis] = start
    d = ob.driver_add("rotation_euler", axis).driver
    d.type = "SCRIPTED"
    d.expression = f"{start}+frame*{TAU * turns / frames}"


def wave(ob, path, index, base, amp, frames, phase=0.0, cycles=1):
    """Sine motion that closes exactly after `frames` frames."""
    fc = ob.driver_add(path, index) if index is not None else ob.driver_add(path)
    fc.driver.type = "SCRIPTED"
    fc.driver.expression = f"{base}+{amp}*sin(frame*{TAU * cycles / frames}+{phase})"
