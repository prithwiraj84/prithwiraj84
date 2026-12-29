"""Shared studio rig for every 3D object on the profile.

One palette, one set of materials, one light setup, one camera helper, so the five
objects read as a single product family. Uses the data API only (no bpy.ops except
the render call), so it can run in a background process or inside an open session:
each object is built in its own new scene and nothing else in the file is touched.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

GRAPHITE, IVORY = "#171918", "#F4F1E8"
LIME, ORANGE, MINT, GREY = "#C5F75C", "#FF785A", "#83C7B1", "#929991"
TAU = math.tau


def lin(hex_, a=1.0):
    """sRGB hex to the linear RGBA Blender expects."""
    v = [int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return (*[c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in v], a)


# ---------------------------------------------------------------- scene

def new_scene(name):
    """A fresh scene called `name`; replaces only an earlier build of the same name."""
    old = bpy.data.scenes.get(name)
    if old:
        for o in list(old.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        old.name = name + "_old"
    sc = bpy.data.scenes.new(name)
    if old:
        bpy.data.scenes.remove(old)
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"
    for vt in ("Khronos PBR Neutral",):
        try:
            sc.view_settings.view_transform = vt
        except TypeError:
            pass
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


# ---------------------------------------------------------------- materials

def _mat(name):
    old = bpy.data.materials.get(name)
    if old:
        return old, True
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, False


def surface(name, color, metallic=0.0, rough=0.4, coat=0.0, bump=0.0, bump_scale=60.0):
    m, done = _mat("PD_" + name)
    if done:
        return m
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = lin(color)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = rough
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Coat Roughness"].default_value = 0.12
    if bump:
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = bump_scale
        b = nt.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = bump
        b.inputs["Distance"].default_value = 0.01
        nt.links.new(tex.outputs[0], b.inputs["Height"])
        nt.links.new(b.outputs[0], p.inputs["Normal"])
    return m


def light_mat(name, color, gain=1.0):
    """Emission scaled by the object's own colour (red channel), so every lamp can be
    animated separately while sharing one material."""
    m, done = _mat("PD_" + name)
    if done:
        return m
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    c = lin(color)
    p.inputs["Base Color"].default_value = (c[0] * 0.18, c[1] * 0.18, c[2] * 0.18, 1)
    p.inputs["Roughness"].default_value = 0.35
    p.inputs["Emission Color"].default_value = c
    info = nt.nodes.new("ShaderNodeObjectInfo")
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = gain
    nt.links.new(info.outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs[0], mul.inputs[0])
    nt.links.new(mul.outputs[0], p.inputs["Emission Strength"])
    return m


def glass(name="glass", tint="#FFFFFF", strength=0.34):
    """Clear shell: transparent face-on, reflective at grazing angles. Keeps film alpha."""
    m, done = _mat("PD_" + name)
    if done:
        return m
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    clear = nt.nodes.new("ShaderNodeBsdfTransparent")
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Roughness"].default_value = 0.06
    gloss.inputs["Color"].default_value = lin(tint)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.22
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = strength
    nt.links.new(lw.outputs["Fresnel"], mul.inputs[0])
    nt.links.new(mul.outputs[0], mix.inputs[0])
    nt.links.new(clear.outputs[0], mix.inputs[1])
    nt.links.new(gloss.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.surface_render_method = "BLENDED"
    return m


def palette():
    return {
        "dark": surface("metal_dark", "#8B918D", 1.0, 0.36),
        "black": surface("metal_black", "#4C514E", 0.9, 0.44),
        "steel": surface("metal_steel", "#DEDFD9", 1.0, 0.26),
        "ivory": surface("ceramic_ivory", IVORY, 0.0, 0.38, coat=0.35),
        "mint": surface("anodised_mint", "#A6D6C6", 0.12, 0.42, coat=0.25),
        "rubber": surface("rubber", "#141615", 0.0, 0.7),
        "lime_solid": surface("lacquer_lime", LIME, 0.0, 0.35, coat=0.4),
        "lime": light_mat("lamp_lime", LIME, 1.0),
        "orange": light_mat("lamp_orange", ORANGE, 1.0),
        "glass": glass(),
    }


# ---------------------------------------------------------------- geometry

def _finish(me, angle=32):
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(angle))
    me.update()
    return me


def mesh_object(sc, name, bm, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), angle=32):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    _finish(me, angle)
    if mat:
        me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    ob.location, ob.rotation_euler = loc, rot
    return link(sc, ob, parent)


def instance(sc, src, name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    ob = bpy.data.objects.new(name, src.data)
    ob.location, ob.rotation_euler, ob.scale = loc, rot, scale
    ob.color = src.color
    return link(sc, ob, parent)


def lathe_bm(profile, seg=128, closed=False):
    """Revolve (radius, z) points around Z."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r < 1e-6:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(TAU * i / seg), r * math.sin(TAU * i / seg), z))
                          for i in range(seg)])
    pairs = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
    for a, b in pairs:
        for i in range(seg):
            j = (i + 1) % seg
            quad = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]
            uniq = list(dict.fromkeys(quad))
            if len(uniq) > 2:
                bm.faces.new(uniq)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def lathe(sc, name, profile, mat, seg=128, closed=False, **kw):
    return mesh_object(sc, name, lathe_bm(profile, seg, closed), mat, **kw)


def ring(sc, name, r, width, height, mat, chamfer=0.012, seg=192, **kw):
    """A flat machined track with chamfered edges."""
    a, b, h, c = r - width / 2, r + width / 2, height / 2, chamfer
    prof = [(a + c, -h), (b - c, -h), (b, -h + c), (b, h - c), (b - c, h), (a + c, h), (a, h - c), (a, -h + c)]
    return lathe(sc, name, prof, mat, seg, closed=True, **kw)


def cylinder(sc, name, r, h, mat, chamfer=0.01, seg=48, **kw):
    c = min(chamfer, r * 0.4, h * 0.4)
    prof = [(0, -h / 2), (r - c, -h / 2), (r, -h / 2 + c), (r, h / 2 - c), (r - c, h / 2), (0, h / 2)]
    return lathe(sc, name, prof, mat, seg, **kw)


def sphere(sc, name, r, mat, seg=64, **kw):
    n = seg // 2
    prof = [(r * math.sin(math.pi * i / n) if 0 < i < n else 0, -r * math.cos(math.pi * i / n)) for i in range(n + 1)]
    return lathe(sc, name, prof, mat, seg, angle=80, **kw)


def box_bm(size, bevel=0.03, segments=3):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel, min(size) * 0.45), segments=segments,
                        profile=0.5, affect="EDGES", clamp_overlap=True)
    return bm


def box(sc, name, size, mat, bevel=0.03, segments=3, **kw):
    return mesh_object(sc, name, box_bm(size, bevel, segments), mat, angle=40, **kw)


def tube(sc, name, points, r, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True, cyclic=False):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = "3D", r, 4, 16
    sp = cu.splines.new("NURBS" if smooth else "POLY")
    sp.points.add(len(points) - 1)
    for p, co in zip(sp.points, points):
        p.co = (*co, 1)
    sp.use_cyclic_u = cyclic
    if smooth:
        sp.order_u, sp.use_endpoint_u = 3, not cyclic
    cu.materials.append(mat)
    cu.use_fill_caps = True
    ob = bpy.data.objects.new(name, cu)
    ob.location, ob.rotation_euler = loc, rot
    return link(sc, ob, parent)


def text(sc, name, body, font_path, size, extrude, mat, bevel=0.0, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), align="CENTER"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.size, cu.extrude, cu.bevel_depth = body, size, extrude, bevel
    if font_path:
        face = bpy.data.fonts.get("PD_font")
        if not face:  # packed, with a neutral path, so the saved .blend is self-contained
            face = bpy.data.fonts.load(font_path)
            face.name = "PD_font"
            face.pack()
            face.filepath = "//Sora-Bold.ttf"
        cu.font = face
    cu.align_x, cu.align_y = align, "CENTER"
    cu.materials.append(mat)
    ob = bpy.data.objects.new(name, cu)
    ob.location, ob.rotation_euler = loc, rot
    return link(sc, ob, parent)


# ---------------------------------------------------------------- studio

def _look_at(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat("-Z", "Y").to_euler()


def area(sc, name, loc, target, size, power, color="#FFFFFF"):
    li = bpy.data.lights.new(name, "AREA")
    li.shape, li.size, li.size_y = "RECTANGLE", size[0], size[1]
    li.energy, li.color = power, lin(color)[:3]
    ob = bpy.data.objects.new(name, li)
    ob.location = loc
    _look_at(ob, target)
    return link(sc, ob)


def studio(sc, scale=1.0, target=(0, 0, 0), power=1.0):
    """Softbox key from upper left, long rim strip behind, low fill, plus a banded world
    so polished metal has something to reflect."""
    s = scale
    t = Vector(target)
    k = power * s * s
    area(sc, "PD_key", t + Vector((-4.5 * s, -4.0 * s, 6.0 * s)), t, (3.2 * s, 3.2 * s), 620 * k, "#FFF6E8")
    area(sc, "PD_rim", t + Vector((4.2 * s, 5.0 * s, 3.4 * s)), t, (1.0 * s, 5.0 * s), 760 * k, "#EAF6F0")
    area(sc, "PD_edge", t + Vector((-6.0 * s, 3.5 * s, 0.6 * s)), t, (0.8 * s, 4.0 * s), 320 * k, "#FFFFFF")
    area(sc, "PD_fill", t + Vector((3.5 * s, -6.5 * s, 1.0 * s)), t, (4.0 * s, 2.0 * s), 150 * k, "#F3F1EA")
    w = bpy.data.worlds.get("PD_world")
    if not w:
        w = bpy.data.worlds.new("PD_world")
        w.use_nodes = True
        nt = w.node_tree
        bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
        co = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        mp = nt.nodes.new("ShaderNodeMapRange")
        mp.inputs["From Min"].default_value = -1
        nt.links.new(co.outputs["Generated"], sep.inputs[0])
        nt.links.new(sep.outputs["Z"], mp.inputs[0])
        nt.links.new(mp.outputs[0], ramp.inputs[0])
        nt.links.new(ramp.outputs[0], bg.inputs[0])
        el = ramp.color_ramp.elements
        stops = [(0.0, 0.10), (0.42, 0.14), (0.5, 0.75), (0.57, 0.22), (0.72, 0.30), (0.82, 1.30), (1.0, 0.80)]
        while len(el) < len(stops):
            el.new(0.5)
        for e, (pos, v) in zip(el, stops):
            e.position, e.color = pos, (v, v, v * 0.97, 1)
        bg.inputs[1].default_value = 0.75
    sc.world = w


def camera(sc, loc, target, lens=70, shift=(0, 0)):
    cam = bpy.data.cameras.new("PD_cam")
    cam.lens, cam.shift_x, cam.shift_y = lens, *shift
    ob = bpy.data.objects.new("PD_cam", cam)
    ob.location = loc
    _look_at(ob, target)
    link(sc, ob)
    sc.camera = ob
    return ob


def configure(sc, w, h, samples=64, engine="BLENDER_EEVEE"):
    r = sc.render
    r.engine = engine
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGBA"
    r.image_settings.compression = 15
    if engine == "CYCLES":
        sc.cycles.samples, sc.cycles.use_denoising = samples, True
        sc.cycles.use_adaptive_sampling = True
        sc.cycles.max_bounces = 8
        sc.cycles.device = "GPU"
    else:
        e = sc.eevee
        e.taa_render_samples = samples
        e.use_raytracing = True
        e.use_shadows = True
        e.shadow_ray_count, e.shadow_step_count = 2, 8


def enable_gpu():
    """Session-only: turns on OptiX/CUDA for Cycles in this process, saves nothing."""
    p = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            p.compute_device_type = kind
            p.get_devices()
            for d in p.devices:
                d.use = d.type == kind
            if any(d.use for d in p.devices):
                return kind
        except TypeError:
            continue
    return "CPU"


def render(sc, path, frame=None):
    if frame is not None:
        sc.frame_set(frame)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True, scene=sc.name)


def shadow_pass(sc, path, floor_z, w, h, samples=32, ob_filter=None):
    """Two renders of a plain white floor, with and without the object's shadow. Their
    ratio is a clean multiply layer that sits on any plate colour."""
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=60)
    floor = mesh_object(sc, "PD_floor", bm, surface("floor", "#BFBFBF", 0, 1.0), loc=(0, 0, floor_z))
    objs = [o for o in sc.objects if o.type in {"MESH", "CURVE", "FONT"} and o is not floor]
    if ob_filter:
        objs = [o for o in objs if ob_filter(o)]
    for o in objs:
        o.visible_camera = False
    configure(sc, w, h, samples, sc.render.engine)
    render(sc, path + "_shadow.png")
    for o in objs:
        o.hide_render = True
    render(sc, path + "_floor.png")
    for o in objs:
        o.hide_render, o.visible_camera = False, True
    bpy.data.objects.remove(floor, do_unlink=True)


def save_scene(sc, path):
    """Write only this scene and what it uses to its own .blend file."""
    bpy.data.libraries.write(path, {sc}, compress=True)
