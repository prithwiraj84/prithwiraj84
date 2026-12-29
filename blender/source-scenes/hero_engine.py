"""Hero: the orchestration engine.

Built from Omnivra's real numbers: 10 department modules on the inner track, 23 agent
nodes on the outer orbit, and one fixed gate that every module has to pass through.

Seamless loop: each ring turns by exactly one symmetry step (360/10 and 360/23 degrees),
and every lamp is a function of world angle and loop time, so frame N equals frame 0.
"""
import math

import rig
from rig import TAU

NAME = "PD_Hero"
FRAMES = 80
DEPTS, AGENTS = 10, 23
R_TRACK, R_FRAME, R_ORBIT = 2.05, 2.52, 3.02
GATE = math.radians(-52)


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def build():
    sc = rig.new_scene(NAME)
    m = rig.palette()
    root = rig.empty(sc, "root", rot=(math.radians(9), math.radians(-13), 0))

    # --- core -----------------------------------------------------------------
    core = rig.empty(sc, "core", root)
    half = [(0.0, 1.02), (0.17, 1.02), (0.20, 0.99), (0.20, 0.88), (0.34, 0.87), (0.38, 0.83), (0.38, 0.74),
            (0.54, 0.70), (0.61, 0.63), (0.61, 0.55), (0.55, 0.53), (0.55, 0.46), (0.74, 0.43), (0.81, 0.36),
            (0.81, 0.12), (0.72, 0.09)]
    rig.lathe(sc, "core_upper", half, m["dark"], 160, parent=core)
    rig.lathe(sc, "core_lower", [(r, -z) for r, z in half], m["dark"], 160, parent=core)
    slit = rig.cylinder(sc, "core_slit", 0.735, 0.17, m["lime"], 0.004, 128, parent=core)
    fin = rig.box(sc, "fin", (0.05, 0.028, 0.2), m["steel"], 0.008, 2, parent=core)
    fin.hide_render = fin.hide_viewport = True
    for s in (1, -1):
        for i in range(50):
            a = TAU * i / 50
            rig.instance(sc, fin, "fin", core, (0.815 * math.cos(a), 0.815 * math.sin(a), s * 0.24), (0, 0, a))
        for i in range(10):
            a = TAU * (i + 0.5) / 10
            rig.cylinder(sc, "bolt", 0.026, 0.05, m["steel"], 0.006, 6, parent=core,
                         loc=(0.47 * math.cos(a), 0.47 * math.sin(a), s * 0.725))
    bar = rig.box(sc, "slit_bar", (0.035, 0.022, 0.19), m["dark"], 0.006, 2, parent=core)
    bar.hide_render = bar.hide_viewport = True
    for i in range(60):
        a = TAU * i / 60
        rig.instance(sc, bar, "slit_bar", core, (0.752 * math.cos(a), 0.752 * math.sin(a), 0), (0, 0, a))
    rig.ring(sc, "core_collar", 0.585, 0.02, 0.05, m["lime_solid"], 0.004, parent=core, loc=(0, 0, 0.59))
    rig.sphere(sc, "shell", 1.24, m["glass"], 96, parent=root)
    for z in (0.62, -0.62):
        rig.ring(sc, "shell_band", math.sqrt(1.24 ** 2 - z ** 2) + 0.005, 0.03, 0.03, m["steel"], 0.006, parent=root, loc=(0, 0, z))

    # --- fixed gimbal frame and approval gate -----------------------------------
    rig.ring(sc, "frame", R_FRAME, 0.075, 0.13, m["mint"], 0.014, 224, parent=root,
             rot=(math.pi / 2, 0, GATE))
    for s in (1, -1):
        rig.cylinder(sc, "axle", 0.045, 1.42, m["steel"], 0.01, parent=root, loc=(0, 0, s * 1.75))
        rig.cylinder(sc, "axle_cap", 0.13, 0.16, m["dark"], 0.02, parent=root, loc=(0, 0, s * 2.52))
        rig.cylinder(sc, "axle_nut", 0.085, 0.10, m["steel"], 0.01, 6, parent=root, loc=(0, 0, s * 2.40))
    gate = rig.empty(sc, "gate", root, rot=(0, 0, GATE))
    gate_lamps = []
    for s in (1, -1):
        rig.box(sc, "gate_arm", (0.62, 0.26, 0.09), m["black"], 0.02, parent=gate, loc=(2.17, 0, s * 0.33))
        lamp = rig.box(sc, "gate_lamp", (0.44, 0.07, 0.03), m["orange"], 0.01, parent=gate, loc=(2.09, 0, s * 0.276))
        gate_lamps.append(lamp)
        lamp2 = rig.box(sc, "gate_tab", (0.40, 0.03, 0.05), m["orange"], 0.008, parent=gate, loc=(2.10, -0.135, s * 0.33))
        gate_lamps.append(lamp2)
    rig.box(sc, "gate_back", (0.10, 0.30, 0.76), m["black"], 0.02, parent=gate, loc=(2.50, 0, 0))

    # --- inner track: 10 department modules --------------------------------------
    track = rig.empty(sc, "track", root)
    rig.ring(sc, "track_ring", R_TRACK, 0.13, 0.05, m["steel"], 0.01, 220, parent=track)
    rig.ring(sc, "track_groove", R_TRACK, 0.03, 0.056, m["black"], 0.004, 220, parent=track)
    modules, beads = [], []
    for i in range(DEPTS):
        a = TAU * i / DEPTS
        h = rig.empty(sc, f"dept_{i}", track, rot=(0, 0, a))
        rig.box(sc, "body", (0.34, 0.44, 0.30), m["ivory"], 0.05, 4, parent=h, loc=(R_TRACK, 0, 0))
        rig.box(sc, "saddle", (0.38, 0.18, 0.34), m["dark"], 0.02, parent=h, loc=(R_TRACK, 0, 0))
        for y in (-0.15, 0.15):
            rig.cylinder(sc, "screw", 0.022, 0.02, m["steel"], 0.004, 16, parent=h, loc=(R_TRACK, y, 0.153))
        lampo = rig.box(sc, "lamp_out", (0.02, 0.11, 0.17), m["lime"], 0.008, parent=h, loc=(R_TRACK + 0.19, 0, 0))
        lampt = rig.box(sc, "lamp_top", (0.17, 0.09, 0.02), m["lime"], 0.008, parent=h, loc=(R_TRACK, 0, 0.172))
        rig.cylinder(sc, "spoke", 0.011, 1.08, m["steel"], 0.002, 12, parent=h, loc=(1.34, 0, 0), rot=(0, math.pi / 2, 0))
        bead = rig.sphere(sc, "bead", 0.036, m["lime"], 20, parent=h, loc=(0.9, 0, 0))
        modules.append((a, (lampo, lampt)))
        beads.append((a, bead))
    for i in range(110):
        if i % 11 in (0, 1, 10):
            continue
        a = TAU * i / 110
        rig.box(sc, "tick", (0.05, 0.008, 0.012), m["black"], 0, parent=track,
                loc=(R_TRACK + 0.035 * math.cos(0), 0, 0)).matrix_basis = (
            rig.Matrix.Rotation(a, 4, "Z") @ rig.Matrix.Translation((R_TRACK + 0.04, 0, 0.026)))

    # --- outer orbit: 23 agent nodes ---------------------------------------------
    tilt = rig.empty(sc, "orbit_tilt", root, rot=(math.radians(17), math.radians(8), 0))
    orbit = rig.empty(sc, "orbit", tilt)
    rig.ring(sc, "orbit_ring", R_ORBIT, 0.03, 0.03, m["steel"], 0.008, 230, parent=orbit)
    nodes = []
    for i in range(AGENTS):
        a = TAU * i / AGENTS
        h = rig.empty(sc, f"agent_{i}", orbit, rot=(0, 0, a))
        rig.cylinder(sc, "node", 0.085, 0.15, m["dark"], 0.022, 40, parent=h, loc=(R_ORBIT, 0, 0))
        rig.cylinder(sc, "node_cap", 0.062, 0.17, m["ivory"], 0.012, 40, parent=h, loc=(R_ORBIT, 0, 0))
        lamp = rig.cylinder(sc, "node_lamp", 0.036, 0.186, m["lime"], 0.008, 32, parent=h, loc=(R_ORBIT, 0, 0))
        nodes.append((a, lamp))

    # --- motion -------------------------------------------------------------------
    sc.frame_start, sc.frame_end = 0, FRAMES - 1
    sc.render.fps = 17

    def lamp_key(ob, v, f):
        ob.color = (v, v, v, 1)
        ob.keyframe_insert("color", index=0, frame=f)

    for f in range(FRAMES + 1):
        t = f / FRAMES
        ra, rb = TAU / DEPTS * t, -TAU / AGENTS * t
        for ob, ang in ((track, ra), (core, ra), (orbit, rb)):
            ob.rotation_euler[2] = ang
            ob.keyframe_insert("rotation_euler", index=2, frame=f)
        root.location[2] = 0.045 * math.sin(TAU * t)
        root.keyframe_insert("location", index=2, frame=f)
        lamp_key(slit, 1.05 + 0.35 * math.sin(TAU * 2 * t), f)
        for a, lamps in modules:
            ph = (t - (a + ra) / TAU) % 1.0
            v = 0.10 + 1.7 * smooth((ph - 0.09) / 0.04) * (1 - smooth((ph - 0.16) / 0.42))
            for l in lamps:
                lamp_key(l, v, f)
        for a, b in beads:
            ph = (t - (a + ra) / TAU) % 1.0
            k = ph / 0.11
            on = k < 1.0
            b.location[0] = 0.86 + 1.0 * smooth(k) if on else 0.86
            s = math.sin(math.pi * k) ** 0.5 if on and k > 0 else 0.0
            b.scale = (max(s, 0.001) * 1.5, max(s, 0.001), max(s, 0.001))
            b.keyframe_insert("location", index=0, frame=f)
            b.keyframe_insert("scale", frame=f)
            lamp_key(b, 1.9, f)
        for a, l in nodes:
            ph = (t - (a + rb) / TAU - 0.12) % 1.0
            lamp_key(l, 0.12 + 1.6 * smooth(ph / 0.03) * (1 - smooth((ph - 0.05) / 0.30)), f)
        ph = (t - GATE / TAU + 0.02) % 1.0
        g = 0.45 + 1.5 * smooth(ph / 0.05) * (1 - smooth((ph - 0.12) / 0.2))
        for l in gate_lamps:
            lamp_key(l, g, f)

    rig.studio(sc, 1.25, power=1.0)
    rig.camera(sc, (3.4, -15.0, 6.4), (0, 0, 0), lens=52.5, shift=(-0.215, 0.004))
    return sc
