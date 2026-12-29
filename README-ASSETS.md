# How this profile is made

The dashboard is one page, drawn by a script and cut into tiles that sit flush against each other in the README. Each tile is an SVG, so it can carry its own link. Phones and tablets get a second set of tiles with their own layout.

## Change something

| To change | Edit | Then run |
|---|---|---|
| Words, projects, tech stack, certificates | the lists at the top of `scripts/build_tiles.py` | `python scripts/build_tiles.py` |
| Links and alt text | `README.md` | nothing |
| The stats tile | `scripts/build_stats.py` | nothing; the workflow redraws it |
| A 3D object | its script in `blender/source-scenes/` | the three steps below |

`build_tiles.py` needs Python 3.11 and Pillow.

## Where the facts come from

- **GitHub Stats** come from the GitHub API. `.github/workflows/profile.yml` redraws the tile every day and publishes it to the `output` branch. It uses the built-in token, so there is nothing to set up. To run it by hand: **Actions > Profile graphics > Run workflow**.
- **Omnivra's 23 agents and 10 departments** are counted from its [`agents/registry.py`](https://github.com/prithwiraj84/Omnivra-AI---Multi-Agent-AI-Platform-/blob/main/backend/app/agents/registry.py).
- **Project descriptions** follow each repository's code and README.
- **12+ applications, 5K+ users, 99.9% uptime** are self-reported, and the tile says so.

## Rebuild the 3D art

Needs Blender 5.3, Python 3.11 with `numpy scipy Pillow OpenEXR`, and the fonts listed below.

```bash
# 1. Render linear frames: module, output prefix, width, height, samples, frames
cd blender/source-scenes
export PD_FONT=/path/MPlus1-ExtraBold.ttf   # lettering on the chip
export PD_TEX=/path/textures                # bm2048.jpg, earth_clouds_1024.png, land.geojson
R="blender -b --factory-startup --python run.py --"
$R engine /exr/herobase 1800 550 72 0
$R engine /exr/hero 1800 550 56 0:75 hx=650 border=0.522222/0/0.933333/0.770909
$R agents /exr/ag 460 460 48 0:48 cache=0
$R vault  /exr/va 480 290 40 0:40 cache=0
$R nas    /exr/na 480 290 40 0:40 cache=0
$R earth  /exr/ea 480 290 40 0:80
$R brain  /exr/br 480 290 40 0:48
$R globe  /exr/gl 400 400 40 0:96      # small pieces: part=sat (sat), cube (cr1), gem (cr2), hex (cr3)

# 2. Grade, add glow, encode
python scripts/build_art.py /exr reference.png

# 3. Draw and cut the tiles
python scripts/build_tiles.py
```

A stopped render continues where it left off. Add `save=1` to refresh the matching `.blend` file. `python brain_mesh.py data/brain.npz` grows a new brain.

## Credits

- 3D objects: modeled in Blender for this page. The person in the hero comes from the owner's reference artwork.
- Earth imagery: NASA Blue Marble. Coastlines: Natural Earth. Both are public domain. Cloud layer: the three.js examples (MIT).
- Fonts: M PLUS 1, Exo 2, JetBrains Mono and Caveat, SIL Open Font License 1.1. `scripts/glyphs.json` holds their outlines.
- Icons: Devicon (MIT), Simple Icons (CC0), Lobe Icons (MIT), Lucide (ISC). Logos belong to their owners.
