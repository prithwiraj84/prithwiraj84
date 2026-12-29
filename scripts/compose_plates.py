"""Developer tool: turn the raw Blender renders into finished plates.

    pip install pillow numpy
    python scripts/compose_plates.py RENDER_DIR FONT_DIR [stills] [loop]

Each render has a transparent background. This lays its shadow and the object on a flat
graphite and a flat ivory plate, sets the title in Sora Bold, and writes the PNGs and GIFs.
FONT_DIR needs Sora-Bold.ttf; the GIF step needs ffmpeg on the PATH.
"""
import pathlib
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent / "assets"
SRC, FONTS = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
STEPS = set(sys.argv[3:]) or {"stills", "loop"}
THEMES = {"dark": dict(plate="#171918", ink="#F4F1E8", live="#C5F75C", shadow=0.9),
          "light": dict(plate="#F4F1E8", ink="#171918", live="#171918", shadow=0.75)}
PROJECTS = {"heat_atlas": ("heat-atlas", "Delhi NCR\nHeat Atlas"), "omnivra": ("omnivra", "Omnivra"),
            "humanizer": ("humanizer", "AI Humanizer\nPro"), "esp32_nas": ("esp32-nas", "ESP32\nWireless NAS")}


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def lay(name, theme):
    """Object over its shadow over a flat plate, as float RGB."""
    t = THEMES[theme]
    ob = np.asarray(Image.open(SRC / f"{name}.png").convert("RGBA"), float) / 255
    base = np.ones_like(ob[..., :3]) * np.array(rgb(t["plate"])) / 255
    if (SRC / f"{name}_shadow.png").exists():
        grey = [np.asarray(Image.open(SRC / f"{name}_{k}.png").convert("L").filter(ImageFilter.GaussianBlur(3)), float) for k in ("shadow", "floor")]
        ratio = np.clip(grey[0] / np.maximum(grey[1], 1), 0, 1)
        ratio = np.clip((ratio - 0.04) / 0.93, 0, 1)
        h, w = ratio.shape  # fade the shadow out before it reaches the plate's edge
        edge = np.minimum(np.minimum(np.arange(w), np.arange(w)[::-1])[None, :], np.minimum(np.arange(h), np.arange(h)[::-1])[:, None])
        fade = np.clip(edge / (h * 0.16), 0, 1)
        base *= (1 - t["shadow"] * (1 - ratio) * fade * fade * (3 - 2 * fade))[..., None]
    a = ob[..., 3:]
    out = ob[..., :3] * a + base * (1 - a)
    if theme == "dark":  # a breath of bloom around lit lime lamps only
        r, g, b = (ob[..., i] * ob[..., 3] for i in range(3))
        lit = np.clip((g - np.maximum(b, 0) - 0.42) * 2.2, 0, 1) * np.clip((g - 0.72) * 4, 0, 1)
        k = ob.shape[1] / 1600
        blur = np.asarray(Image.fromarray((lit * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(16 * k)), float) / 255
        out += blur[..., None] * np.array(rgb("#C5F75C")) / 255 * 0.20
    return np.clip(out, 0, 1)


def title(img, words, theme, size, pad):
    t, k = THEMES[theme], img.width / 1600
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(str(FONTS / "Sora-Bold.ttf"), round(size * k))
    lines, lead = words.split("\n"), size * 1.08 * k
    y = img.height - pad * k - lead * (len(lines) - 1)
    d.rectangle([pad * k, y - size * 1.16 * k, (pad + 84) * k, y - size * 1.16 * k + 8 * k], fill=t["live"])
    for i, s in enumerate(lines):
        d.text((pad * k - size * 0.05 * k, y + i * lead), s, font=f, fill=t["ink"], anchor="ls")
    return img


def finish(arr, words, theme, size, pad):
    return title(Image.fromarray((arr * 255 + 0.5).astype("uint8")), words, theme, size, pad)


def save_png(img, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    img.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(path, optimize=True)
    print(path.name, path.stat().st_size // 1024, "KB")


def still(job):
    name, slug, words, theme, folder, size, pad = job
    save_png(finish(lay(name, theme), words, theme, size, pad), ROOT / folder / f"{slug}-{theme}.png")


def loop(theme):
    with tempfile.TemporaryDirectory() as tmp:
        frames = sorted((SRC / "hero").glob("f_*.png"))
        for i, p in enumerate(frames):
            finish(lay(f"hero/{p.stem}", theme), "Prithwiraj\nDas", theme, 118, 76).save(f"{tmp}/{i:03d}.png", compress_level=1)
        out = ROOT / "hero" / f"ai-engine-loop-{theme}.gif"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "100/6", "-i", f"{tmp}/%03d.png", "-filter_complex",
                        "split[a][b];[a]palettegen=max_colors=112:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle",
                        "-loop", "0", str(out)], check=True)
        print(out.name, out.stat().st_size // 1024, "KB,", len(frames), "frames")


if __name__ == "__main__":
    jobs = []
    if "stills" in STEPS:
        jobs += [(n, s, w, t, "projects", 92, 72) for n, (s, w) in PROJECTS.items() for t in THEMES]
        jobs += [("hero_still", "ai-engine", "Prithwiraj\nDas", t, "hero", 118, 76) for t in THEMES]
    with ThreadPoolExecutor(4) as pool:
        work = [pool.submit(still, j) for j in jobs] + ([pool.submit(loop, t) for t in THEMES] if "loop" in STEPS else [])
        for w in work:
            w.result()
