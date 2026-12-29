"""Grade the raw EXR frames and write the finished pictures to blender/renders/.

python build_art.py EXR_DIR REFERENCE.png [name ...]   (numpy, scipy, Pillow, OpenEXR)
"""
import glob
import io
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grade as g  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "blender", "renders")
HW, HH, S = 900, 275, 2                      # hero units and pixels per unit
LOOP = (504, 0, 370, 212)                    # moving part of the hero, in units


def u8(x):
    return (np.clip(x, 0, 1) * 255 + .5).astype("uint8")


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255


def space(w, h, seed=5):
    """Night sky: soft dust, a few stars."""
    rng = np.random.default_rng(seed)
    out = np.ones((h, w, 3)) * rgb("#04070A")
    dust = sum(a * gaussian_filter(rng.standard_normal((h, w)), s) * s for s, a in ((60, 1), (24, .5), (9, .22)))
    dust = np.clip(dust * 1.4, 0, 1)[..., None]
    x = np.linspace(0, 1, w)[None, :, None]
    out += dust * (rgb("#5F86C8") * x + rgb("#C98A62") * (1 - x)) * .06
    y = np.linspace(0, 1, h)[:, None, None]
    out += y ** 3 * rgb("#38527E") * .20 * np.clip(x * 1.6 - .5, 0, 1)
    for _ in range(150):
        px, py, b = rng.integers(2, w - 2), rng.integers(2, int(h * .85)), rng.random() ** 3
        out[py, px] += b * .75
        if b > .55:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                out[py + dy, px + dx] += b * .25
    return np.clip(out, 0, 1)


def figure(ref):
    """The person from the owner's reference picture, feathered into the sky."""
    im = Image.open(ref).convert("RGB").crop((0, 0, 330, 361))
    k = HH * S / 361
    im = im.resize((round(330 * k), HH * S), Image.LANCZOS)
    a = np.asarray(im, float) / 255
    a = np.clip(a + (a - gaussian_filter(a, (1.4, 1.4, 0))) * .55, 0, 1)
    x = np.arange(a.shape[1])[None, :] / k
    y = np.arange(a.shape[0])[:, None] / k
    edge = 296 + 14 * np.clip((y - 60) / 30, 0, 1) + 14 * np.clip((y - 312) / 14, 0, 1)   # stop short of the old lettering
    m = np.clip((edge - x) / (52 + 26 * np.clip((y - 60) / 60, 0, 1)), 0, 1)
    return a, gaussian_filter(m * m * (3 - 2 * m), 3)[..., None]


@lru_cache(1)
def hero_under(ref):
    base = space(HW * S, HH * S)
    a, m = figure(ref)
    yy, xx = np.mgrid[0:HH * S, 0:HW * S] / S
    warm = np.exp(-((xx - 196) / 74) ** 2 - ((yy - 206 - (xx - 196) * .34) / 44) ** 2)      # the sunrise carries on behind the text
    base += warm[..., None] * rgb("#E08A5C") * .42
    base[:, :a.shape[1]] = base[:, :a.shape[1]] * (1 - m) + a * m
    return base, a, m


def hero_finish(full, a, m):
    """The figure stands in front of the small planet; the lower edge falls into the page."""
    w = a.shape[1]
    full[:, :w] = full[:, :w] * (1 - m) + a * m
    y = np.arange(HH * S)[:, None, None] / S
    return full * (1 - np.clip((y - 262) / 13, 0, 1) ** 1.5 * .8) + rgb("#04070A") * np.clip((y - 262) / 13, 0, 1) ** 1.5 * .8


def hero_layer(rgba):
    lay = g.grade(rgba, 1.0, 1.6, S * .75)
    x = np.arange(HW * S)[None, :, None] / S
    dim = .45 + .55 * np.clip((x - 470) / 90, 0, 1)   # quieten the planet behind the buttons
    lay[..., :3] *= dim
    return lay


@lru_cache(1)
def plate(static):
    return g.load(static)


def hero_frame(args):
    path, ref, static = args
    base, a, m = hero_under(ref)
    raw = plate(static).copy()
    if path:
        x0, y0, w, h = [v * S for v in LOOP]
        raw[y0:y0 + h, x0:x0 + w] = g.load(path)
    full = hero_finish(g.over(hero_layer(raw), base), a, m)
    if not path:
        return u8(full)
    x0, y0, w, h = [v * S for v in LOOP]
    return u8(full[y0:y0 + h, x0:x0 + w])


def cutout(args):
    """Straight-alpha frame with its glow."""
    path, ex, bl, sc = args
    p = g.grade(g.load(path), ex, bl, sc)
    a = np.clip(p[..., 3:], 0, 1)
    return u8(np.dstack([p[..., :3] / np.maximum(a, 1 / 255), a]))


def disc(args):
    """Opaque frame of the globe; the tile clips it to a circle and draws the halo itself."""
    p = g.grade(g.load(args), 1.0, .9, .6)
    return u8(g.over(p, np.ones(p.shape[:2] + (3,)) * rgb("#04070A")))


def on_card(args):
    """Opaque frame over the dark card, with a pool of light behind the object."""
    path, ex, bl, sc, glow, cy = args
    p = g.grade(g.load(path), ex, bl, sc)
    h, w = p.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot((xx - w * .5) / w, (yy - h * cy) / h)
    bg = rgb("#070B10") + np.exp(-(r / .42) ** 2)[..., None] * rgb(glow) * .34
    fade = np.clip((yy - h * .80) / (h * .2), 0, 1)[..., None] ** 1.4
    return u8(g.over(p, bg) * (1 - fade * .75) + rgb("#080C11") * fade * .75)


def save(name, frames, ms=None, q=78, still_q=88):
    ims = [Image.fromarray(f) for f in frames]
    os.makedirs(OUT, exist_ok=True)
    if len(ims) > 1:
        ims[0].save(os.path.join(OUT, name + ".webp"), "WEBP", save_all=True, append_images=ims[1:], duration=ms, loop=0, quality=q, alpha_quality=60, method=4)
    ims[0].save(os.path.join(OUT, name + ("-still" if len(ims) > 1 else "") + ".webp"), "WEBP", quality=still_q, method=6)
    print(name, len(ims), ims[0].size, os.path.getsize(os.path.join(OUT, name + ".webp")) // 1024, "KB", flush=True)


if __name__ == "__main__":
    src, ref, want = sys.argv[1], sys.argv[2], sys.argv[3:]
    fr = lambda p, step=1: sorted(glob.glob(os.path.join(src, p + "_*.exr")))[::step]
    static = os.path.join(src, "herobase_000.exr")
    on = lambda k: not want or k in want
    with ProcessPoolExecutor(4) as ex:
        if on("hero"):
            save("hero", [hero_frame((None, ref, static))], still_q=92)
        if on("hero-loop"):
            save("hero-loop", list(ex.map(hero_frame, [(p, ref, static) for p in fr("hero")])), 66, 58)
        if on("agents"):
            save("agents", list(ex.map(cutout, [(p, 1.15, 1.1, .65) for p in fr("ag")])), 83, 74)
        if on("globe"):
            save("globe", list(ex.map(disc, fr("gl"))), 100, 74)
        for name, key, e, b, glow, cy, ms in (("earth", "ea", 1.0, .7, "#2A66A8", .45, 100), ("vault", "va", 1.15, 1.0, "#46606E", .4, 100), ("nas", "na", 1.15, 1.1, "#3A4C78", .4, 100), ("brain", "br", 1.0, 1.0, "#1F4FA8", .4, 100)):
            if on(name):
                save(name, list(ex.map(on_card, [(p, e, b, .7, glow, cy) for p in fr(key)])), ms, 72)
        for name, key in (("satellite", "sat"), ("crystal-cube", "cr1"), ("crystal-gem", "cr2"), ("crystal-hex", "cr3")):
            if on(name):
                save(name, [cutout((os.path.join(src, key + "_000.exr"), 1.2, .8, .6))])
