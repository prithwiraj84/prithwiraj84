"""Developer tool: pack technology icons into one local SVG strip per group.

    python scripts/build_icons.py ICON_DIR

ICON_DIR holds sk-NAME.svg (skillicons.dev, MIT) and si-NAME.svg (Simple Icons, CC0).
Simple Icons glyphs are set on the same rounded tile so both sets match.
"""
import pathlib
import re
import sys

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "icons"
GROUPS = {
    "languages": ["sk-python", "sk-ts", "sk-js", "sk-cpp"],
    "interface": ["sk-react", "sk-nextjs", "sk-tailwind", "sk-threejs", "sk-vite"],
    "backend": ["sk-fastapi", "sk-flask", "sk-postgres", "sk-supabase", "sk-sqlite"],
    "ai": ["si-langgraph", "si-googlegemini", "si-openrouter", "si-huggingface"],
    "platform": ["sk-docker", "sk-githubactions", "si-googleearthengine", "si-espressif"],
}
TILE, GAP, BG = 48, 8, "#242938"


def inner(svg, prefix):
    """Drop the outer <svg>, keep its viewBox, and make ids unique within the strip."""
    head = re.search(r"<svg[^>]*>", svg).group(0)
    box = re.search(r'viewBox="([^"]+)"', head)
    size = re.search(r'width="(\d+)"', head)
    view = box.group(1) if box else f"0 0 {size.group(1)} {size.group(1)}"
    body = svg[svg.index(head) + len(head):svg.rindex("</svg>")]
    for i in set(re.findall(r'\bid="([^"]+)"', body)):
        body = re.sub(rf'(id="|url\(#|href="#){re.escape(i)}(?=["\)])', rf"\g<1>{prefix}-{i}", body)
    return view, body


OUT.mkdir(parents=True, exist_ok=True)
for group, names in GROUPS.items():
    w, parts = len(names) * TILE + (len(names) - 1) * GAP, []
    for n, name in enumerate(names):
        raw = (SRC / f"{name}.svg").read_text(encoding="utf-8")
        view, body = inner(raw, name)
        x = n * (TILE + GAP)
        if name.startswith("si-"):
            fill = re.search(r'fill="(#[0-9A-Fa-f]{3,6})"', raw)
            colour = fill.group(1) if fill else "#F4F1E8"
            if sum(int(c * 2 if len(colour) == 4 else colour[1 + 2 * k:3 + 2 * k], 16) for k, c in enumerate(colour[1:4])) < 260:
                colour = "#F4F1E8"  # too dark for the tile
            parts.append(f'<rect x="{x}" width="{TILE}" height="{TILE}" rx="11.25" fill="{BG}"/>'
                         f'<svg x="{x + 9}" y="9" width="30" height="30" viewBox="{view}" fill="{colour}">{body}</svg>')
        else:
            parts.append(f'<svg x="{x}" y="0" width="{TILE}" height="{TILE}" viewBox="{view}" fill="none">{body}</svg>')
    path = OUT / f"{group}.svg"
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{TILE}" '
                    f'viewBox="0 0 {w} {TILE}">{"".join(parts)}</svg>\n', encoding="utf-8")
    print(path.name, path.stat().st_size, "script" in path.read_text(encoding="utf-8").lower())
