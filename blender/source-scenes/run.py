"""Build and render one object in a background Blender.

blender --background --factory-startup --python run.py -- MODULE OUT_PREFIX W H SAMPLES ENGINE [still|loop|shadow|save] [FRAME] [STEP]
"""
import importlib
import os
import sys
import time

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
module, out, w, h, samples, engine = args[0], args[1], int(args[2]), int(args[3]), int(args[4]), args[5]
modes = args[6].split(",")
frame = int(args[7]) if len(args) > 7 else 0
step = int(args[8]) if len(args) > 8 else 1

t0 = time.time()
mod = importlib.import_module(module)
sc = mod.build()
# keyframes are only applied to the scene shown in the window; this process is ours alone
bpy.context.window.scene = sc
if engine == "CYCLES":
    print("GPU:", rig.enable_gpu())
rig.configure(sc, w, h, samples, engine)
print(f"BUILT {module} objects={len(sc.objects)} {time.time() - t0:.1f}s")
for mode in modes:
    t1 = time.time()
    if mode == "still":
        rig.render(sc, out + ".png", frame)
    elif mode == "loop":
        for f in range(sc.frame_start, sc.frame_end + 1, step):
            rig.render(sc, f"{out}_{f:03d}.png", f)
    elif mode == "shadow":
        sc.frame_set(frame)
        # the compositor blurs this layer, so a quarter of the samples is plenty
        rig.shadow_pass(sc, out, mod.FLOOR_Z, w, h, max(16, samples // 4))
    elif mode == "save":
        rig.save_scene(sc, out + ".blend")
    print(f"DONE {mode} {time.time() - t1:.1f}s")
