#!/usr/bin/env python3
"""Draws the profile header, project illustrations and README banners (dark + light).
Run: python scripts/build_assets.py"""
import math, textwrap
from xml.sax.saxutils import escape
from design import THEMES, DISPLAY, SANS, MONO, font_face, write


def frame(t, body, w=360, h=220, title=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(title)}">'
            f'<rect width="{w}" height="{h}" rx="12" fill="{t["surface"]}"/>'
            f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="11.5" fill="none" stroke="{t["line"]}"/>{body}</svg>')


# ---- illustrations: neutral drawing, one coral element each -------------------------------
def art_phishguard(t):
    s = f'<rect x="40" y="34" width="280" height="152" rx="10" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="2"/>'
    s += f'<rect x="56" y="46" width="176" height="14" rx="7" fill="{t["line"]}"/>'
    for i, w in enumerate((200, 150, 184, 120)):
        s += f'<rect x="56" y="{80 + i * 18}" width="{w}" height="8" rx="4" fill="{t["line"]}"/>'
    s += (f'<path d="M262 90 l34 11 v28 c0 22-15 36-34 44 c-19-8-34-22-34-44 v-28 z" fill="{t["accent"]}"/>'
          f'<rect x="260" y="112" width="4.5" height="26" rx="2" fill="{t["bg"]}"/><circle cx="262.2" cy="148" r="3.2" fill="{t["bg"]}"/>')
    return s


def art_ttki(t):
    s, flagged_l = "", {(1, 0), (4, 1), (2, 3), (6, 2), (5, 4), (0, 2), (7, 3)}
    for gx, flagged in ((40, flagged_l), (208, {(c, r) for c in (5, 6, 7) for r in range(5)})):
        for c in range(8):
            for r in range(5):
                hot = (c, r) in flagged
                s += f'<circle cx="{gx + c * 16 + 8}" cy="{72 + r * 22}" r="6" fill="{t["accent"] if hot else t["line"]}"/>'
    s += f'<line x1="180" y1="56" x2="180" y2="176" stroke="{t["line"]}" stroke-width="2" stroke-dasharray="3 6"/>'
    return s


def art_shortcut(t):
    s = f'<rect x="48" y="74" width="150" height="82" rx="10" fill="none" stroke="{t["text"]}" stroke-width="3"/>'
    s += f'<rect x="198" y="96" width="36" height="38" rx="4" fill="none" stroke="{t["text"]}" stroke-width="3"/>'
    s += f'<rect x="208" y="105" width="5" height="8" fill="{t["text"]}"/><rect x="219" y="105" width="5" height="8" fill="{t["text"]}"/>'
    s += f'<path d="M72 138 v-38 h22 l7 8 h34 v30 z" fill="{t["line"]}" stroke="{t["muted"]}" stroke-width="2" stroke-linejoin="round"/>'
    s += f'<rect x="268" y="78" width="52" height="68" rx="5" fill="{t["bg"]}" stroke="{t["muted"]}" stroke-width="2.5"/>'
    s += f'<path d="M282 130 l16-18 m0 0 h-11 m11 0 v11" fill="none" stroke="{t["muted"]}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
    s += f'<line x1="258" y1="66" x2="332" y2="158" stroke="{t["accent"]}" stroke-width="5" stroke-linecap="round"/>'
    return s


def _mount(x):  # skyline height (px above bottom) shared by the blocky and smooth halves
    return max(0, 78 - abs(((x - 40) % 140) - 70) * 1.1) + 18


def art_snap(t):
    x0, y0, w, h, mid = 40, 30, 280, 160, 180
    s = f'<clipPath id="ph"><rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="8"/></clipPath><g clip-path="url(#ph)">'
    s += f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{t["bg"]}"/>'
    for c in range(7):                                  # blocky half (before)
        for r in range(8):
            cx, cy = x0 + c * 20 + 10, y0 + r * 20 + 10
            under = (y0 + h - cy) < _mount(cx)
            sun = math.hypot(cx - 96, cy - 74) < 22
            fill = t["muted"] if sun else (t["line"] if under else t["surface"])
            s += f'<rect x="{x0 + c * 20}" y="{y0 + r * 20}" width="20.5" height="20.5" fill="{fill}" shape-rendering="crispEdges"/>'
    s += f'<circle cx="256" cy="74" r="22" fill="{t["muted"]}"/>'   # smooth half (after)
    pts = " ".join(f"{x},{y0 + h - _mount(x):.1f}" for x in range(mid, x0 + w + 1, 4))
    s += f'<polygon points="{mid},{y0 + h} {pts} {x0 + w},{y0 + h}" fill="{t["line"]}"/></g>'
    s += (f'<line x1="{mid}" y1="{y0}" x2="{mid}" y2="{y0 + h}" stroke="{t["accent"]}" stroke-width="3"/>'
          f'<circle cx="{mid}" cy="110" r="11" fill="{t["accent"]}"/><path d="M175 110 l-4 -0 M185 110 l4 0" stroke="{t["bg"]}" stroke-width="2.5" stroke-linecap="round"/>')
    return s


def art_ngopi(t):
    s = f'<path d="M104 62 h124 l-28 72 h-68 z" fill="none" stroke="{t["text"]}" stroke-width="3" stroke-linejoin="round"/>'
    s += f'<line x1="96" y1="62" x2="236" y2="62" stroke="{t["text"]}" stroke-width="3" stroke-linecap="round"/>'
    s += f'<rect x="138" y="150" width="56" height="44" rx="6" fill="none" stroke="{t["text"]}" stroke-width="3"/>'
    s += f'<rect x="141" y="172" width="50" height="19" rx="3" fill="{t["line"]}"/>'
    s += f'<line x1="166" y1="134" x2="166" y2="146" stroke="{t["muted"]}" stroke-width="3" stroke-linecap="round"/>'
    cx, cy, r = 290, 112, 32                            # brew timer ring, coral = elapsed
    a0, a1 = -90, 110
    p = lambda a: (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
    (x1, y1), (x2, y2) = p(a0), p(a1)
    s += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["line"]}" stroke-width="7"/>'
    s += f'<path d="M{x1:.1f} {y1:.1f} A{r} {r} 0 1 1 {x2:.1f} {y2:.1f}" fill="none" stroke="{t["accent"]}" stroke-width="7" stroke-linecap="round"/>'
    return s


def art_masjid(t):
    s = f'<path d="M96 192 V112 a54 54 0 0 1 108 0 V192 z" fill="none" stroke="{t["text"]}" stroke-width="3" stroke-linejoin="round"/>'
    s += f'<path d="M118 192 V114 a32 32 0 0 1 64 0 V192" fill="none" stroke="{t["muted"]}" stroke-width="2.5"/>'
    s += f'<path d="M150 38 a17 17 0 1 0 17 22 a13 13 0 1 1 -17 -22 z" fill="{t["accent"]}"/>'
    for i, w in enumerate((70, 54, 62, 48, 66)):
        s += f'<rect x="240" y="{80 + i * 20}" width="{w}" height="9" rx="4.5" fill="{t["line"]}"/>'
    return s


def art_removebg(t):
    s = f'<clipPath id="cb"><rect x="40" y="30" width="140" height="160" rx="8"/></clipPath><g clip-path="url(#cb)">'
    for c in range(10):
        for r in range(12):
            if (c + r) % 2 == 0:
                s += f'<rect x="{40 + c * 14}" y="{30 + r * 14}" width="14" height="14" fill="{t["line"]}" shape-rendering="crispEdges"/>'
    s += '</g>'
    s += f'<rect x="180" y="30" width="140" height="160" fill="{t["bg"]}"/><rect x="180.5" y="30.5" width="139" height="159" fill="none" stroke="{t["line"]}"/>'
    sil = f'<circle cx="180" cy="92" r="26"/><path d="M120 190 c0-42 26-60 60-60 s60 18 60 60 z"/>'
    s += f'<g fill="{t["muted"]}">{sil}</g>'
    s += f'<g fill="none" stroke="{t["accent"]}" stroke-width="3" stroke-dasharray="7 6" transform="translate(-4 -2)">{sil}</g>'
    return s


ART = {
    "phishguard-extension": (art_phishguard, "Browser window with a flagged shield"),
    "ttki-phishing-detection": (art_ttki, "Two grids of samples: random split and per-domain split"),
    "shortcut-virus-cleaner": (art_shortcut, "USB drive with restored folder and a crossed-out shortcut"),
    "SnapConverter-GTAV": (art_snap, "Photo split between blocky and smooth halves"),
    "napuiss-ngopi": (art_ngopi, "V60 dripper above a glass with a brew timer ring"),
    "masjid-alishlah-sidowungu": (art_masjid, "Mosque arch with crescent and prayer time bars"),
    "remove-bg-classic": (art_removebg, "Silhouette cut out of a checkerboard background"),
}
TAGLINE = {
    "shortcut-virus-cleaner": "Clean shortcut worms off Windows and USB drives",
    "SnapConverter-GTAV": "GTA V Snapmatic to JPEG, in your browser",
    "napuiss-ngopi": "V60 coffee calculator and brew timer",
    "masjid-alishlah-sidowungu": "Website for a local mosque",
    "remove-bg-classic": "Remove photo backgrounds in the browser",
    "phishguard-extension": "Spots phishing and online-gambling pages",
    "ttki-phishing-detection": "Phishing URL detection research",
}


def header(t):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 300" width="1000" height="300" role="img" aria-labelledby="t d">
<title id="t">Navyz Abdillah Zikhav</title><desc id="d">I build tools that spot fake links, and web apps people can use. A sample link is scanned and its lookalike domain is flagged.</desc>
<defs><linearGradient id="beam" x1="0" x2="1"><stop offset="0" stop-color="{t['accent']}" stop-opacity="0"/><stop offset=".6" stop-color="{t['accent']}" stop-opacity=".35"/><stop offset="1" stop-color="{t['accent']}" stop-opacity="0"/></linearGradient>
<clipPath id="pill"><rect x="40" y="176" width="920" height="84" rx="14"/></clipPath></defs>
<style>{font_face()}
.name{{font:700 66px {DISPLAY};fill:{t['text']};letter-spacing:-1px}}
.tag{{font:400 24px {SANS};fill:{t['muted']}}}
.url{{font:500 36px {MONO};fill:{t['text']}}}
.dim{{fill:{t['muted']}}}
.bad{{fill:{t['accent']};font-weight:700;animation:flag 2.6s ease-out both}}
.beam{{animation:sweep 1.9s cubic-bezier(.2,.6,.2,1) .5s both}}
.verdict{{animation:show .5s ease-out 2.4s both}}.verdict text{{font:600 20px {SANS};fill:{t['accent']}}}
@keyframes sweep{{from{{transform:translateX(-170px)}}to{{transform:translateX(1000px)}}}}
@keyframes flag{{0%,60%{{fill:{t['text']}}}100%{{fill:{t['accent']}}}}}
@keyframes show{{from{{opacity:0}}to{{opacity:1}}}}
@media (prefers-reduced-motion:reduce){{.bad,.beam,.verdict{{animation:none}}.beam{{display:none}}}}</style>
<rect width="1000" height="300" rx="16" fill="{t['bg']}"/><rect x=".5" y=".5" width="999" height="299" rx="15.5" fill="none" stroke="{t['line']}"/>
<text class="name" x="40" y="84">Navyz Abdillah Zikhav</text>
<text class="tag" x="40" y="128">I build tools that spot fake links, and web apps people can use.</text>
<rect x="40" y="176" width="920" height="84" rx="14" fill="{t['surface']}" stroke="{t['line']}"/>
<text class="url" x="68" y="229"><tspan class="dim">https://</tspan><tspan>login.</tspan><tspan class="bad">bca-akun.top</tspan><tspan class="dim">/verify</tspan></text>
<g clip-path="url(#pill)"><rect class="beam" x="0" y="176" width="170" height="84" fill="url(#beam)"/></g>
<g class="verdict"><circle cx="752" cy="218" r="6" fill="{t['accent']}"/><text x="768" y="225">lookalike domain</text></g>
<text x="40" y="162" font-family="{SANS}" font-size="15" fill="{t['muted']}">Sample link, as a detector reads it</text>
</svg>
"""


def banner(t, slug):
    fn, alt = ART[slug]
    title = slug
    size = 54 if len(title) < 18 else 42 if len(title) < 25 else 36
    inner = fn(t)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 240" width="1000" height="240" role="img" aria-label="{escape(title)}: {escape(TAGLINE[slug])}">
<style>{font_face()}.h{{font:700 {size}px {DISPLAY};fill:{t['text']};letter-spacing:-.5px}}.s{{font:400 22px {SANS};fill:{t['muted']}}}</style>
<rect width="1000" height="240" rx="16" fill="{t['bg']}"/><rect x=".5" y=".5" width="999" height="239" rx="15.5" fill="none" stroke="{t['line']}"/>
<text class="h" x="40" y="112">{escape(title)}</text>
<text class="s" x="40" y="152">{escape(TAGLINE[slug])}</text>
<g transform="translate(600 10)">{inner}</g></svg>
"""


if __name__ == "__main__":
    n = 0
    for name, t in THEMES.items():
        write(f"header-{name}.svg", header(t)); n += 1
        for slug, (fn, alt) in ART.items():
            write(f"thumb-{slug}-{name}.svg", frame(t, fn(t), title=alt)); n += 1
            write(f"banners/{slug}-{name}.svg", banner(t, slug)); n += 1
    print("wrote", n, "svgs")
