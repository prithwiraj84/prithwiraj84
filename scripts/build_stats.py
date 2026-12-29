"""Draw the profile's activity card from the GitHub API. Standard library only.

    GITHUB_TOKEN=... python scripts/build_stats.py USERNAME OUT_DIR

Writes stats-dark.svg and stats-light.svg. Runs daily in .github/workflows/snake.yml, so
the README does not depend on any third-party statistics service. Only public data is read.
"""
import collections
import json
import os
import pathlib
import sys
import urllib.request

from svgkit import THEMES, bar_right, bar_up, document, line, rect, text, width

QUERY = """query($login:String!){user(login:$login){
  contributionsCollection{contributionCalendar{totalContributions weeks{firstDay contributionDays{contributionCount}}}}
  repositories(first:100,privacy:PUBLIC,ownerAffiliations:OWNER,isFork:false){totalCount nodes{
    languages(first:20,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}"""
W, H, PAD = 840, 432, 40
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"Bearer {token}", "User-Agent": "profile-readme-stats"})
    with urllib.request.urlopen(req, timeout=30) as r:
        reply = json.load(r)
    if reply.get("errors") or not (reply.get("data") or {}).get("user"):
        raise SystemExit(f"GitHub API error: {reply.get('errors')}")
    return reply["data"]["user"]


def summarise(user):
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = [(w["firstDay"], sum(d["contributionCount"] for d in w["contributionDays"])) for w in cal["weeks"]]
    size = collections.Counter()
    for repo in user["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            size[e["node"]["name"]] += e["size"]
    total = sum(size.values()) or 1
    top = [(name, 100 * n / total) for name, n in size.most_common(5)]
    return cal["totalContributions"], weeks, top, user["repositories"]["totalCount"]


def card(theme, total, weeks, langs, repos):
    c = THEMES[theme]
    b = [rect(0, 0, W, H, c["plate"])]

    # headline number and what it counts
    b += [text(f"{total:,}", PAD - 4, 112, 92, c["ink"], "sora700", track=-2),
          text("contributions", PAD, 152, 26, c["soft"]), text("in the last year", PAD, 184, 26, c["soft"])]

    # weekly columns, one hue; only the busiest week is marked
    left, right, base, top = PAD, 430, 352, 232
    step = (right - left) / len(weeks)
    peak = max(n for _, n in weeks) or 1
    marked = next(i for i, (_, n) in enumerate(weeks) if n == peak)
    b.append(line(left, base + 1, right, base + 1, c["line"]))
    for i, (_, n) in enumerate(weeks):
        if n:
            b.append(bar_up(left + i * step + 1, base, step - 2, max(3, (base - top) * n / peak),
                            c["live"] if i == marked else c["mark"]))
    mid = min(max(left + (marked + 0.5) * step, left + 60), right - 60)
    b.append(text(f"{peak} in one week", mid, top - 10, 20, c["ink"], "mono500", "middle"))
    for i in (0, len(weeks) - 1):
        y, m, _ = weeks[i][0].split("-")
        b.append(text(f"{MONTHS[int(m) - 1]} {y}", left if i == 0 else right, base + 36, 20, c["soft"], "mono500",
                      "start" if i == 0 else "end"))

    # languages, labelled bars
    x, span = 486, W - PAD - 486
    b.append(text("Code by language", x, 74, 26, c["ink"]))
    b.append(text(f"bytes, {repos} public repos", x, 104, 20, c["soft"], "mono500"))
    for i, (name, p) in enumerate(langs):
        y = 146 + i * 52
        label = name if width(name, 22) < span - 90 else name.split()[0]
        b += [text(label, x, y, 22, c["ink"]), text(f"{p:.0f}%" if p >= 1 else "under 1%", W - PAD, y, 20, c["soft"], "mono500", "end"),
              rect(x, y + 11, span, 8, c["line"], 4), bar_right(x, y + 11, max(8, span * p / 100), 8, c["mark"])]
    desc = (f"{total} contributions in the last year, busiest week {peak}. Languages by bytes across {repos} public "
            f"repositories: " + ", ".join(f"{n} {p:.0f}%" for n, p in langs) + ".")
    return document(W, H, "GitHub activity", desc, b)


def main():
    login, out = sys.argv[1], pathlib.Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    data = summarise(fetch(login, os.environ["GITHUB_TOKEN"]))
    for theme in THEMES:
        (out / f"stats-{theme}.svg").write_text(card(theme, *data), encoding="utf-8")
    print("stats:", data[0], "contributions,", data[3], "repos,", data[2])


if __name__ == "__main__":
    main()
