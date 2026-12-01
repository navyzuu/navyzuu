#!/usr/bin/env python3
"""Builds assets/stats.svg from the GitHub API. Needs GITHUB_TOKEN (or GH_TOKEN). Usage: python scripts/build_stats.py [login]"""
import json, os, sys, urllib.request
from collections import Counter
from xml.sax.saxutils import escape

LOGIN = sys.argv[1] if len(sys.argv) > 1 else "navyzuu"
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "stats.svg")
PANEL, EDGE, TEXT, MUTED = "#121830", "#242c52", "#f2f4fb", "#a3acce"
SERIF = "Georgia, 'Iowan Old Style', 'Times New Roman', serif"
SANS = "'Segoe UI', system-ui, -apple-system, Roboto, sans-serif"
COLORS = ["#5ce1ff", "#a78bfa", "#ff7a7a", "#ffb454", "#6ee7a8", "#7e88b0"]

QUERY = """query($login:String!){user(login:$login){followers{totalCount}
repositories(ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false,first:100){totalCount nodes{stargazerCount primaryLanguage{name}}}
contributionsCollection{contributionCalendar{totalContributions}}}}"""


def fetch():
    if not TOKEN:
        sys.exit("Set GITHUB_TOKEN or GH_TOKEN")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json", "User-Agent": "profile-stats"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        sys.exit(f"GraphQL error: {data['errors']}")
    return data["data"]["user"]


def build(u):
    repos = u["repositories"]["nodes"]
    stars = sum(r["stargazerCount"] for r in repos)
    langs = Counter(r["primaryLanguage"]["name"] for r in repos if r["primaryLanguage"])
    top = langs.most_common(5)
    rest = sum(langs.values()) - sum(c for _, c in top)
    if rest > 0:
        top.append(("Other", rest))
    total = sum(c for _, c in top) or 1
    nums = [
        (u["repositories"]["totalCount"], "original repositories"),
        (u["contributionsCollection"]["contributionCalendar"]["totalContributions"], "contributions in the last year"),
        (stars, "total stars"),
        (u["followers"]["totalCount"], "followers"),
    ]
    def lines(label):
        a, _, b = label.partition(" ")
        return a, b

    big = "".join(
        f'<text class="n" x="{40 + i * 150}" y="74">{n}</text>'
        f'<text class="l" x="{40 + i * 150}" y="98">{escape(lines(label)[0])}</text>'
        + (f'<text class="l" x="{40 + i * 150}" y="116">{escape(lines(label)[1])}</text>' if lines(label)[1] else "")
        for i, (n, label) in enumerate(nums)
    )
    x, bar, legend = 660, "", ""
    for i, (name, c) in enumerate(top):
        w = 300 * c / total
        bar += f'<rect x="{x:.1f}" y="52" width="{max(w - 2, 2):.1f}" height="14" rx="3" fill="{COLORS[i % len(COLORS)]}"/>'
        x += w
        ly = 94 + (i // 2) * 20
        lx = 660 + (i % 2) * 160
        legend += (
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{COLORS[i % len(COLORS)]}"/>'
            f'<text class="g" x="{lx + 16}" y="{ly}">{escape(name)} {round(100 * c / total)}%</text>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 156" width="1000" height="156" role="img" aria-labelledby="t">
<title id="t">GitHub numbers for {escape(LOGIN)}: {nums[0][0]} public repositories, {nums[1][0]} contributions in the last year, {nums[2][0]} stars, {nums[3][0]} followers. Languages by repository count.</title>
<style>.n{{font:700 38px {SERIF};fill:{TEXT}}}.l{{font:400 13px {SANS};fill:{MUTED}}}.g{{font:400 13px {SANS};fill:{MUTED}}}.h{{font:600 13px {SANS};fill:{MUTED}}}</style>
<rect width="1000" height="156" rx="14" fill="{PANEL}"/><rect x=".5" y=".5" width="999" height="155" rx="13.5" fill="none" stroke="{EDGE}"/>
{big}
<text class="h" x="660" y="38">Languages, by number of repositories</text>
{bar}{legend}
</svg>
"""


if __name__ == "__main__":
    svg = build(fetch())
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("wrote", os.path.abspath(OUT))
