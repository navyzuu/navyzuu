#!/usr/bin/env python3
"""Builds assets/stats-dark.svg and stats-light.svg from the GitHub API.
Needs GITHUB_TOKEN or GH_TOKEN. Usage: python scripts/build_stats.py [login]"""
import json, os, sys, urllib.request
from collections import Counter
from xml.sax.saxutils import escape
from design import THEMES, DISPLAY, SANS, font_face, write

LOGIN = sys.argv[1] if len(sys.argv) > 1 else "navyzuu"
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
QUERY = """query($login:String!){user(login:$login){followers{totalCount}
repositories(ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false,first:100){totalCount nodes{stargazerCount primaryLanguage{name}}}
contributionsCollection{contributionCalendar{totalContributions}}}}"""
STEPS = [1, .72, .52, .38, .26, .16]   # languages share one hue, ranked by opacity


def fetch():
    if not TOKEN:
        sys.exit("Set GITHUB_TOKEN or GH_TOKEN")
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json", "User-Agent": "profile-stats"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        sys.exit(f"GraphQL error: {data['errors']}")
    return data["data"]["user"]


def build(u, t):
    repos = u["repositories"]["nodes"]
    stars = sum(r["stargazerCount"] for r in repos)
    langs = Counter(r["primaryLanguage"]["name"] for r in repos if r["primaryLanguage"])
    top = langs.most_common(5)
    rest = sum(langs.values()) - sum(c for _, c in top)
    if rest > 0:
        top.append(("Other", rest))
    total = sum(c for _, c in top) or 1
    nums = [(u["repositories"]["totalCount"], "original", "repositories"),
            (u["contributionsCollection"]["contributionCalendar"]["totalContributions"], "contributions", "in the last year"),
            (stars, "total", "stars"), (u["followers"]["totalCount"], "followers", "")]
    big = ""
    for i, (n, a, b) in enumerate(nums):
        x = 40 + i * 152
        big += f'<text class="n" x="{x}" y="78">{n}</text><text class="l" x="{x}" y="102">{escape(a)}</text>'
        if b:
            big += f'<text class="l" x="{x}" y="121">{escape(b)}</text>'
    x, bar, legend = 664, "", ""
    for i, (name, c) in enumerate(top):
        w = 296 * c / total
        bar += f'<rect x="{x:.1f}" y="52" width="{max(w - 2, 2):.1f}" height="14" rx="3" fill="{t["text"]}" fill-opacity="{STEPS[i]}"/>'
        x += w
        lx, ly = 664 + (i % 2) * 160, 96 + (i // 2) * 20
        legend += (f'<rect x="{lx}" y="{ly - 9}" width="10" height="10" rx="2" fill="{t["text"]}" fill-opacity="{STEPS[i]}"/>'
                   f'<text class="g" x="{lx + 16}" y="{ly}">{escape(name)} {round(100 * c / total)}%</text>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 160" width="1000" height="160" role="img" aria-labelledby="t">
<title id="t">GitHub numbers for {escape(LOGIN)}: {nums[0][0]} original repositories, {nums[1][0]} contributions in the last year, {nums[2][0]} stars, {nums[3][0]} followers. Languages by repository count.</title>
<style>{font_face()}.n{{font:700 40px {DISPLAY};fill:{t['text']}}}.l{{font:400 14px {SANS};fill:{t['muted']}}}.g{{font:400 14px {SANS};fill:{t['muted']}}}.h{{font:600 14px {SANS};fill:{t['muted']}}}</style>
<rect width="1000" height="160" rx="14" fill="{t['bg']}"/><rect x=".5" y=".5" width="999" height="159" rx="13.5" fill="none" stroke="{t['line']}"/>
{big}<text class="h" x="664" y="38">Languages, by number of repositories</text>{bar}{legend}
</svg>
"""


if __name__ == "__main__":
    u = fetch()
    for name, t in THEMES.items():
        write(f"stats-{name}.svg", build(u, t))
    print("wrote stats-dark.svg, stats-light.svg")
