"""Small SVG layout kit: outlined text, panels, and slicing one big page into seamless tiles.

Standard library only (Pillow is imported lazily, and only for pictures), so the daily
statistics job can use it on a bare runner.
"""
import base64
import io
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = json.load(open(os.path.join(HERE, "glyphs.json"), encoding="utf-8"))
_icons = os.path.join(HERE, "icons.json")
ICONS = json.load(open(_icons, encoding="utf-8")) if os.path.exists(_icons) else {}

WHITE, SOFT, DIM = "#F3F5F6", "#C6CDD3", "#8E979F"
LIME, AMBER, ORANGE, SKY, MINT = "#8EF052", "#FFC03D", "#FF7A3D", "#55B8FF", "#6FE3A8"
INK = "#04070A"
# Pictures do not reliably see the reader's motion setting, so the README asks for tile.svg#still instead.
STILL = ("#still:target~*,#still:target~* *{animation:none!important}#still:target~.mo,#still:target~* .mo{display:none}"
         "@media (prefers-reduced-motion:reduce){*{animation:none!important}.mo{display:none}}")


def n(v):
    return f"{v:.2f}".rstrip("0").rstrip(".") or "0"


# ---------------------------------------------------------------- text

def _shift(d, dx):
    """Move an absolute path of whole numbers sideways."""
    out = []
    for cmd, args in re.findall(r"([MLHVCQTSZ])([^MLHVCQTSZ]*)", d):
        v = [int(x) for x in re.findall(r"-?\d+", args)]
        if cmd == "H":
            v = [x + dx for x in v]
        elif cmd not in "VZ":
            v = [x + dx if i % 2 == 0 else x for i, x in enumerate(v)]
        out.append(cmd + " ".join(map(str, v)))
    return "".join(out).replace(" -", "-")


def width(s, size, font="body", track=0):
    f = FONTS[font]
    w = sum(f["glyphs"][c][0] for c in s) + sum(f["kern"].get(a + b, 0) for a, b in zip(s, s[1:]))
    return (w + track * len(s)) * size / 1000


def text(x, y, s, size, font="body", fill=WHITE, anchor="start", track=0, stretch=1.0, attr=""):
    f, pen, d = FONTS[font], 0, []
    if anchor != "start":
        x -= width(s, size, font, track) * stretch * (1 if anchor == "end" else .5)
    for i, c in enumerate(s):
        adv, path = f["glyphs"][c]
        if path:
            d.append(_shift(path, pen))
        pen += adv + track + f["kern"].get(s[i:i + 2], 0)
    k = size / 1000
    return f'<path transform="matrix({k * stretch:.5f} 0 0 {k:.5f} {n(x)} {n(y)})" fill="{fill}" d="{"".join(d)}" {attr}/>'


def rich(x, y, runs, size, font="body", track=0):
    """runs: (string, colour) or (string, colour, font), set on one line."""
    out = []
    for r in runs:
        f = r[2] if len(r) > 2 else font
        out.append(text(x, y, r[0], size, f, r[1], track=track))
        x += width(r[0], size, f, track)
    return "".join(out)


def wrap(s, w, size, font="body"):
    lines, cur = [], ""
    for word in s.split():
        t = f"{cur} {word}".strip()
        if cur and width(t, size, font) > w:
            lines.append(cur)
            cur = word
        else:
            cur = t
    return lines + [cur]


def para(x, y, s, w, size, lead, font="body", fill=WHITE, hot=()):
    """Wrapped paragraph; words in `hot` {phrase: colour} are tinted. Returns svg and next y."""
    out = []
    for ln in wrap(s, w, size, font):
        runs, rest = [], ln
        for phrase, col in dict(hot).items():
            if phrase in rest:
                a, b = rest.split(phrase, 1)
                runs += [(a, fill), (phrase, col, "bold")]
                rest = b
        out.append(rich(x, y, [r for r in runs + [(rest, fill)] if r[0]], size, font))
        y += lead
    return "".join(out), y


# ---------------------------------------------------------------- shapes

def icon(name, x, y, size, color=None, sw=2, fill="none", cls="", attr=""):
    ic = ICONS[name]
    inner = ic["body"]
    style = f'fill="{fill}" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"' if ic.get("line") else (f'fill="{color}"' if color else "")
    c = f' class="{cls}"' if cls else ""
    return f'<g{c} {attr}><svg x="{n(x)}" y="{n(y)}" width="{n(size)}" height="{n(size)}" viewBox="{ic["box"]}" {style}>{inner}</svg></g>'


def rrect(x, y, w, h, r, **kw):
    a = " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in kw.items())
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{n(r)}" {a}/>'


def chips(x, y, names, size=9.5, maxw=1e9, pad=7, h=17, gap=5):
    out, cx = [], x
    for t in names:
        w = width(t, size) + pad * 2
        if cx + w > x + maxw:
            cx, y = x, y + h + gap
        out.append(rrect(cx, y, w, h, h / 2, fill="#FFFFFF", fill_opacity=".075", stroke="#FFFFFF", stroke_opacity=".13", stroke_width=".7"))
        out.append(text(cx + pad, y + h / 2 + size * .36, t, size, "body", "#E4E9ED"))
        cx += w + gap
    return "".join(out), y + h


def arrow(x, y, w, color, sw=1.3, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<path{c} d="M{n(x)} {n(y)}h{n(w)}m-3.4-3.4 3.4 3.4-3.4 3.4" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'


class Page:
    """Everything is drawn once in page units; tiles are windows onto it."""

    def __init__(self, w, h, glows=()):
        self.w, self.h, self.items, self.glows, self.uid = w, h, [], glows, 0

    def id(self):
        self.uid += 1
        return f"i{self.uid}"

    def add(self, svg, box=None, defs="", css=""):
        self.items.append((box or (0, 0, self.w, self.h), svg, defs, css))

    def panel(self, x, y, w, h, r=12, a="#7CE7B0", b="#7D8894", corner="tl", run=None, fill=("#0A0F14", "#05080B"), alpha=.94, dur=9):
        """Rounded card with one lit corner. `run` sends a spark round the border."""
        g, s, u = self.id(), self.id(), self.id()
        cx, cy = (x if "l" in corner else x + w), (y if "t" in corner else y + h)
        defs = (f'<linearGradient id="{g}" gradientUnits="userSpaceOnUse" x1="{n(x)}" y1="{n(y)}" x2="{n(x + w * .3)}" y2="{n(y + h)}"><stop stop-color="{fill[0]}"/><stop offset="1" stop-color="{fill[1]}"/></linearGradient>'
                f'<radialGradient id="{s}" gradientUnits="userSpaceOnUse" cx="{n(cx)}" cy="{n(cy)}" r="{n(max(w, h) * .62)}"><stop stop-color="{a}"/><stop offset=".45" stop-color="{a}" stop-opacity=".28"/><stop offset="1" stop-color="{a}" stop-opacity="0"/></radialGradient>')
        svg = (rrect(x, y, w, h, r, fill=f"url(#{g})", fill_opacity=alpha) + rrect(x, y, w, h, r, fill="none", stroke=b, stroke_opacity=".38", stroke_width=".8")
               + rrect(x, y, w, h, r, fill="none", stroke=f"url(#{s})", stroke_width="1.2", **{"class": "lit"}))
        css = ".lit{animation:lit 5s ease-in-out infinite}@keyframes lit{50%{opacity:.45}}"
        if run:
            svg += rrect(x, y, w, h, r, fill="none", stroke=run, stroke_width="1.5", stroke_linecap="round", pathLength="1000", stroke_dasharray="46 954", **{"class": "mo run", "style": f"animation-duration:{dur}s"})
            css += ".run{animation:run 9s linear infinite}@keyframes run{to{stroke-dashoffset:-1000}}"
        pad = 3
        self.add(svg, (x - pad, y - pad, w + pad * 2, h + pad * 2), defs, css)

    def picture(self, data, x, y, w, h, clip="", still=None):
        """Embedded WebP. `still` is shown instead when the reader prefers no motion."""
        u = lambda b: "data:image/webp;base64," + base64.b64encode(b).decode()
        tag = lambda b, c: f'<image{c} x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" preserveAspectRatio="none" href="{u(b)}" {clip}/>'
        self.add((tag(still, "") if still else "") + tag(data, ' class="mo"' if still else ""), (x, y, w, h))

    def backdrop(self, img, x, y, w, h, q=88):
        """Large still picture, cut to each tile that shows part of it."""
        self.items.append(((x, y, w, h), (img, q), "", ""))

    def tile(self, path, x, y, w, h, label="", skip=()):
        body, defs, css, seen = [], [], [], set()
        for (bx, by, bw, bh), svg, d, c in self.items:
            if bx >= x + w - .01 or bx + bw <= x + .01 or by >= y + h - .01 or by + bh <= y + .01:
                continue
            if isinstance(svg, tuple):
                img, q = svg
                over = 2  # a little spare on every side, so tile edges never blend with nothing
                x0, y0, x1, y1 = max(x - over, bx), max(y - over, by), min(x + w + over, bx + bw), min(y + h + over, by + bh)
                kx, ky = img.width / bw, img.height / bh
                px = (round((x0 - bx) * kx), round((y0 - by) * ky), round((x1 - bx) * kx), round((y1 - by) * ky))
                buf = io.BytesIO()
                img.crop(px).save(buf, "WEBP", quality=q, method=6)
                svg = (f'<image x="{n(bx + px[0] / kx)}" y="{n(by + px[1] / ky)}" width="{n((px[2] - px[0]) / kx)}" height="{n((px[3] - px[1]) / ky)}" preserveAspectRatio="none" '
                       f'href="data:image/webp;base64,{base64.b64encode(buf.getvalue()).decode()}"/>')
            body.append(svg)
            defs.append(d)
            if c and c not in seen:
                seen.add(c)
                css.append(c)
        base = f'<rect x="{n(x - 2)}" y="{n(y - 2)}" width="{n(w + 4)}" height="{n(h + 4)}" fill="{INK}"/>'
        for i, (gx, gy, gr, col, op) in enumerate(self.glows):
            if gx + gr > x and gx - gr < x + w and gy + gr > y and gy - gr < y + h:
                defs.append(f'<radialGradient id="g{i}" gradientUnits="userSpaceOnUse" cx="{gx}" cy="{gy}" r="{gr}"><stop stop-color="{col}" stop-opacity="{op}"/><stop offset=".5" stop-color="{col}" stop-opacity="{op * .3:.3f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>')
                base += f'<rect x="{n(x - 2)}" y="{n(y - 2)}" width="{n(w + 4)}" height="{n(h + 4)}" fill="url(#g{i})"/>'
        style = "".join(css)
        out = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{n(w)}" height="{n(h)}" viewBox="{n(x)} {n(y)} {n(w)} {n(h)}" preserveAspectRatio="none" role="img" aria-label="{label}">'
               f'<title>{label}</title><style>{style}{STILL}</style><g id="still"/><defs>{"".join(defs)}</defs>{base}{"".join(body)}</svg>')
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(out)
        return len(out)
