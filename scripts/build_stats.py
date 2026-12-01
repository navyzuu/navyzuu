#!/usr/bin/env python3
"""Builds the language bars (assets/langs-dark.svg, langs-light.svg) and fills the stats block in README.md.
Needs GITHUB_TOKEN or GH_TOKEN. Usage: python scripts/build_stats.py [login]"""
import datetime, json, os, re, sys, urllib.request
from collections import Counter
from xml.sax.saxutils import escape
from design import THEMES, write

LOGIN = sys.argv[1] if len(sys.argv) > 1 else "navyzuu"
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
QUERY = """query($login:String!){user(login:$login){followers{totalCount}
repositories(ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false,first:100){totalCount nodes{stargazerCount primaryLanguage{name}}}
contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""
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


def days_of(u):
    cal = u["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [d for w in cal for d in w["contributionDays"]]


def streaks(days):
    today = datetime.date.today().isoformat()
    longest = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] > 0 else 0
        longest = max(longest, run)
    cur, seq = 0, [d for d in days if d["date"] <= today]
    if seq and seq[-1]["contributionCount"] == 0:
        seq = seq[:-1]          # today may not have a contribution yet
    for d in reversed(seq):
        if d["contributionCount"] > 0:
            cur += 1
        else:
            break
    return cur, longest


def heat_svg(u, t):
    weeks = u["contributionsCollection"]["contributionCalendar"]["weeks"]
    counts = sorted(d["contributionCount"] for w in weeks for d in w["contributionDays"] if d["contributionCount"] > 0)
    def level(c):
        if c == 0 or not counts:
            return 0
        q = counts.index(c) / len(counts)
        return 1 if q < .25 else 2 if q < .5 else 3 if q < .75 else 4
    ops = [None, .28, .5, .75, 1]
    cell, gap = 15, 3
    w = len(weeks) * (cell + gap) - gap
    out = ""
    for i, wk in enumerate(weeks):
        for j, d in enumerate(wk["contributionDays"]):
            lv = level(d["contributionCount"])
            fill = t["line"] if lv == 0 else t["text"]
            op = "" if lv == 0 else f' fill-opacity="{ops[lv]}"'
            out += f'<rect x="{i * (cell + gap)}" y="{j * (cell + gap)}" width="{cell}" height="{cell}" rx="3" fill="{fill}"{op}/>'
    h = 7 * (cell + gap) - gap
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="Contribution calendar for the last year, {u["contributionsCollection"]["contributionCalendar"]["totalContributions"]} contributions">{out}</svg>')


def markdown(u, top, total):
    stars = sum(r["stargazerCount"] for r in u["repositories"]["nodes"])
    contrib = u["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    langs = ", ".join(f"{n} {round(100 * c / total)}%" for n, c in top)
    cur, longest = streaks(days_of(u))
    rows = [
        "| Original repos | Contributions, last year | Stars | Followers | Current streak | Longest streak |",
        "|:--:|:--:|:--:|:--:|:--:|:--:|",
        f"| **{u['repositories']['totalCount']}** | **{contrib}** | **{stars}** | **{u['followers']['totalCount']}** | **{cur} days** | **{longest} days** |",
        "",
        '<picture><source media="(prefers-color-scheme: dark)" srcset="assets/heat-dark.svg">'
        '<img src="assets/heat-light.svg" width="100%" alt="Contribution calendar for the last year"></picture>',
        "",
        '<picture><source media="(prefers-color-scheme: dark)" srcset="assets/langs-dark.svg">'
        '<img src="assets/langs-light.svg" width="100%" alt="Languages by repository count"></picture>',
        "",
        f"<sub>Languages by number of repositories: {langs}. Calendar: the stronger the square, the more contributions that day.</sub>",
    ]
    return NL.join(rows)


if __name__ == "__main__":
    u = fetch()
    top, total = top_langs(u)
    for name, t in THEMES.items():
        write(f"langs-{name}.svg", bar_svg(top, total, t))
        write(f"heat-{name}.svg", heat_svg(u, t))
    readme = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "README.md")
    text = open(readme, encoding="utf-8").read()
    if START in text:
        block = START + NL + markdown(u, top, total) + NL + END
        text = re.sub(re.escape(START) + ".*?" + re.escape(END), lambda m: block, text, count=1, flags=re.S)
        with open(readme, "w", encoding="utf-8", newline=NL) as f:
            f.write(text)
    print("updated language bars and README stats block")
