# How this profile is made

Everything visual in the README is generated from files in this repository. The page loads images from this repository only; no third-party statistics or badge service is involved.

## What is drawn from real data

| Visual | Where the facts come from |
|---|---|
| Hero engine | 10 modules and 23 nodes match the departments and agents in Omnivra's [`agents/registry.py`](https://github.com/prithwiraj84/Omnivra-AI---Multi-Agent-AI-Platform-/blob/main/backend/app/agents/registry.py). The orange gate stands for its approval step. |
| Heat Atlas | Columns follow the project's published 2025 daytime raster, averaged to a coarse grid in `blender/source-scenes/data/`. Values are clipped at the 2nd and 98th percentiles and stretched (exponent 1.35) so the relief is readable. The eight sheets are the eight observed frames, 1990 to 2025. |
| Omnivra | Stations follow its graph: ceo, guard, delegate, approval, finalize. The three notches on the guard are the default recursion limit. |
| ESP32 NAS | Six wires, as in the project's wiring table. Three lamps for three roles. |
| Pipeline icons, AI Humanizer Pro | Illustrations, not data. |
| Activity card | GitHub API, redrawn daily by `.github/workflows/snake.yml`. |

## Folders

- `assets/` holds finished files used by the README, in dark and light versions.
- `blender/source-scenes/` holds one script and one `.blend` per object. `rig.py` is the shared studio: palette, materials, lights and camera.
- `scripts/` holds the SVG, icon, plate and statistics builders.

## Rebuild

Needs Blender 5.3, Python 3.11, ffmpeg, and the fonts Sora and Geist Mono.

```bash
# 1. Render one object: module, output prefix, width, height, samples, engine, modes
cd blender/source-scenes
PD_FONT=/path/Sora-Bold.ttf blender --background --factory-startup --python run.py -- omnivra /renders/omnivra 1600 640 128 CYCLES still,shadow
blender --background --factory-startup --python run.py -- hero_engine /renders/hero_still 1600 720 64 BLENDER_EEVEE still 14
blender --background --factory-startup --python run.py -- hero_engine /renders/hero/f 1000 450 32 BLENDER_EEVEE loop

# 2. Add plates, shadows and titles, and encode the GIFs
cd ../..
pip install pillow numpy
python scripts/compose_plates.py /renders /path/to/fonts

# 3. Static SVGs, and the activity card
python scripts/build_graphics.py
GITHUB_TOKEN=... python scripts/build_stats.py prithwiraj84 dist
```

The daily workflow needs no secrets beyond the built-in `GITHUB_TOKEN`. To run it by hand, open **Actions > Profile graphics > Run workflow**. If GitHub pauses the schedule after a long quiet period, the same page has a button to turn it back on.

## Licenses

- Sora and Geist Mono: SIL Open Font License 1.1. `scripts/glyphs.json` holds outlines taken from both.
- Icons: [Skill Icons](https://github.com/tandpfun/skill-icons) (MIT) and [Simple Icons](https://github.com/simple-icons/simple-icons) (CC0). Logos belong to their owners.
