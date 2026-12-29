"""GitHub Stats tile, drawn from the live GitHub API. Standard library only.

python build_stats.py LOGIN OUT_DIR   needs GITHUB_TOKEN (the built-in Actions token is enough)
Writes stats.svg and stats-mobile.svg. If the API fails nothing is written and the job stops,
so the last good picture stays online.
"""
import datetime as dt
import json
import os
import sys
import urllib.request

from svgkit import AMBER, DIM, LIME, SOFT, WHITE, Page, icon, n, rrect, text, width

LEVEL = {"NONE": "#10261A", "FIRST_QUARTILE": "#1F6A34", "SECOND_QUARTILE": "#2F9A41", "THIRD_QUARTILE": "#55CB4C", "FOURTH_QUARTILE": "#93F55A"}


def ask(query, **variables):
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query, "variables": variables}).encode(),
                                 {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json", "User-Agent": "profile-tiles"})
    with urllib.request.urlopen(req, timeout=30) as r:
        out = json.load(r)
    if out.get("errors"):
        raise SystemExit(f"GitHub API: {out['errors']}")
    return out["data"]["user"]


def fetch(login):
    now = ask("query($l:String!){user(login:$l){contributionsCollection{contributionYears contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel weekday}}}}}}", l=login)["contributionsCollection"]
    commits = 0
    for y in now["contributionYears"]:
        commits += ask("query($l:String!,$a:DateTime!,$b:DateTime!){user(login:$l){contributionsCollection(from:$a,to:$b){totalCommitContributions}}}",
                       l=login, a=f"{y}-01-01T00:00:00Z", b=f"{y}-12-31T23:59:59Z")["contributionsCollection"]["totalCommitContributions"]
    cal = now["contributionCalendar"]
    return commits, cal["totalContributions"], cal["weeks"]


def snake(p, x, y, pitch, cell, cols, rows, total):
    """A short snake that walks the calendar column by column."""
    pts = []
    for c in range(cols):
        for r in ((0, rows - 1) if c % 2 == 0 else (rows - 1, 0)):
            pts.append((c * pitch, r * pitch))
    dist = [0]
    for a, b in zip(pts, pts[1:]):
        dist.append(dist[-1] + abs(a[0] - b[0]) + abs(a[1] - b[1]))
    frames = "".join(f"{d / dist[-1] * 96:.2f}%{{transform:translate({n(a)}px,{n(b)}px)}}" for d, (a, b) in zip(dist, pts))
    step = total * .96 * pitch / dist[-1]
    body = "".join(f'<rect class="sn" style="animation-delay:{i * step * .8:.2f}s" x="{n(x + i * .28)}" y="{n(y + i * .28)}" width="{n(cell - i * .56)}" height="{n(cell - i * .56)}" rx="1.6" fill="{c}"/>'
                   for i, c in reversed(list(enumerate(("#F4FFE6", "#D9FFB0", "#C2FB86", "#A9F268", "#8EE052")))))
    p.add(f'<g class="mo">{body}</g>', (x - 2, y - 2, cols * pitch + 4, rows * pitch + 4), "",
          f".sn{{opacity:0;animation:sn {total}s linear infinite}}@keyframes sn{{{frames}0%{{opacity:0}}1.5%,95%{{opacity:1}}96%,100%{{opacity:0;transform:translate({n(pts[-1][0])}px,{n(pts[-1][1])}px)}}}}")
    return dist[-1], step


def draw(p, x, y, w, h, commits, total, weeks, gx, gy, pitch, cols, big=19, small=8.8, wide=False):
    p.panel(x, y, w, h, a="#FF9B45", corner="bl", run=AMBER, dur=10)
    p.add(icon("chart-column", x + 13, y + 12, 16, AMBER, 2.6) + text(x + 36, y + 25, "GitHub Stats", 13.2, "bold", WHITE), (x + 12, y + 8, 130, 22))
    c1, c2 = (x + 14, x + 86) if not wide else (x + 14, x + 118)
    y0 = y + 52
    p.add(text(c1, y0, "Total Commits", small, "body", SOFT) + text(c1, y0 + 25, f"{commits:,}", big, "bold", WHITE) + text(c1, y0 + 39, "all time, public", small * .82, "body", DIM), (c1, y0 - 12, 70, 56))
    p.add(f'<path d="M{n(c2 - 6)} {n(y0 - 10)}v52" stroke="#fff" stroke-opacity=".15" stroke-width=".8"/>', (c2 - 7, y0 - 12, 2, 56))
    p.add(text(c2, y0, "Contributions", small, "body", SOFT) + text(c2, y0 + 25, f"{total:,}", big, "bold", LIME) + text(c2, y0 + 39, "last 12 months", small * .82, "body", DIM), (c2, y0 - 12, 72, 56))
    cell, T = pitch * .80, 26
    length, step = snake(Page(1, 1), gx, gy, pitch, cell, cols, 7, T)
    out = []
    for c, wk in enumerate(weeks[-cols:]):
        for d in wk["contributionDays"]:
            r = d["weekday"]
            lit = d["contributionLevel"] != "NONE"
            steps = c * 7 + (r if c % 2 == 0 else 6 - r)
            extra = {"class": "ce", "style": f"animation-delay:{steps * step:.2f}s"} if lit else {}
            out.append(rrect(gx + c * pitch, gy + r * pitch, cell, cell, pitch * .18, fill=LEVEL[d["contributionLevel"]], **extra))
    css = f".ce{{animation:ce {T}s linear infinite}}@keyframes ce{{0%{{fill:#fff}}5%{{fill:#10261A}}16%,100%{{}}}}.wv{{animation:wv 5.2s ease-in-out infinite}}@keyframes wv{{0%{{transform:none}}70%,100%{{transform:translateX({n(cols * pitch + 40)}px)}}}}"
    p.add("".join(out), (gx, gy, cols * pitch, 7 * pitch), "", css)
    p.add(f'<g clip-path="url(#gc)"><rect class="mo wv" x="{n(gx - 36)}" y="{n(gy - 2)}" width="34" height="{n(7 * pitch + 4)}" fill="url(#gw)"/></g>', (gx, gy, cols * pitch, 7 * pitch),
          '<linearGradient id="gw"><stop stop-color="#7BFF6A" stop-opacity="0"/><stop offset=".6" stop-color="#7BFF6A" stop-opacity=".26"/><stop offset="1" stop-color="#7BFF6A" stop-opacity="0"/></linearGradient>'
          '<clipPath id="gc">' + "".join(rrect(gx + c * pitch, gy + r * pitch, cell, cell, pitch * .18) for c in range(cols) for r in range(7)) + "</clipPath>")
    snake(p, gx, gy, pitch, cell, cols, 7, T)
    first, last = (dt.date.fromisoformat(d) for d in (weeks[-cols]["contributionDays"][0]["date"], weeks[-1]["contributionDays"][-1]["date"]))
    ly = gy + 7 * pitch + 9
    p.add(text(gx, ly, f"{first:%b %Y}", 7.6, "body", DIM) + text(gx + cols * pitch - pitch * .2, ly, f"{last:%b %Y}", 7.6, "body", DIM, "end"), (gx, ly - 8, cols * pitch, 11))


if __name__ == "__main__":
    login, out = sys.argv[1], sys.argv[2]
    commits, total, weeks = fetch(login)
    label = f"GitHub Stats: {commits:,} public commits, {total:,} contributions in the last 12 months"
    from build_tiles import GLOWS, ROWS
    p = Page(900, ROWS["end"], GLOWS)
    y, h = ROWS["r4"] + 4, ROWS["end"] - ROWS["r4"] - 12
    draw(p, 8, y, 303, h, commits, total, weeks, 171, y + 46, 5.95, 22)
    p.tile(os.path.join(out, "stats.svg"), 0, ROWS["r4"], 315, ROWS["end"] - ROWS["r4"], label)
    m = Page(360, 196, [(0, 190, 220, "#C8602A", .3)])
    draw(m, 6, 5, 348, 186, commits, total, weeks, 20, 113, 9.35, 34, 22, 11, True)
    m.tile(os.path.join(out, "stats-mobile.svg"), 0, 0, 360, 196, label)
    print(label)
