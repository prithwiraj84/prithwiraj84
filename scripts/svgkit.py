"""Tiny SVG helpers, standard library only. Text is drawn as outlines from glyphs.json,
so the files need no web fonts and look the same everywhere."""
import json
import pathlib

GLYPHS = json.loads(pathlib.Path(__file__).with_name("glyphs.json").read_text(encoding="utf-8"))

THEMES = {
    "dark": {"plate": "#171918", "ink": "#F4F1E8", "soft": "#A3AAA2", "line": "#343835",
             "mark": "#83C7B1", "live": "#C5F75C", "hot": "#FF785A"},
    "light": {"plate": "#F4F1E8", "ink": "#171918", "soft": "#5F665F", "line": "#D3CFC2",
              "mark": "#3E7F6B", "live": "#171918", "hot": "#C9482A"},
}


def width(s, size, face="sora600", track=0):
    return sum(GLYPHS[face][c][0] for c in s) * size / 1000 + track * max(len(s) - 1, 0)


def text(s, x, y, size, fill, face="sora600", anchor="start", track=0):
    """Outlined text with its baseline at y."""
    x -= {"start": 0, "middle": 0.5, "end": 1}[anchor] * width(s, size, face, track)
    k, parts = size / 1000, []
    for c in s:
        adv, d = GLYPHS[face][c]
        if d:
            parts.append(f'<path transform="translate({x:.1f} {y:.1f}) scale({k:.4f})" d="{d}"/>')
        x += adv * k + track
    return f'<g fill="{fill}">{"".join(parts)}</g>'


def rect(x, y, w, h, fill, r=0):
    rr = f' rx="{r}"' if r else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"{rr} fill="{fill}"/>'


def line(x1, y1, x2, y2, stroke, w=2):
    return f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" stroke="{stroke}" stroke-width="{w}" fill="none"/>'


def bar_up(x, base, w, h, fill, r=2):
    """Column with a rounded top, square on the baseline."""
    r = min(r, w / 2, h)
    return (f'<path d="M{x:.1f} {base:.1f}v{-(h - r):.1f}q0 {-r:.1f} {r:.1f} {-r:.1f}h{w - 2 * r:.1f}'
            f'q{r:.1f} 0 {r:.1f} {r:.1f}v{h - r:.1f}z" fill="{fill}"/>')


def bar_right(x, y, w, h, fill, r=4):
    r = min(r, h / 2, w)
    return (f'<path d="M{x:.1f} {y:.1f}h{w - r:.1f}q{r:.1f} 0 {r:.1f} {r:.1f}v{h - 2 * r:.1f}'
            f'q0 {r:.1f} {-r:.1f} {r:.1f}h{-(w - r):.1f}z" fill="{fill}"/>')


def document(w, h, title, desc, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-labelledby="t d"><title id="t">{title}</title><desc id="d">{desc}</desc>{"".join(body)}</svg>\n')
