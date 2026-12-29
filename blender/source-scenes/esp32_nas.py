"""ESP32 Wireless NAS: the real build, tidied into an enclosure.

Dev board with its shielded module and printed antenna, a microSD module, and the six SPI
wires from the project's wiring table (CS, MOSI, MISO, SCK, VCC, GND). Three lamps on the
front for the three roles. The arcs are its own Wi-Fi access point.
"""
import math

import rig

NAME = "PD_NAS"
FLOOR_Z = -0.50


def build():
    sc = rig.new_scene(NAME)
    m = rig.palette()
    pcb = rig.surface("pcb", "#1F4A40", 0.0, 0.38, coat=0.4)
    gold = rig.surface("gold", "#E8C56A", 1.0, 0.28)
    root = rig.empty(sc, "root", rot=(0, 0, math.radians(26)))

    # open enclosure
    L, D = 5.0, 3.3
    rig.box(sc, "floor_plate", (L, D, 0.16), m["ivory"], 0.06, 4, parent=root, loc=(0, 0, -0.36))
    rig.box(sc, "liner", (L - 0.3, D - 0.3, 0.04), m["black"], 0.01, parent=root, loc=(0, 0, -0.27))
    rig.box(sc, "back", (L, 0.16, 1.15), m["ivory"], 0.06, 4, parent=root, loc=(0, D / 2 - 0.08, 0.14))
    rig.box(sc, "side", (0.16, D, 1.15), m["ivory"], 0.06, 4, parent=root, loc=(-L / 2 + 0.08, 0, 0.14))
    rig.box(sc, "front", (L, 0.16, 0.44), m["ivory"], 0.06, 4, parent=root, loc=(0, -D / 2 + 0.08, -0.22))
    rig.box(sc, "side_r", (0.16, D, 0.44), m["ivory"], 0.06, 4, parent=root, loc=(L / 2 - 0.08, 0, -0.22))
    for i in range(13):
        rig.box(sc, "vent", (0.07, 0.19, 0.52), m["black"], 0.03, 3, parent=root, loc=(-1.5 + i * 0.25, D / 2 - 0.08, 0.22))
    for i in range(3):
        rig.cylinder(sc, "lamp_ring", 0.085, 0.03, m["steel"], 0.008, 40, parent=root,
                     loc=(1.35 + i * 0.32, -D / 2 - 0.005, -0.20), rot=(math.pi / 2, 0, 0))
        l = rig.cylinder(sc, "lamp", 0.055, 0.05, m["lime"], 0.012, 40, parent=root,
                         loc=(1.35 + i * 0.32, -D / 2 - 0.005, -0.20), rot=(math.pi / 2, 0, 0))
        l.color = ((1.6, 0.75, 0.25)[i],) * 3 + (1,)

    # ESP32 dev board
    b = rig.empty(sc, "board", root, (-0.95, 0.05, 0.0))
    rig.box(sc, "pcb", (2.45, 1.32, 0.07), pcb, 0.02, parent=b)
    for x in (-1.12, 1.12):
        for y in (-0.55, 0.55):
            rig.cylinder(sc, "standoff", 0.055, 0.30, m["steel"], 0.01, 6, parent=b, loc=(x, y, -0.12))
    for y in (-0.52, 0.52):
        rig.box(sc, "header", (1.95, 0.11, 0.16), m["rubber"], 0.012, parent=b, loc=(0.02, y, 0.10))
        for i in range(19):
            rig.box(sc, "pin", (0.035, 0.035, 0.30), gold, 0.006, 1, parent=b, loc=(-0.90 + i * 0.1024, y, 0.16))
    rig.box(sc, "module", (1.12, 0.80, 0.05), m["rubber"], 0.012, parent=b, loc=(-0.62, 0, 0.06))
    rig.box(sc, "shield", (0.74, 0.70, 0.13), m["steel"], 0.03, 3, parent=b, loc=(-0.45, 0, 0.13))
    pts = []
    for i in range(6):
        y0, y1 = (-0.28, 0.28) if i % 2 == 0 else (0.28, -0.28)
        pts += [(-1.14 + i * 0.05, y0, 0.092), (-1.14 + i * 0.05, y1, 0.092)]
    rig.tube(sc, "antenna_trace", pts, 0.009, gold, parent=b, smooth=False)
    rig.box(sc, "usb", (0.26, 0.36, 0.13), m["steel"], 0.03, 3, parent=b, loc=(1.16, 0, 0.10))
    for y in (-0.32, 0.32):
        rig.box(sc, "button", (0.14, 0.12, 0.07), m["steel"], 0.01, parent=b, loc=(0.92, y, 0.07))
        rig.cylinder(sc, "button_cap", 0.035, 0.05, m["black"], 0.006, 24, parent=b, loc=(0.92, y, 0.12))
    rig.box(sc, "chip", (0.24, 0.24, 0.05), m["rubber"], 0.008, parent=b, loc=(0.42, 0.05, 0.06))
    l = rig.box(sc, "power_led", (0.07, 0.04, 0.03), m["lime"], 0.006, parent=b, loc=(0.64, -0.28, 0.05))
    l.color = (2.0,) * 3 + (1,)

    # microSD module, card part-inserted
    s = rig.empty(sc, "sd", root, (1.45, -0.25, -0.02))
    rig.box(sc, "sd_pcb", (1.15, 1.02, 0.07), pcb, 0.02, parent=s)
    rig.box(sc, "sd_slot", (0.62, 0.66, 0.12), m["steel"], 0.02, 3, parent=s, loc=(0.18, -0.10, 0.09))
    rig.box(sc, "card", (0.44, 0.62, 0.05), m["lime_solid"], 0.02, 3, parent=s, loc=(0.18, -0.46, 0.09))
    rig.box(sc, "card_grip", (0.36, 0.04, 0.065), m["black"], 0.008, parent=s, loc=(0.18, -0.70, 0.09))
    rig.box(sc, "sd_header", (0.11, 0.80, 0.16), m["rubber"], 0.012, parent=s, loc=(-0.46, 0.02, 0.10))

    # the six SPI wires
    wires = [m["orange"], m["ivory"], m["mint"], m["lime_solid"], m["steel"], m["rubber"]]
    for i, w in enumerate(wires):
        y = -0.31 + i * 0.13
        x0 = -0.95 + 0.92 - i * 0.1024 * 1.6
        start = (x0, 0.05 - 0.52 if i % 2 else 0.05 + 0.52, 0.22)
        end = (1.45 - 0.46, -0.25 + y + 0.02, 0.20)
        lift = 0.62 + 0.05 * i
        mid = ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2, lift)
        rig.tube(sc, f"wire_{i}", [start, (start[0], start[1], lift * 0.8), mid, (end[0], end[1], lift * 0.8), end], 0.028, w,
                 parent=root)
        for p in (start, end):
            rig.box(sc, "plug", (0.075, 0.075, 0.24), m["rubber"], 0.01, 1, parent=root, loc=(p[0], p[1], p[2] + 0.09))
        w_ob = sc.objects.get(f"wire_{i}")
        if w_ob:
            w_ob.color = (0.8, 0.8, 0.8, 1)

    # access point arcs above the antenna
    o = rig.empty(sc, "wifi", root, (-2.0, 0.05, 0.52), (0, 0, math.radians(-20)))
    for k in range(3):
        r = 0.42 + 0.30 * k
        arc = [(r * math.sin(math.radians(a)), 0, r * math.cos(math.radians(a))) for a in range(-42, 43, 6)]
        t = rig.tube(sc, "arc", arc, 0.028, m["lime"], parent=o, smooth=False)
        t.color = (1.25 - 0.3 * k,) * 3 + (1,)

    rig.studio(sc, 1.05, power=0.85)
    rig.camera(sc, (3.0, -14.5, 9.8), (0, 0, 0.12), lens=59, shift=(-0.21, 0.0))
    return sc
