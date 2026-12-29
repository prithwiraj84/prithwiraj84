"""Draw the README's static SVGs: divider, Heat Atlas pipeline, footer.

    python scripts/build_graphics.py
"""
import pathlib

from svgkit import THEMES, bar_up, document, line, rect, text

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "graphics"
W = 840


def divider(c):
    """A machinist's rule. One lime tick, like the lit lamp on the engine."""
    b = [line(0, 1, W, 1, c["line"])]
    for i in range(0, 85):
        x = min(max(i * 10, 1), W - 1)
        b.append(line(x, 1, x, 16 if i % 10 == 0 else (11 if i % 5 == 0 else 7), c["line"]))
    b.append(rect(0, 0, 60, 4, c["live"]))
    return document(W, 18, "Divider", "Decorative ruler", b)


def pipeline(c):
    """Observe, learn, explain, project: the four steps of the Heat Atlas."""
    h, b, cw = 262, [], W / 4
    b.append(rect(0, 0, W, h, c["plate"]))
    steps = [("Observe", "Landsat day", "MODIS night"), ("Learn", "XGBoost", "47 features"),
             ("Explain", "TreeSHAP", "cell by cell"), ("Project", "CMIP6", "to 2050")]
    for i, (name, l1, l2) in enumerate(steps):
        x = i * cw + 28
        if i:
            b.append(line(i * cw, 28, i * cw, h - 28, c["line"]))
            b.append(f'<path d="M{i * cw - 7:.0f} 66l14 12l-14 12z" fill="{c["live"]}"/>')
        b += [text(name, x, 172, 29, c["ink"], "sora700"), text(l1, x, 204, 20, c["soft"], "mono500"),
              text(l2, x, 230, 20, c["soft"], "mono500")]
    base = 116
    # observe: eight frames, 1990 to 2025
    for k, v in enumerate((34, 30, 22, 38, 44, 48, 58, 64)):
        b.append(bar_up(28 + k * 17, base, 13, v, c["hot"] if k == 7 else c["mark"]))
    # learn: a small decision tree
    x = cw + 28
    pts = {"a": (x + 62, 50), "b": (x + 28, 82), "c": (x + 96, 82), "d": (x + 8, 113), "e": (x + 48, 113), "f": (x + 78, 113), "g": (x + 116, 113)}
    for p, q in ("ab", "ac", "bd", "be", "cf", "cg"):
        b.append(line(*pts[p], *pts[q], c["mark"], 2.5))
    for k, (px, py) in pts.items():
        b.append(f'<circle cx="{px:.0f}" cy="{py:.0f}" r="6.5" fill="{c["live"] if k == "f" else c["mark"]}"/>')
    # explain: contributions pushing up and down from a baseline
    x = 2 * cw + 28
    b.append(line(x, 84, x + 134, 84, c["line"]))
    for k, v in enumerate((38, 26, -20, 14, -30, 9, -8)):
        b.append(rect(x + k * 19, 84 - max(v, 0), 14, abs(v), c["hot"] if v > 0 else c["mark"], 2))
    # project: three scenarios fanning out
    x = 3 * cw + 28
    for dy, col in ((-46, c["hot"]), (-22, c["live"]), (-6, c["mark"])):
        b.append(f'<path d="M{x + 52:.0f} 98C{x + 84:.0f} 96 {x + 104:.0f} {98 + dy * 0.6:.0f} {x + 134:.0f} {98 + dy}" fill="none" stroke="{col}" stroke-width="3.5"/>')
    b.append(f'<path d="M{x:.0f} 110L{x + 18:.0f} 104L{x + 34:.0f} 108L{x + 52:.0f} 98" fill="none" stroke="{c["ink"]}" stroke-width="3.5" stroke-linejoin="round"/>')
    b.append(f'<circle cx="{x + 52:.0f}" cy="98" r="6" fill="{c["ink"]}"/>')
    return document(W, h, "Heat Atlas pipeline", "Four steps: observe with Landsat by day and MODIS by night; learn with XGBoost on 47 "
                    "features; explain with TreeSHAP for each cell; project with CMIP6 to 2050. Icons are schematic, not data.", b)


def footer(c):
    """The off switch the tagline promises."""
    h = 132
    b = [rect(0, 0, W, h, c["plate"]), rect(40, 38, 104, 56, c["line"], 28), f'<circle cx="68" cy="66" r="21" fill="{c["soft"]}"/>',
         f'<circle cx="122" cy="66" r="5" fill="{c["hot"]}"/>',
         text("Run complete.", 178, 60, 28, c["ink"], "sora700"), text("Waiting for human approval.", 178, 94, 24, c["soft"])]
    for i in range(10):
        b.append(rect(W - 40 - (10 - i) * 19, 58, 12, 16, c["live"] if i == 9 else c["line"], 3))
    return document(W, h, "Run complete", "A switch in the off position beside the words: Run complete. Waiting for human approval.", b)


OUT.mkdir(parents=True, exist_ok=True)
for theme, colours in THEMES.items():
    for name, draw in (("divider", divider), ("heat-atlas-pipeline", pipeline), ("footer", footer)):
        path = OUT / f"{name}-{theme}.svg"
        path.write_text(draw(colours), encoding="utf-8")
        print(path.name, path.stat().st_size)
