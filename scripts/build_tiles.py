"""Draw the dashboard and cut it into the tiles the README shows.

python build_tiles.py      writes assets/dashboard/desktop/*.svg and assets/dashboard/mobile/*.svg
Desktop is one 900-unit page cut into flush tiles. Mobile is a separate 360-unit layout.
Edit the words here, run it again, and the page follows. GitHub Stats lives in build_stats.py.
"""
import io
import math
import os
import sys

from svgkit import (AMBER, DIM, ICONS, INK, LIME, MINT, ORANGE, SKY, SOFT, WHITE, Page, arrow, chips, icon, n, para, rich, rrect, text, width, wrap)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, "blender", "renders")
OUT = os.path.join(ROOT, "assets", "dashboard")
FLOAT = ".fl{animation:fl 6s ease-in-out infinite}@keyframes fl{50%{transform:translateY(-3.2px)}}"
NUDGE = ".nudge{animation:nudge 2.6s ease-in-out infinite}@keyframes nudge{0%,60%,100%{transform:translateX(0)}80%{transform:translateX(3px)}}"

# ---------------------------------------------------------------- words

TAGLINE = ("Engineering intelligent systems.", [("Building software that ", SOFT), ("thinks", LIME, "bold"), (", ", SOFT), ("scales", LIME, "bold"), (" and ", SOFT), ("creates.", "#F3BE6B", "bold")])
ABOUT = "I'm an AI Full-Stack Engineer passionate about building scalable products, multi-agent systems and solving real-world problems with technology."
NUMBERS = [("zap", AMBER, "12+", "AI Applications"), ("users", "#63D68A", "5K+", "Users Served"), ("rocket", ORANGE, "99.9%", "Uptime")]
BUILDING = ("Omnivra", "Multi-Agent AI Platform", "23 agents in 10 departments plan, build and check software together, and stop for a person before anything ships.", ["React", "FastAPI", "LangGraph", "Supabase"])
STACK = [("python", "Python"), ("typescript", "TypeScript"), ("nextjs", "Next.js"), ("react", "React"), ("fastapi", "FastAPI"), ("nodejs", "Node.js"),
         ("postgresql", "PostgreSQL"), ("supabase", "Supabase"), ("langgraph", "LangGraph"), ("openai", "OpenAI"), ("groq", "Groq"), ("aws", "AWS"),
         ("docker", "Docker"), ("github", "GitHub"), ("gee", "Google|Earth Engine"), ("powerbi", "Power BI"), ("excel", "MS Excel"), ("flask", "Flask"), ("cpp", "C / C++"), ("more", "More...")]
PROJECTS = [("earth", "Multi-Temporal LULC", "Land use and land cover mapping in Google Earth Engine, 1995 to 2050.", ["GEE", "JS", "CA-Markov"], "#FFB057", "bl"),
            ("vault", "UltraSecure Archiver", "Encrypt, compress and protect files with AES-256.", ["Python", "CustomTkinter"], "#8FD9B0", "tl"),
            ("nas", "ESP32 NAS", "Wi-Fi file server with role-based access. No router needed.", ["C++", "ESP32"], "#FFB057", "bl"),
            ("brain", "AI Text Humanizer", "Natural rewriting in five tones, with every edit highlighted.", ["Python", "Flask"], "#7FD8C8", "tl")]
CAPS = [("circle-check", "AI Application Engineering"), ("circle-check", "Autonomous Agent Architecture"), ("circle-check", "REST API Development"), ("circle-check", "Full-Stack Product Engineering"),
        ("database", "Database Design & Optimization"), ("shield-check", "Authentication & Security"), ("cloud", "Cloud Deployment"), ("satellite", "Geospatial Data Analysis")]
CERTS = [("Python for Data Science", "NPTEL (Elite + Silver)", "#7CD992"), ("The Joy of Computing Using Python", "NPTEL (Elite)", "#7CD992"), ("Smart Manufacturing & Industry 4.0", "IITD-AIA Foundation", ORANGE)]


def art(name):
    with open(os.path.join(ART, name + ".webp"), "rb") as f:
        return f.read()


def shrink(name, w, q=74):
    from PIL import Image
    """Animated picture at a smaller size, for tiles that show it small."""
    im = Image.open(os.path.join(ART, name + ".webp"))
    size, frames = (w, round(im.height * w / im.width)), []
    for i in range(getattr(im, "n_frames", 1)):
        im.seek(i)
        frames.append(im.convert("RGBA" if "A" in im.getbands() else "RGB").resize(size, Image.LANCZOS))
    buf, one = io.BytesIO(), io.BytesIO()
    frames[0].save(buf, "WEBP", save_all=True, append_images=frames[1:], duration=im.info.get("duration", 100), loop=0, quality=q, alpha_quality=45, method=4)
    frames[0].save(one, "WEBP", quality=86, method=6)
    return buf.getvalue(), one.getvalue()


# ---------------------------------------------------------------- hero

def typed(x, y, size):
    """> Welcome to my GitHub profile_   typed out, held, typed again."""
    cw = width("M", size, "mono")
    line = "Welcome to my GitHub profile"
    x1 = x + cw * 1.45
    svg = (f'<path d="M{n(x)} {n(y - size * .62)}l{n(size * .42)} {n(size * .3)}-{n(size * .42)} {n(size * .3)}" fill="none" stroke="{LIME}" stroke-width="{n(size * .14)}" stroke-linecap="round" stroke-linejoin="round"/>'
           f'<g clip-path="url(#ty)">{rich(x1, y, [("Welcome", LIME), (line[7:], WHITE)], size, "mono")}</g>'
           f'<g class="cur"><rect class="bl" x="{n(x1 + cw * len(line))}" y="{n(y + 1)}" width="{n(cw * .85)}" height="{n(size * .11)}" fill="{WHITE}"/></g>')
    full, k = cw * len(line), len(line)
    defs = f'<clipPath id="ty"><rect class="ty" x="{n(x1)}" y="{n(y - size * 1.2)}" width="{n(full)}" height="{n(size * 1.8)}"/></clipPath>'
    css = (f".ty{{animation:ty 9s infinite;transform-origin:{n(x1)}px 0}}@keyframes ty{{0%{{transform:scaleX(0);animation-timing-function:steps({k},end)}}26%,96%{{transform:scaleX(1)}}97%,100%{{transform:scaleX(0)}}}}"
           f".cur{{animation:cur 9s infinite}}@keyframes cur{{0%{{transform:translateX(-{n(full)}px);animation-timing-function:steps({k},end)}}26%,96%{{transform:none}}97%,100%{{transform:translateX(-{n(full)}px)}}}}"
           ".bl{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}")
    return svg, defs, css


def name_defs(pid, x0, y0, x1, y1):
    return (f'<linearGradient id="{pid}w" gradientUnits="objectBoundingBox" x2="0" y2="1"><stop stop-color="#FFFFFF"/><stop offset=".55" stop-color="#F1F2F7"/><stop offset="1" stop-color="#C9CBD6"/></linearGradient>'
            f'<linearGradient id="{pid}g" gradientUnits="objectBoundingBox" x2="0" y2="1"><stop stop-color="#A8F765"/><stop offset="1" stop-color="#6CDD3C"/></linearGradient>'
            f'<linearGradient id="{pid}s" gradientUnits="userSpaceOnUse" x1="0" x2="40" y1="0" y2="8"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')


def slashes(x, y, h, color=LIME):
    w, s = h * .62, h * .52
    one = lambda dx: f'<path class="sl" style="animation-delay:{dx / 100:.2f}s" d="M{n(x + dx)} {n(y + h)}l{n(s)}-{n(h)}h{n(w)}l-{n(s)} {n(h)}z" fill="{color}"/>'
    return one(0) + one(h * .92)


def pane(p, x, y, w, h, skew, lines, size, edge1, edge2, delay, tx=8, ty=None):
    """Floating glass sign."""
    g = p.id()
    defs = (f'<linearGradient id="{g}" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{edge1}"/><stop offset=".4" stop-color="#5B6773" stop-opacity=".5"/><stop offset="1" stop-color="{edge2}"/></linearGradient>'
            f'<linearGradient id="{g}f" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#1B252C" stop-opacity=".72"/><stop offset="1" stop-color="#070B0F" stop-opacity=".62"/></linearGradient>')
    ty = ty or (h - (len(lines) - 1) * size * 1.35) / 2 + size * .36
    body = (rrect(0, 0, w, h, 4, fill=f"url(#{g}f)", stroke=f"url(#{g})", stroke_width="1.1") + rrect(2.4, 2.4, w - 4.8, h - 4.8, 2.6, fill="none", stroke="#9FB4C4", stroke_opacity=".13", stroke_width=".6")
            + f'<path d="M{n(w * .62)} {n(h * .16)}h{n(w * .26)}M{n(w * .7)} {n(h * .24)}h{n(w * .18)}M{n(w * .62)} {n(h * .84)}h{n(w * .2)}" stroke="#7E96A6" stroke-opacity=".28" stroke-width=".7"/>'
            + "".join(text(tx, ty + i * size * 1.35, t, size, "body", WHITE) for i, t in enumerate(lines)))
    p.add(f'<g class="fl" style="animation-delay:-{delay}s"><g transform="translate({n(x)} {n(y)}) skewY({skew})">{body}</g></g>', (x - 4, y - 24, w + 8, h + 48), defs, FLOAT)


def crystal(p, name, x, y, s, delay):
    import base64
    p.add(f'<g class="fl" style="animation-delay:-{delay}s;animation-duration:7.5s"><image x="{n(x)}" y="{n(y)}" width="{s}" height="{s}" href="data:image/webp;base64,{base64.b64encode(art(name)).decode()}"/></g>', (x, y - 4, s, s + 8), "", FLOAT)


def pill(p, x, y, w, h, ic, label, size, box=None):
    s = h * .46
    tw = width(label, size)
    x0 = x + (w - s - 7 - tw) / 2
    mark = icon(ic, x0, y + (h - s) / 2, s, WHITE, 1.8) if ic != "linkedin" else rrect(x0, y + (h - s) / 2, s, s, 2.6, fill="#4AA3F5") + icon(ic, x0 + s * .14, y + (h - s * .72) / 2, s * .72, "#07121D")
    if ic == "linkedin":
        mark = icon("linkedin", x0, y + (h - s) / 2, s, "#4AA3F5")
    p.add(rrect(x, y, w, h, h / 2, fill="#0A0D11", fill_opacity=".72", stroke="#8A939B", stroke_opacity=".55", stroke_width=".9")
          + rrect(x, y, w, h, h / 2, fill="none", stroke=LIME, stroke_width="1.3", stroke_linecap="round", pathLength="1000", stroke_dasharray="90 910", **{"class": "mo run", "style": "animation-duration:5s"})
          + mark + text(x0 + s + 7, y + h / 2 + size * .36, label, size, "body", WHITE), box or (x - 2, y - 2, w + 4, h + 4), "",
          ".run{animation:run 9s linear infinite}@keyframes run{to{stroke-dashoffset:-1000}}")


def twinkles(p, spots):
    p.add("".join(f'<circle class="tw" style="animation-delay:-{i * .7:.1f}s" cx="{x}" cy="{y}" r="{r}" fill="#fff"/>' for i, (x, y, r) in enumerate(spots)), (0, 0, p.w, 205), "",
          ".tw{animation:tw 4.2s ease-in-out infinite}@keyframes tw{0%,100%{opacity:.9}50%{opacity:.12}}")


def hero_desktop(p):
    from PIL import Image
    p.backdrop(Image.open(os.path.join(ART, "hero.webp")).convert("RGB"), 0, 0, 900, 275, 90)
    p.picture(art("hero-loop"), 504, 0, 370, 212, still=art("hero-loop-still"))
    twinkles(p, [(238, 12, .7), (331, 18, .55), (402, 8, .7), (468, 26, .5), (492, 118, .6), (878, 116, .7), (440, 164, .5), (889, 9, .6), (420, 202, .6)])
    p.add(*(lambda t: (t[0], (225, 20, 260, 22), t[1], t[2]))(typed(228, 38, 11.4)))
    k, sz, x, y = 1.13, 34.9, 227, 83
    w1 = width("Prithwiraj", sz, "name") * k
    first, last = text(x, y, "Prithwiraj", sz, "name", "url(#nw)", stretch=k), text(x + w1 + 9, y, "Das", sz, "name", "url(#ng)", stretch=k)
    end = x + w1 + 9 + width("Das", sz, "name") * k
    clip = f'<clipPath id="nc">{text(x, y, "Prithwiraj", sz, "name", "#fff", stretch=k)}{text(x + w1 + 9, y, "Das", sz, "name", "#fff", stretch=k)}</clipPath>'
    p.add(first + last + f'<g class="mo" clip-path="url(#nc)"><rect class="sh" x="{x - 60}" y="{y - 40}" width="40" height="60" fill="url(#ns)" transform="translate({x - 60} 0)"/></g>', (x - 2, y - 45, end - x + 4, 62),
          name_defs("n", x, y - 34, end, y) + clip, f".sh{{animation:sh 7s ease-in-out infinite}}@keyframes sh{{0%,35%{{transform:translateX({x - 60}px)}}75%,100%{{transform:translateX({n(end + 30)}px)}}}}")
    p.add(slashes(227, 102, 14.5) + text(262, 115.5, "AI Full-Stack Engineer", 17.4, "role", WHITE, track=30), (225, 98, 270, 28), "",
          ".sl{animation:sl 2.8s ease-in-out infinite}@keyframes sl{50%{opacity:.45}}")
    p.add(text(228, 149, TAGLINE[0], 11.2, "body", "#DDE2E6") + rich(228, 166.5, TAGLINE[1], 11.2), (226, 136, 276, 42))
    pane(p, 507, 22, 62, 66, 9, ["Build", "Innovate", "Scale"], 10.8, MINT, "#7F8C98", 0)
    pane(p, 508, 160, 71, 38, 7, ["Full-Stack", "Development"], 9.4, "#54D6A0", "#6E7B86", 2.4, 6.5)
    pane(p, 812, 37, 80, 48, -13, ["Multi-Agent", "Systems"], 10.6, "#6E7B86", ORANGE, 1.3)
    pane(p, 812, 168, 74, 34, -11, ["Applied AI"], 11.6, "#3DDC84", "#8A95A3", 3.6)
    crystal(p, "crystal-gem", 592, 8, 25, 1)
    crystal(p, "crystal-hex", 787, 8, 14, 3)
    crystal(p, "crystal-cube", 846, 104, 25, 2)
    # comet
    p.add('<g class="mo co"><path d="M0 0L46-16" stroke="url(#cm)" stroke-width="1.2" stroke-linecap="round"/><circle r="1.9" fill="#A9F0DA"/></g>', (420, 100, 110, 100),
          '<linearGradient id="cm" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="46" y2="-16"><stop stop-color="#8FE6CB"/><stop offset="1" stop-color="#8FE6CB" stop-opacity="0"/></linearGradient>',
          ".co{animation:co 8s ease-in infinite}@keyframes co{0%,62%{transform:translate(535px,112px);opacity:0}70%{opacity:1}92%{opacity:.8}100%{transform:translate(420px,152px);opacity:0}}")
    for x, w, ic, t in ((228, 74, "github", "GitHub"), (311, 80, "linkedin", "LinkedIn"), (400, 82, "globe", "Portfolio")):
        pill(p, x, 217, w, 28, ic, t, 11.6)


# ---------------------------------------------------------------- panels (shared by both layouts)

def head(p, x, y, ic, color, title, size=15, filled=False, isz=17):
    p.add(icon(ic, x, y - isz * .78, isz, color, 2, color if filled else "none") + text(x + isz + 10, y, title, size, "bold", WHITE), (x, y - isz, isz + 14 + width(title, size, "bold"), isz + 6))


def about(p, x, y, w, h, size=12.2, lead=17.2):
    p.panel(x, y, w, h, a="#63E0A0", corner="tl", run=LIME, dur=10)
    head(p, x + 14, y + 27, "user", LIME, "About Me", 15.5, True)
    svg, yy = para(x + 14, y + 50, ABOUT, w - 26, size, lead, fill="#E3E7EA", hot={"AI Full-Stack Engineer": LIME})
    p.add(svg, (x + 14, y + 38, w - 26, yy - y - 50))
    yy = y + h - 74
    p.add(f'<path d="M{n(x + 14)} {n(yy)}h{n(w - 28)}" stroke="#fff" stroke-opacity=".12" stroke-width=".8"/><path class="gl" d="M{n(x + 14)} {n(yy)}h34" stroke="#D7E85A" stroke-width="1.3" stroke-linecap="round"/>', (x + 14, yy - 2, w - 28, 4), "",
          f".gl{{animation:gl 7s ease-in-out infinite}}@keyframes gl{{0%,100%{{transform:none}}50%{{transform:translateX({n(w - 62)}px)}}}}")
    cw = [.35, .34, .31]
    cx = x + 14
    for i, (ic, col, big, small) in enumerate(NUMBERS):
        c = (w - 26) * cw[i]
        if i:
            p.add(f'<path d="M{n(cx - 7)} {n(yy + 13)}v36" stroke="#fff" stroke-opacity=".16" stroke-width=".8"/>', (cx - 8, yy + 13, 2, 36))
        p.add(f'<g class="bob" style="animation-delay:-{i * .8}s">{icon(ic, cx, yy + 14, 14, col, 2, col if ic == "zap" else "none")}</g>' + text(cx + 18, yy + 27, big, 15.2, "bold", "#FFE9D6" if ic == "rocket" else WHITE), (cx, yy + 10, c - 8, 22), "",
              ".bob{animation:bob 2.8s ease-in-out infinite}@keyframes bob{50%{transform:translateY(-1.6px)}}")
        p.add(text(cx, yy + 43, small, 8.7, "body", SOFT), (cx, yy + 33, c, 14))
        cx += c
    p.add(text(x + 14, y + h - 10, "Self-reported, from professional work", 7.8, "body", DIM), (x + 14, y + h - 19, w - 28, 12))


def tag(p, ic, x, y, s, rot, color, delay):
    p.add(f'<g class="fl" style="animation-delay:-{delay}s;animation-duration:5s"><g transform="translate({n(x)} {n(y)}) rotate({rot})">{rrect(0, 0, s, s, 4, fill="#0D131C", fill_opacity=".92", stroke=color, stroke_opacity=".55", stroke_width=".9")}{icon(ic, s * .22, s * .22, s * .56, color, 2)}</g></g>', (x - s, y - s, s * 3, s * 3), "", FLOAT)


def building(p, x, y, w, h, artbox, textw, stack_title=True):
    p.panel(x, y, w, h, a="#5E7FD8", corner="br", run=SKY, dur=11)
    g = p.id()
    ax, ay, aw = artbox
    p.add(f'<ellipse cx="{n(ax + aw / 2)}" cy="{n(ay + aw * .62)}" rx="{n(aw * .62)}" ry="{n(aw * .42)}" fill="url(#{g})"/>', (x + 2, y + 2, w - 4, h - 4), f'<radialGradient id="{g}"><stop stop-color="#2B57E0" stop-opacity=".34"/><stop offset="1" stop-color="#2B57E0" stop-opacity="0"/></radialGradient>')
    p.picture(AGENTS[0], ax, ay, aw, aw, still=AGENTS[1])
    tag(p, "bot", ax + aw * .17, ay + aw * .05, 23, 14, SKY, .5)
    tag(p, "code-xml", ax + aw * .72, ay + aw * .10, 23, 16, "#FFA45C", 2)
    tag(p, "chart-line", ax + aw * .83, ay + aw * .31, 23, 18, "#57D3E8", 3.4)
    head(p, x + 14, y + 27, "target", LIME, "Currently Building", 13.6)
    title, sub, body, tech = BUILDING
    p.add(text(x + 14, y + 54, title + " –", 16, "bold", WHITE) + text(x + 14, y + 73, sub, 14.6, "bold", WHITE), (x + 14, y + 40, textw, 38))
    svg, yy = para(x + 14, y + 94, body, textw, 11.4, 15.8, fill="#D3DADF")
    p.add(svg, (x + 14, y + 82, textw, yy - y - 92))
    svg, yy = chips(x + 14, yy - 4, tech, 9.8, textw)
    p.add(svg, (x + 14, y + 100, textw, 90))
    by = y + h - 39
    p.add(rrect(x + 14, by, 116, 26, 13, fill="#0B120B", stroke=LIME, stroke_width="1.4", **{"class": "cta"}) + text(x + 28, by + 17, "Explore Project", 11, "bold", WHITE) + arrow(x + 114, by + 13, 8, LIME, cls="nudge"), (x + 10, by - 4, 126, 34), "",
          NUDGE + ".cta{animation:cta 2.8s ease-in-out infinite}@keyframes cta{50%{stroke-opacity:.45}}")


def brand(key, cx, cy, s):
    f = lambda **k: icon(key, cx - s / 2, cy - s / 2, s, **k)
    if key == "nextjs":
        return f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(s / 2)}" fill="#0D1014" stroke="#fff" stroke-opacity=".22" stroke-width=".7"/>' + icon(key, cx - s / 2, cy - s / 2, s, "#FFFFFF")
    if key == "groq":
        return f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(s / 2)}" fill="#F4513B"/>' + icon(key, cx - s * .34, cy - s * .34, s * .68, "#FFFFFF")
    if key == "more":
        return "".join(f'<circle cx="{n(cx + d)}" cy="{n(cy)}" r="1.7" fill="#8E97AE"/>' for d in (-6.5, 0, 6.5))
    tint = {"langgraph": "#A9DCC9", "openai": "#E9E4F2", "github": "#FFFFFF", "gee": "#5A9BFF", "powerbi": "#F2B90F", "excel": "#27A768", "flask": "#E6EDF2"}.get(key)
    return f(color=tint)


def tech(p, x, y, w, h, cols, items, isz=22, size=9.2, top=48, pitch=None):
    p.panel(x, y, w, h, a="#54C98F", corner="tl", run=MINT, dur=12)
    head(p, x + 14, y + 27, "layers", LIME, "Tech Stack", 15, True)
    cw = (w - 10) / cols
    rows = math.ceil(len(items) / cols)
    ph = pitch or (h - top - 6) / rows
    for i, (key, label) in enumerate(items):
        cx, cy = x + 5 + cw * (i % cols + .5), y + top + ph * (i // cols) + isz / 2
        two = label.split("|")
        t = text(cx, cy + isz / 2 + 11.5, two[0], size, "body", "#DDE2E6", "middle") if len(two) == 1 else text(cx, cy + isz / 2 + 9.2, two[0], size * .86, "body", "#DDE2E6", "middle") + text(cx, cy + isz / 2 + 17.4, two[1], size * .86, "body", "#DDE2E6", "middle")
        p.add(f'<g class="pop" style="animation-delay:{i * .16 - 4:.2f}s;transform-origin:{n(cx)}px {n(cy)}px">{brand(key, cx, cy, isz)}</g>' + t, (cx - cw / 2, cy - isz / 2, cw, ph), "",
              ".pop{animation:pop 6s ease-in-out infinite}@keyframes pop{0%,14%,100%{transform:scale(1)}7%{transform:scale(1.2)}}")


def project(p, i, x, y, w, h, pic, wide=False):
    key, title, body, tech_, lit, corner = PROJECTS[i]
    p.panel(x, y, w, h, 10, a=lit, corner=corner, run=lit, dur=8 + i, fill=("#0C1218", "#070A0E"))
    c = p.id()
    if wide:
        iw, ih = 130, h - 2
        # picture fills the left part of the card
        ph = ih
        pw = ph * 480 / 290
        p.items[-1][2]
        p.add("", (x, y, 1, 1), f'<clipPath id="{c}"><path d="M{n(x + 11)} {n(y + 1)}h{n(iw - 11)}v{n(ih)}h-{n(iw - 11)}a10 10 0 0 1-10-10v-{n(ih - 20)}a10 10 0 0 1 10-10z"/></clipPath><linearGradient id="{c}f" x1="0" x2="1"><stop offset=".62" stop-color="#0A0F14" stop-opacity="0"/><stop offset="1" stop-color="#0A0F14"/></linearGradient>')
        p.picture(pic[0], x + 1 - (pw - iw) / 2, y + 1, pw, ph, f'clip-path="url(#{c})"', pic[1])
        p.add(f'<rect x="{n(x + 1)}" y="{n(y + 1)}" width="{iw + 1}" height="{n(ih)}" fill="url(#{c}f)" clip-path="url(#{c})"/>', (x, y, iw, h))
        tx, ty, tw = x + iw + 10, y + 25, w - iw - 22
    else:
        ih, iw = 83, w - 2                       # every card shows the same height of picture
        pw = max(iw, ih * 480 / 290)
        ph = pw * 290 / 480
        p.add("", (x, y, 1, 1), f'<clipPath id="{c}"><path d="M{n(x + 1)} {n(y + 11)}a10 10 0 0 1 10-10h{n(w - 22)}a10 10 0 0 1 10 10v{n(ih - 10)}h-{n(w - 2)}z"/></clipPath><linearGradient id="{c}l"><stop stop-color="{lit}" stop-opacity=".1"/><stop offset=".5" stop-color="#9FD0FF" stop-opacity=".7"/><stop offset="1" stop-color="{lit}" stop-opacity=".1"/></linearGradient>')
        p.picture(pic[0], x + 1 - (pw - iw) / 2, y + 1, pw, ph, f'clip-path="url(#{c})"', pic[1])
        p.add(f'<rect x="{n(x + 1)}" y="{n(y + 1 + ih)}" width="{n(w - 2)}" height=".8" fill="url(#{c}l)"/>', (x, y, w, h))
        tx, ty, tw = x + 11, y + ih + 19, w - 19
    ts = 12.6 if not wide else 14
    while width(title, ts, "bold") > tw:
        ts -= .2
    p.add(text(tx, ty, title, ts, "bold", WHITE), (tx, ty - 12, tw, 16))
    svg, yy = para(tx, ty + 16, body, tw, 10.4 if not wide else 11.4, 13.6 if not wide else 15, fill="#CBD2D7")
    p.add(svg, (tx, ty + 4, tw, yy - ty - 16))
    svg, _ = chips(tx, yy - 5, tech_, 9.2 if not wide else 9.8, tw + 6, 6.5, 16, 4)
    p.add(svg, (tx, yy - 6, tw + 6, 40))
    lx = x + w - 11
    p.add(text(lx - 14, y + h - 12, "View Project", 10.4 if not wide else 11.2, "bold", LIME, "end") + arrow(lx - 9.5, y + h - 15.8, 8, LIME, cls="nudge"), (x + w * .3, y + h - 26, w * .7, 22), "", NUDGE)


def capabilities(p, x, y, w, h, gx, gy, gs, size=10.8, first=50, pitch=None, sat=54):
    p.panel(x, y, w, h, a="#54C98F", corner="tl", fill=("#080D12", "#04070A"))
    g = p.id()
    p.add(f'<path d="M{n(x + w * .32)} {n(y + h - 1)}l{n(w * .10)}-13 {n(w * .06)} 5 {n(w * .09)}-16 {n(w * .08)} 8 {n(w * .07)}-10 {n(w * .10)} 12 {n(w * .07)}-6 {n(w * .11)} 9v12H{n(x + w * .32)}z" clip-path="url(#{g}c)" fill="#0B1016" stroke="#35506B" stroke-opacity=".5" stroke-width=".6"/>'
          f'<circle cx="{n(gx + gs / 2)}" cy="{n(gy + gs / 2)}" r="{n(gs * .72)}" fill="url(#{g})"/>', (x + 2, y + h * .3, w - 4, h * .7 - 1), f'<clipPath id="{g}c">{rrect(x + 1, y + 1, w - 2, h - 2, 11)}</clipPath><radialGradient id="{g}"><stop stop-color="#2F86D8" stop-opacity=".42"/><stop offset="1" stop-color="#2F86D8" stop-opacity="0"/></radialGradient>')
    glo = GLOBE[0]
    cx, cy, R = gx + gs / 2, gy + gs / 2, gs * .4
    c = p.id()
    ring = lambda rx, ry, rot, col, op, dash, dur, cls: f'<ellipse class="{cls}" cx="{n(cx)}" cy="{n(cy)}" rx="{n(rx)}" ry="{n(ry)}" transform="rotate({rot} {n(cx)} {n(cy)})" fill="none" stroke="{col}" stroke-opacity="{op}" stroke-width=".9" pathLength="100" {dash}/>'
    p.add(f'<clipPath id="{c}">{rrect(x + 1, y + 1, w - 2, h - 2, 11)}</clipPath><clipPath id="{c}d" clip-path="url(#{c})"><circle cx="{n(cx)}" cy="{n(cy)}" r="{n(R * 1.012)}"/></clipPath>', (gx, gy, gs, gs))
    p.add(f'<g clip-path="url(#{c})"><circle class="halo" cx="{n(cx)}" cy="{n(cy)}" r="{n(R * 1.03)}" fill="none" stroke="#6CC4FF" stroke-width="{n(R * .16)}" stroke-opacity=".10"/><circle cx="{n(cx)}" cy="{n(cy)}" r="{n(R * 1.015)}" fill="none" stroke="#6CC4FF" stroke-width="{n(R * .07)}" stroke-opacity=".22"/></g>', (cx - R * 1.2, cy - R * 1.2, R * 2.4, R * 2.4), "",
          ".halo{animation:halo 4s ease-in-out infinite}@keyframes halo{50%{stroke-opacity:.24}}")
    p.picture(glo, gx, gy, gs, gs, f'clip-path="url(#{c}d)"', GLOBE[1])
    p.add(f'<g clip-path="url(#{c})">' + ring(R * 1.36, R * .74, -24, "#5C8FC0", ".35", "", 0, "") + ring(R * 1.36, R * .74, -24, "#FFB45A", "1", 'stroke-dasharray="16 84" stroke-linecap="round"', 0, "mo orb") + ring(R * 1.22, R * 1.05, 40, "#4F82B5", ".25", "", 0, "")
          + ring(R * 1.22, R * 1.05, 40, "#7FD0FF", ".9", 'stroke-dasharray="7 93" stroke-linecap="round"', 0, "mo orb2") + "</g>", (cx - R * 1.5, cy - R * 1.5, R * 3, R * 3), "",
          ".orb{animation:orb 7s linear infinite}.orb2{animation:orb 11s linear infinite reverse}@keyframes orb{to{stroke-dashoffset:-100}}")
    import base64
    sx, sy = min(gx + gs * .3, x + w - sat - 2), gy - sat * .62
    p.add(f'<g class="fl" style="animation-duration:8s"><image x="{n(sx)}" y="{n(sy)}" width="{sat}" height="{sat}" href="data:image/webp;base64,{base64.b64encode(art("satellite")).decode()}"/></g>'
          f'<path class="beam mo" d="M{n(sx + sat * .44)} {n(sy + sat * .62)}L{n(cx + R * .1)} {n(cy - R * .75)}" stroke="#8FD6FF" stroke-width=".9" stroke-dasharray="2 4"/>', (sx, sy, sat, sat + 14), "", FLOAT + ".beam{animation:beam 1.4s linear infinite}@keyframes beam{to{stroke-dashoffset:-12}}")
    head(p, x + 14, y + 27, "shield", LIME, "Engineering Capabilities", 14.4)
    p.add(icon("zap", x + 18.6, y + 17.6, 7.8, LIME, 2, LIME), (x + 14, y + 10, 18, 20))
    ph = pitch or (h - first - 8) / len(CAPS)
    for i, (ic, t) in enumerate(CAPS):
        yy = y + first + ph * i + ph * .3
        p.add(f'<g class="tick" style="animation-delay:{i * .35 - 3:.2f}s">{icon(ic, x + 15, yy - 9.6, 13, LIME, 2)}</g>' + text(x + 35, yy + 1, t, size, "body", "#E6EAED"), (x + 14, yy - 11, width(t, size) + 24, 16), "",
              ".tick{animation:tick 5.6s ease-in-out infinite}@keyframes tick{0%,18%,100%{opacity:1}9%{opacity:.3}}")


def certs(p, x, y, w, h, split, size=9.7, tsize=12.3):
    p.panel(x, y, w, h, a="#FFB057", corner="tl", run=AMBER, dur=11)
    head(p, x + 13, y + 25, "trophy", AMBER, "Certifications & Education", tsize, False, 15.5)
    gap = (h - 40) / 3
    for i, (a, b, col) in enumerate(CERTS):
        yy = y + 47 + gap * i
        p.add(f'<circle cx="{n(x + 20)}" cy="{n(yy + 1)}" r="6" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-width="1"/><path class="tick" style="animation-delay:-{i * 1.4}s" d="M{n(x + 17.2)} {n(yy + 1.2)}l2 2 3.6-4" fill="none" stroke="{col}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>'
              + text(x + 32, yy, a, size, "body", WHITE) + text(x + 32, yy + 12, b, size * .88, "body", DIM), (x + 13, yy - 10, split - 20, 26), "",
              ".tick{animation:tick 5.6s ease-in-out infinite}@keyframes tick{0%,18%,100%{opacity:1}9%{opacity:.3}}")
    ex = x + split
    p.add(f'<path d="M{n(ex - 10)} {n(y + 16)}v{n(h - 32)}" stroke="#fff" stroke-opacity=".14" stroke-width=".8"/>', (ex - 11, y + 14, 2, h - 28))
    p.add(icon("graduation-cap", ex, y + 13, 18, WHITE, 1.9), (ex, y + 10, 20, 22))
    yy, size = y + 47, size * .93
    for t, f, c in (("B.Tech", "bold", WHITE), ("Computer Science", "body", WHITE), ("UEM, Jaipur", "body", SOFT)):
        p.add(text(ex, yy, t, size, f, c), (ex, yy - 10, 100, 14))
        yy += 13.6
    p.add(text(ex, yy + 9, "Minor in", size, "body", SOFT) + text(ex, yy + 22.6, "Cybersecurity", size, "body", WHITE), (ex, yy - 2, 100, 30))


def signature(p, x, y, w, h, size, tx, ty, icons, iy, isz=17, two=False):
    p.panel(x, y, w, h, a="#C98A62", corner="bl", fill=("#0A0C0F", "#06080A"))
    p.add(f'<path d="M{n(x + 1)} {n(y + h - 24)}c20-10 34-2 50-8s20 12 38 10 24 10 44 12 20 6 30 9h-150a12 12 0 0 1-12-12z" fill="#15110F" stroke="#7A5742" stroke-opacity=".45" stroke-width=".6"/>', (x, y + h - 38, 165, 38))
    a, b = "Let's Build Something ", "Amazing Together!"
    svg = f'<g transform="rotate(-6 {n(tx)} {n(ty)})">' + text(tx, ty, a, size, "script", WHITE) + (text(tx + width(a, size, "script") * .32, ty + size * .98, b, size, "script", LIME) if two else text(tx + width(a, size, "script"), ty, b, size, "script", LIME)) + "</g>"
    full = width(a, size, "script") * 1.2 if two else width(a + b, size, "script")
    ty += size * .9 if two else 0
    p.add(svg, (tx - 2, ty - size * 2 - full * .11, full + 6, size * 2.6 + full * .11))
    p.add(f'<path class="sw" d="M{n(tx + 118)} {n(ty + 5)}C{n(tx + 80)} {n(ty + 7)} {n(tx + 45)} {n(ty + 16)} {n(tx + 14)} {n(ty + 30)}m7.4-7.8-7.4 7.8 9.6-.8" fill="none" stroke="{LIME}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" pathLength="100"/>', (tx + 10, ty + 2, 112, 32), "",
          ".sw{stroke-dasharray:100;animation:sw 7s ease-in-out infinite}@keyframes sw{0%{stroke-dashoffset:100}22%,90%{stroke-dashoffset:0;opacity:1}100%{stroke-dashoffset:0;opacity:0}}")
    sg = "— Prithwiraj Das"
    p.add(text(icons[0][1] - isz / 2 - 12, iy + 4, sg, 10.8, "body", "#E3E7EA", "end"), (icons[0][1] - isz / 2 - 14 - width(sg, 10.8), iy - 8, width(sg, 10.8) + 4, 18))
    for ic, cx in icons:
        mark = icon(ic, cx - isz / 2, iy - isz / 2, isz, WHITE) if ic != "mail" else rrect(cx - isz / 2, iy - isz * .39, isz, isz * .78, 2, fill=WHITE) + f'<path d="M{n(cx - isz * .40)} {n(iy - isz * .25)}l{n(isz * .40)} {n(isz * .32)} {n(isz * .40)}-{n(isz * .32)}" fill="none" stroke="#0A0D10" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
        p.add(f'<g class="bob" style="animation-delay:-{(cx % 7) * .4:.1f}s">{mark}</g>', (cx - isz / 2, iy - isz / 2 - 2, isz, isz + 4), "", ".bob{animation:bob 2.8s ease-in-out infinite}@keyframes bob{50%{transform:translateY(-1.6px)}}")


# ---------------------------------------------------------------- pages

ROWS = dict(r2=275, r3=541, cards=582, r4=816, end=950)     # y of each row on the desktop page
GLOWS = [(0, 330, 230, "#2E5C8E", .42), (0, 760, 260, "#C8602A", .34), (900, 330, 200, "#2A4F7C", .30), (900, 860, 240, "#8A5638", .36), (470, 275, 300, "#7A4A2E", .16), (330, 950, 260, "#A5521F", .14)]


def desktop():
    R = ROWS
    p = Page(900, R["end"], GLOWS)
    hero_desktop(p)
    p.add(f'<path d="M0 274.6h900" stroke="url(#hl)" stroke-width=".9"/>', (0, 274, 900, 1), '<linearGradient id="hl"><stop stop-color="#6E8FB5" stop-opacity=".5"/><stop offset=".3" stop-color="#FFB27A" stop-opacity=".45"/><stop offset=".7" stop-color="#9FD0FF" stop-opacity=".6"/><stop offset="1" stop-color="#6E8FB5" stop-opacity=".2"/></linearGradient>')
    y2, h2 = R["r2"] + 8, R["r3"] - R["r2"] - 12
    about(p, 8, y2, 240, h2, 13.1, 19.4)
    building(p, 256, y2, 352, h2, (256 + 170, y2 + 38, 180), 176)
    tech(p, 616, y2, 276, h2, 5, STACK, 22, 9, 45)
    y3 = R["r3"] + 4
    p.panel(8, y3, 600, R["r4"] - y3 - 4, a="#4E6B8A", corner="tl", fill=("#070B10", "#05080B"), alpha=.8)
    head(p, 22, y3 + 25, "star", AMBER, "Featured Projects", 15.5, True)
    p.add(text(578, y3 + 25, "View All Projects", 11.4, "body", MINT, "end") + arrow(583, y3 + 21.2, 9, MINT, cls="nudge"), (470, y3 + 10, 126, 22), "", NUDGE)
    pics = [shrink(k[0], 290, 54) for k in PROJECTS]
    for i, (cx, cw) in enumerate(((16, 142), (166, 136), (310, 145), (463, 137))):
        project(p, i, cx, R["cards"] - 2, cw, R["r4"] - R["cards"] - 10, pics[i])
    capabilities(p, 616, y3, 276, R["r4"] - y3 - 4, 796, y3 + 106, 142, 10.1, 47, None, 58)
    y4, h4 = R["r4"] + 4, R["end"] - R["r4"] - 12
    certs(p, 319, y4, 307, h4, 221)
    signature(p, 634, y4, 258, h4, 25, 648, y4 + 41, [("github", 792), ("linkedin", 828), ("mail", 866)], y4 + 101, 17, True)

    D, t = os.path.join(OUT, "desktop"), {}
    cut = lambda name, x, y, w, h, label: t.__setitem__(name, p.tile(os.path.join(D, name + ".svg"), x, y, w, h, label))
    cut("hero", 0, 0, 900, 212, "Prithwiraj Das, AI Full-Stack Engineer")
    for name, x, w, lab in (("hero-left", 0, 225, ""), ("btn-github", 225, 81, "GitHub"), ("btn-linkedin", 306, 90, "LinkedIn"), ("btn-portfolio", 396, 90, "Portfolio"), ("hero-right", 486, 414, "")):
        cut(name, x, 212, w, 63, lab)
    cut("about", 0, R["r2"], 252, R["r3"] - R["r2"], "About Me")
    cut("building", 252, R["r2"], 360, R["r3"] - R["r2"], "Currently Building: Omnivra")
    cut("tech", 612, R["r2"], 288, R["r3"] - R["r2"], "Tech Stack")
    hh = R["cards"] - R["r3"] - 4
    cut("projects-title", 0, R["r3"], 441, hh, "Featured Projects")
    cut("projects-all", 441, R["r3"], 171, hh, "View all projects")
    cut("capabilities-top", 612, R["r3"], 288, hh, "")
    yc, hc = R["r3"] + hh, R["r4"] - R["r3"] - hh
    for i, (x, w) in enumerate(((0, 162), (162, 144), (306, 153), (459, 153))):
        cut("project-" + PROJECTS[i][0], x, yc, w, hc, PROJECTS[i][1])
    cut("capabilities", 612, yc, 288, hc, "Engineering Capabilities")
    h = R["end"] - R["r4"]
    cut("certs", 315, R["r4"], 315, h, "Certifications and Education")
    cut("sign", 630, R["r4"], 144, h, "Let us build something amazing together")
    for name, x, w in (("sign-github", 774, 36), ("sign-linkedin", 810, 36), ("sign-mail", 846, 54)):
        cut(name, x, R["r4"], w, h, name[5:])
    return t


def mobile():
    from PIL import Image
    D, t = os.path.join(OUT, "mobile"), {}
    W = 360

    def page(h, glows=()):
        return Page(W, h, glows)

    def cut(p, name, x, y, w, h, label):
        t[name] = p.tile(os.path.join(D, name + ".svg"), x, y, w, h, label)
    # hero: figure and name on top, the machine below, buttons as three tiles
    p = page(476)
    im = Image.open(os.path.join(ART, "hero.webp")).convert("RGB")
    k = 1.0
    p.backdrop(im.crop((980, 0, 1780, 550)), -20, 188, 400, 275, 86)
    p.picture(art("hero-loop"), 2, 188, 370, 212, still=art("hero-loop-still"))
    g = '<linearGradient id="mf" gradientUnits="userSpaceOnUse" x1="0" y1="186" x2="0" y2="216"><stop stop-color="#04070A"/><stop offset="1" stop-color="#04070A" stop-opacity="0"/></linearGradient>'
    p.add('<rect x="-2" y="186" width="364" height="32" fill="url(#mf)"/>', (0, 186, 360, 32), g)
    left = im.crop((0, 0, 480, 520))
    mask = Image.new("L", left.size, 255)
    px = mask.load()
    for yy in range(left.height):
        for xx in range(left.width):
            px[xx, yy] = int(255 * min(1, max(0, (478 - xx) / 90)) * min(1, max(0, (518 - yy) / 90)))
    dark = Image.new("RGB", left.size, (4, 7, 10))
    dark.paste(left, (0, 0), mask)
    p.backdrop(dark, 0, 0, 180, 195, 88)
    p.add(*(lambda a: (a[0], (150, 14, 210, 22), a[1], a[2]))(typed(152, 32, 9.6)))
    p.add(text(151, 74, "Prithwiraj", 37, "name", "url(#nw)", stretch=1.09) + text(151, 110, "Das", 37, "name", "url(#ng)", stretch=1.09), (150, 40, 210, 76), name_defs("n", 0, 0, 1, 1))
    p.add(slashes(151, 124, 12) + text(180, 135, "AI Full-Stack Engineer", 13.6, "role", WHITE, track=14), (150, 120, 210, 20), "", ".sl{animation:sl 2.8s ease-in-out infinite}@keyframes sl{50%{opacity:.45}}")
    p.add(text(152, 158, TAGLINE[0], 11.6, "body", SOFT) + rich(152, 174, [("Building software that ", SOFT)], 11.6) + rich(152, 190, TAGLINE[1][1:], 11.6), (150, 146, 210, 50))
    pane(p, 6, 214, 62, 58, 8, ["Build", "Innovate", "Scale"], 10.4, MINT, "#7F8C98", 0)
    pane(p, 5, 352, 72, 38, 6, ["Full-Stack", "Development"], 10.2, "#54D6A0", "#6E7B86", 2.4, 6.5)
    pane(p, 282, 224, 74, 44, -11, ["Multi-Agent", "Systems"], 10.6, "#6E7B86", ORANGE, 1.3)
    pane(p, 284, 366, 70, 30, -9, ["Applied AI"], 11, "#3DDC84", "#8A95A3", 3.6)
    crystal(p, "crystal-gem", 92, 200, 22, 1)
    crystal(p, "crystal-hex", 268, 200, 13, 3)
    bw = W * .32
    for i, (ic, lab) in enumerate((("github", "GitHub"), ("linkedin", "LinkedIn"), ("globe", "Portfolio"))):
        x = W * .02 + bw * i
        pill(p, x + 4, 428, bw - 8, 36, ic, lab, 13)
    cut(p, "hero", 0, 0, W, 418, "Prithwiraj Das, AI Full-Stack Engineer")
    cut(p, "hero-left", 0, 418, W * .02, 58, "")
    for i, nme in enumerate(("btn-github", "btn-linkedin", "btn-portfolio")):
        cut(p, nme, W * .02 + bw * i, 418, bw, 58, nme[4:])
    cut(p, "hero-right", W * .98, 418, W * .02, 58, "")

    p = page(238, [(0, 40, 200, "#2E5C8E", .4)])
    about(p, 6, 5, 348, 228, 13.6, 19)
    cut(p, "about", 0, 0, W, 238, "About Me")
    p = page(272, [(360, 200, 200, "#2A4F7C", .3)])
    building(p, 6, 5, 348, 262, (182, 52, 176), 176)
    cut(p, "building", 0, 0, W, 272, "Currently Building: Omnivra")
    p = page(282, [(0, 200, 200, "#2E5C8E", .3)])
    tech(p, 6, 5, 348, 272, 5, STACK, 27, 10.6, 48)
    cut(p, "tech", 0, 0, W, 282, "Tech Stack")

    p = page(44)
    head(p, 14, 29, "star", AMBER, "Featured Projects", 16, True)
    p.add(text(334, 29, "View All", 12.4, "body", MINT, "end") + arrow(339, 25, 9, MINT, cls="nudge"), (270, 12, 84, 24), "", NUDGE)
    cut(p, "projects-title", 0, 0, W * .7, 44, "Featured Projects")
    cut(p, "projects-all", W * .7, 0, W * .3, 44, "View all projects")
    for i, pr in enumerate(PROJECTS):
        p = page(152, [(0, 150, 200, "#C8602A", .2)])
        project(p, i, 6, 4, 348, 144, shrink(pr[0], 380, 52), True)
        cut(p, "project-" + pr[0], 0, 0, W, 152, pr[1])
    p = page(282, [(360, 250, 220, "#8A5638", .25)])
    capabilities(p, 6, 5, 348, 272, 206, 96, 180, 12, 50, None, 74)
    cut(p, "capabilities", 0, 0, W, 282, "Engineering Capabilities")
    p = page(160, [(0, 160, 200, "#C8602A", .25)])
    certs(p, 6, 5, 348, 150, 252, 11, 14)
    cut(p, "certs", 0, 0, W, 160, "Certifications and Education")
    p = page(150, [(360, 80, 200, "#8A5638", .3)])
    signature(p, 6, 5, 348, 138, 23.4, 20, 72, [("github", 252), ("linkedin", 288), ("mail", 326)], 118, 19)
    cut(p, "sign", 0, 0, W * .65, 150, "Let us build something amazing together")
    for nme, x, w in (("sign-github", .65, .1), ("sign-linkedin", .75, .1), ("sign-mail", .85, .15)):
        cut(p, nme, W * x, 0, W * w, 150, nme[5:])
    with open(os.path.join(D, "blank.svg"), "w") as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1" viewBox="0 0 1 1"/>')
    return t


if __name__ == "__main__":
    GLOBE, AGENTS = shrink("globe", 270, 42), shrink("agents", 380, 56)
    for label, tiles in (("desktop", desktop()), ("mobile", mobile())):
        print(label, sum(tiles.values()) // 1024, "KB", {k: v // 1024 for k, v in tiles.items()})
