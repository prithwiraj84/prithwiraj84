"""blender -b --factory-startup --python run.py -- MODULE OUT_PREFIX W H SAMPLES FRAMES [key=value ...]

FRAMES is a comma list or start:stop[:step]. Extra key=value pairs go to the module's build().
border=x0/y0/x1/y1 crops (fractions from the top left); save=1 also writes MODULE.blend beside the scripts;
cache=0 is needed for loops whose lamps blink (agents, nas, vault).
"""
import importlib
import os
import sys
import time

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402

a = sys.argv[sys.argv.index("--") + 1:]
mod, out, w, h, spp, frames = a[0], a[1], int(a[2]), int(a[3]), int(a[4]), a[5]
opt = dict(x.split("=", 1) for x in a[6:])
border = [float(x) for x in opt.pop("border").split("/")] if "border" in opt else None
engine, save, cache = opt.pop("engine", "CYCLES"), opt.pop("save", None), opt.pop("cache", "1") == "1"
bpy.context.preferences.filepaths.use_scripts_auto_execute = True
sc = importlib.import_module(mod).build(**opt)
kit.configure(sc, w, h, spp, engine, border, cache)
if save:
    bpy.ops.file.pack_all()  # textures and font travel with the file
    for d in (*bpy.data.images, *bpy.data.fonts):
        if d.packed_file:
            d.filepath = "//" + os.path.basename(d.filepath)
            for pf in getattr(d, "packed_files", ()):
                pf.filepath = d.filepath
    # scene only: no window layout, no local folders
    bpy.data.libraries.write(os.path.join(HERE, mod + ".blend"), {sc}, path_remap="NONE", compress=True)
todo = range(*[int(x) for x in frames.split(":")]) if ":" in frames else [int(x) for x in frames.split(",") if x]
for f in todo:
    path = f"{out}_{f:03d}.exr"
    if os.path.exists(path):
        continue  # a stopped run picks up where it left off
    t = time.time()
    sc.frame_set(f)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True, scene=sc.name)
    print(f"FRAME {f} {time.time() - t:.1f}s", flush=True)
