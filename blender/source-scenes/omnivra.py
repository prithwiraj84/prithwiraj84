"""Omnivra: its LangGraph run as a machine on a rail.

Five stations in the graph's real order: ceo, guard, delegate, approval, finalize.
The guard is a counter with three notches (MAX_RECURSION = 3), the delegate block has ten
sockets (departments), and the approval gate is a shutter with a job waiting in front of it.
"""
import math

import rig
from rig import TAU

NAME = "PD_Omnivra"
FLOOR_Z = -0.42


def build():
    sc = rig.new_scene(NAME)
    m = rig.palette()
    root = rig.empty(sc, "root", rot=(0, 0, math.radians(40)))
    X = [-2.75, -1.45, 0.05, 1.62, 2.85]

    # rail
    rig.box(sc, "bed", (7.1, 1.7, 0.16), m["dark"], 0.05, 4, parent=root, loc=(0, 0, -0.26))
    rig.box(sc, "bed_lip", (6.9, 1.5, 0.05), m["black"], 0.015, parent=root, loc=(0, 0, -0.16))
    for y in (-0.16, 0.16):
        rig.box(sc, "rail", (6.7, 0.045, 0.09), m["steel"], 0.012, parent=root, loc=(0, y, -0.10))
    for i in range(34):
        rig.box(sc, "sleeper", (0.05, 0.5, 0.03), m["dark"], 0.006, 1, parent=root, loc=(-3.3 + i * 0.2, 0, -0.13))
    for x in (-3.35, 3.35):
        for y in (-0.68, 0.68):
            rig.cylinder(sc, "foot", 0.09, 0.12, m["rubber"], 0.02, 32, parent=root, loc=(x, y, -0.36))
            rig.cylinder(sc, "bolt", 0.05, 0.05, m["steel"], 0.01, 6, parent=root, loc=(x, y, -0.13))

    # 1 ceo: planner core
    c = rig.empty(sc, "ceo", root, (X[0], 0, 0))
    rig.lathe(sc, "ceo_base", [(0, -0.05), (0.50, -0.05), (0.53, -0.02), (0.53, 0.10), (0.47, 0.14), (0.42, 0.14),
                               (0.42, 0.24), (0, 0.24)], m["dark"], 96, parent=c)
    s = rig.cylinder(sc, "ceo_slit", 0.385, 0.14, m["lime"], 0.004, 96, parent=c, loc=(0, 0, 0.30))
    s.color = (0.95,) * 3 + (1,)
    for i in range(36):
        a = TAU * i / 36
        rig.box(sc, "ceo_bar", (0.03, 0.018, 0.16), m["dark"], 0.004, 1, parent=c,
                loc=(0.395 * math.cos(a), 0.395 * math.sin(a), 0.30), rot=(0, 0, a))
    rig.lathe(sc, "ceo_top", [(0, 0.36), (0.42, 0.36), (0.44, 0.38), (0.44, 0.48), (0.38, 0.53), (0.27, 0.55),
                              (0.27, 0.62), (0.22, 0.66), (0, 0.66)], m["steel"], 96, parent=c)
    rig.cylinder(sc, "ceo_cap", 0.12, 0.10, m["ivory"], 0.02, parent=c, loc=(0, 0, 0.70))

    # 2 guard: three-notch counter ring standing over the rail
    g = rig.empty(sc, "guard", root, (X[1], 0, 0.36))
    rig.ring(sc, "guard_ring", 0.50, 0.12, 0.16, m["ivory"], 0.02, 128, parent=g, rot=(0, math.pi / 2, 0))
    rig.ring(sc, "guard_inner", 0.425, 0.03, 0.18, m["steel"], 0.006, 128, parent=g, rot=(0, math.pi / 2, 0))
    for i in range(3):
        a = math.radians(50 + 40 * i)
        n = rig.box(sc, "guard_notch", (0.19, 0.12, 0.075), m["lime"] if i == 2 else m["black"], 0.012, parent=g,
                    loc=(0, 0.505 * math.cos(a), 0.505 * math.sin(a)), rot=(a + math.pi / 2, 0, 0))
        n.color = (1.3,) * 3 + (1,)
    rig.box(sc, "guard_foot", (0.26, 0.72, 0.12), m["dark"], 0.02, parent=g, loc=(0, 0, -0.50))

    # 3 delegate: ten department sockets
    d = rig.empty(sc, "delegate", root, (X[2], 0, 0))
    rig.box(sc, "delegate_body", (1.34, 1.18, 0.30), m["dark"], 0.04, 4, parent=d, loc=(0, 0, 0.09))
    rig.box(sc, "delegate_top", (1.24, 1.08, 0.04), m["steel"], 0.012, parent=d, loc=(0, 0, 0.25))
    for i in range(10):
        x, y = -0.48 + 0.24 * (i % 5), (-0.27, 0.27)[i // 5]
        up = [0.0, 0.10, 0.0, 0.16, 0.05, 0.12, 0.0, 0.06, 0.0, 0.14][i]
        rig.box(sc, "dept", (0.19, 0.38, 0.30), m["ivory"], 0.03, 4, parent=d, loc=(x, y, 0.36 + up))
        rig.box(sc, "dept_band", (0.196, 0.12, 0.306), m["black"], 0.012, parent=d, loc=(x, y, 0.36 + up))
        l = rig.box(sc, "dept_lamp", (0.11, 0.07, 0.02), m["lime"], 0.006, parent=d, loc=(x, y, 0.516 + up))
        l.color = ((1.5,) if up else (0.12,)) * 3 + (1,)

    # 4 approval: shutter gate, closed, with a job waiting
    a = rig.empty(sc, "approval", root, (X[3], 0, 0))
    for y in (-0.55, 0.55):
        rig.box(sc, "gate_post", (0.30, 0.20, 1.42), m["dark"], 0.03, 4, parent=a, loc=(0, y, 0.56))
        l = rig.box(sc, "gate_lamp", (0.02, 0.07, 1.02), m["orange"], 0.008, parent=a, loc=(-0.155, y, 0.56))
        l.color = (1.15,) * 3 + (1,)
    rig.box(sc, "gate_head", (0.36, 1.34, 0.26), m["ivory"], 0.04, 4, parent=a, loc=(0, 0, 1.36))
    l = rig.box(sc, "gate_sign", (0.02, 0.50, 0.08), m["orange"], 0.01, parent=a, loc=(-0.185, 0, 1.36))
    l.color = (1.3,) * 3 + (1,)
    for i in range(7):
        rig.box(sc, "slat", (0.07, 0.94, 0.142), m["steel"], 0.024, 3, parent=a, loc=(0, 0, 0.09 + i * 0.158),
                rot=(0, math.radians(9), 0))
    job = rig.box(sc, "job_waiting", (0.30, 0.30, 0.30), m["lime_solid"], 0.04, 4, parent=root, loc=(X[3] - 0.52, 0, 0.09))
    job.color = (1, 1, 1, 1)

    # 5 finalize: accepted work, stacked
    f = rig.empty(sc, "finalize", root, (X[4], 0, 0))
    rig.box(sc, "tray", (0.80, 0.96, 0.10), m["mint"], 0.03, 4, parent=f, loc=(0, 0, -0.02))
    for i, (x, y, z, r) in enumerate([(-0.18, -0.2, 0.19, 0.04), (0.18, -0.19, 0.19, -0.05), (0.02, 0.2, 0.19, 0.1), (0.02, -0.13, 0.50, 0.2)]):
        rig.box(sc, "done", (0.30, 0.30, 0.30), m["ivory"], 0.04, 4, parent=f, loc=(x, y, z), rot=(0, 0, r))

    rig.studio(sc, 1.15, power=0.9)
    rig.camera(sc, (3.4, -15.5, 8.6), (0, 0, 0.12), lens=55.5, shift=(-0.2, 0.0))
    return sc
