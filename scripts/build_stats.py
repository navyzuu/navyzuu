#!/usr/bin/env python3
"""Builds the language bars (assets/langs-dark.svg, langs-light.svg) and fills the stats block in README.md.
Needs GITHUB_TOKEN or GH_TOKEN. Usage: python scripts/build_stats.py [login]"""
import json, os, re, sys, urllib.request
from collections import Counter
from xml.sax.saxutils import escape
from design import THEMES, write

LOGIN = sys.argv[1] if len(sys.argv) > 1 else "navyzuu"
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
QUERY = """query($login:String!){user(login:$login){followers{totalCount}
repositories(ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false,first:100){totalCount nodes{stargazerCount primaryLanguage{name}}}
contributionsCollection{contributionCalendar{totalContributions}}}}"""
STEPS = [1, .72, .52, .38, .26, .16]   # languages share one hue, ranked by opacity
START, END = "<!-- STATS:START -->", "<!-- STATS:END -->"
NL = chr(10)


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


def top_langs(u):
    langs = Counter(r["primaryLanguage"]["name"] for r in u["repositories"]["nodes"] if r["primaryLanguage"])
    top = langs.most_common(5)
    rest = sum(langs.values()) - sum(c for _, c in top)
    if rest > 0:
        top.append(("Other", rest))
    return top, sum(c for _, c in top) or 1


def bar_svg(top, total, t):
    x, bar = 0, ""
    for i, (name, c) in enumerate(top):
        w = 1000 * c / total
        bar += f'<rect x="{x:.1f}" y="0" width="{max(w - 3, 3):.1f}" height="16" rx="4" fill="{t["text"]}" fill-opacity="{STEPS[i]}"/>'
        x += w
    label = ", ".join(f"{n} {round(100 * c / total)}%" for n, c in top)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 16" width="1000" height="16" role="img" '
            f'aria-label="Languages by repository count: {escape(label)}">{bar}</svg>')


def markdown(u, top, total):
    stars = sum(r["stargazerCount"] for r in u["repositories"]["nodes"])
    contrib = u["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    langs = ", ".join(f"{n} {round(100 * c / total)}%" for n, c in top)
    rows = [
        "| Original repositories | Contributions, last year | Stars | Followers |",
        "|:--:|:--:|:--:|:--:|",
        f"| **{u['repositories']['totalCount']}** | **{contrib}** | **{stars}** | **{u['followers']['totalCount']}** |",
        "",
        '<picture><source media="(prefers-color-scheme: dark)" srcset="assets/langs-dark.svg">'
        '<img src="assets/langs-light.svg" width="100%" alt="Languages by repository count"></picture>',
        "",
        f"<sub>Languages by number of repositories: {langs}.</sub>",
    ]
    return NL.join(rows)


if __name__ == "__main__":
    u = fetch()
    top, total = top_langs(u)
    for name, t in THEMES.items():
        write(f"langs-{name}.svg", bar_svg(top, total, t))
    readme = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "README.md")
    text = open(readme, encoding="utf-8").read()
    if START in text:
        block = START + NL + markdown(u, top, total) + NL + END
        text = re.sub(re.escape(START) + ".*?" + re.escape(END), lambda m: block, text, count=1, flags=re.S)
        with open(readme, "w", encoding="utf-8", newline=NL) as f:
            f.write(text)
    print("updated language bars and README stats block")
