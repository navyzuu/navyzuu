#!/usr/bin/env python3
"""Generates assets/*.svg for the profile README. Run: python scripts/build_assets.py"""
import os, textwrap
from xml.sax.saxutils import escape

OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
os.makedirs(OUT, exist_ok=True)

INK, PANEL, EDGE = "#0c1022", "#121830", "#242c52"
TEXT, MUTED = "#f2f4fb", "#a3acce"
CORAL, VIOLET, CYAN = "#ff7a7a", "#a78bfa", "#5ce1ff"
SERIF = "Georgia, 'Iowan Old Style', 'Times New Roman', serif"
SANS = "'Segoe UI', system-ui, -apple-system, Roboto, sans-serif"
MONO = "Consolas, 'SF Mono', Menlo, 'DejaVu Sans Mono', monospace"


def write(name, svg):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)


def header():
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 330" width="1000" height="330" role="img" aria-labelledby="t d">
<title id="t">Navyz Abdillah Zikhav</title>
<desc id="d">Security-minded web developer. A sample link is scanned and its lookalike domain is flagged.</desc>
<defs>
<radialGradient id="glow" cx="88%" cy="0%" r="70%"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".28"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
<linearGradient id="beam" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".5" stop-color="{CYAN}" stop-opacity=".55"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>
<clipPath id="pill"><rect x="48" y="196" width="904" height="64" rx="14"/></clipPath>
</defs>
<style>
.name{{font:700 54px {SERIF};fill:{TEXT};letter-spacing:-.5px}}
.tag{{font:400 20px {SANS};fill:{MUTED}}}
.cap{{font:400 14px {SANS};fill:{MUTED}}}
.url{{font:500 26px {MONO};fill:#c9d1ee}}
.dim{{fill:#7e88b0}}
.bad{{fill:{CORAL};font-weight:700;animation:flag 2.6s ease-out both}}
.beam{{animation:sweep 1.9s cubic-bezier(.5,0,.3,1) .5s both}}
.verdict{{animation:show .5s ease-out 2.4s both}}
.verdict text{{font:600 15px {SANS};fill:{CORAL}}}
@keyframes sweep{{from{{transform:translateX(-140px)}}to{{transform:translateX(1000px)}}}}
@keyframes flag{{0%,60%{{fill:#c9d1ee}}100%{{fill:{CORAL}}}}}
@keyframes show{{from{{opacity:0}}to{{opacity:1}}}}
@media (prefers-reduced-motion:reduce){{.bad,.beam,.verdict{{animation:none}}.beam{{display:none}}}}
</style>
<rect width="1000" height="330" rx="20" fill="{INK}"/>
<rect width="1000" height="330" rx="20" fill="url(#glow)"/>
<rect x=".5" y=".5" width="999" height="329" rx="19.5" fill="none" stroke="{EDGE}"/>
<text class="name" x="48" y="92">Navyz Abdillah Zikhav</text>
<text class="tag" x="48" y="130">I build tools that spot fake links, and web apps people can use.</text>
<text class="cap" x="48" y="182">A link as the detector reads it (sample)</text>
<rect x="48" y="196" width="904" height="64" rx="14" fill="{PANEL}" stroke="{EDGE}"/>
<text class="url" x="72" y="238"><tspan class="dim">https://</tspan><tspan>login.</tspan><tspan class="bad">bca-akun.top</tspan><tspan class="dim">/verify</tspan></text>
<g clip-path="url(#pill)"><rect class="beam" x="0" y="196" width="140" height="64" fill="url(#beam)"/></g>
<g class="verdict"><circle cx="716" cy="228" r="5" fill="{CORAL}"/><text x="730" y="233">lookalike domain, flagged</text></g>
<text class="cap" x="48" y="298">Student at PENS Surabaya. Security and full-stack web.</text>
</svg>
"""


def panel(slug, title, stack, desc, info, accent, link_hint):
    lines = textwrap.wrap(desc, 104)
    iy = 82 + 24 * (len(lines) - 1) + 38
    h = iy + 24
    d = "".join(
        f'<text class="d" x="40" y="{82 + 24 * i}">{escape(l)}</text>' for i, l in enumerate(lines)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 {h}" width="1000" height="{h}" role="img" aria-labelledby="t">
<title id="t">{escape(title)}: {escape(desc)}</title>
<style>
.h{{font:700 27px {SERIF};fill:{TEXT}}}
.s{{font:400 14px {SANS};fill:#8791b8;text-anchor:end}}
.d{{font:400 16px {SANS};fill:{MUTED}}}
.i{{font:600 14px {SANS};fill:{accent}}}
</style>
<rect width="1000" height="{h}" rx="14" fill="{PANEL}"/>
<rect x=".5" y=".5" width="999" height="{h - 1}" rx="13.5" fill="none" stroke="{EDGE}"/>
<path d="M0 14a14 14 0 0 1 14-14h2v{h}h-2a14 14 0 0 1-14-14z" fill="{accent}"/>
<text class="h" x="40" y="46">{escape(title)}</text>
<text class="s" x="964" y="44">{escape(stack)}</text>
{d}
<text class="i" x="40" y="{iy}">{escape(info)}</text>
</svg>
"""


PROJECTS = [
    ("phishguard-extension", "phishguard-extension", "TypeScript, Manifest V3, WebAssembly",
     "Spots phishing and Indonesian online-gambling (judol) pages while you browse. The model runs on-device, so the pages you visit stay in your browser.",
     "Browser extension, MIT", CORAL),
    ("ttki-phishing-detection", "ttki-phishing-detection", "Python, Jupyter",
     "PENS semester 5 research on phishing URL detection. It tests how a random split and a per-domain split change the result, using URL-only features on the PhiUSIIL dataset.",
     "Research, course project", VIOLET),
    ("shortcut-virus-cleaner", "shortcut-virus-cleaner", "PowerShell",
     "Removes Windows shortcut worms, brings hidden USB files back to the drive root, and immunizes the PC against reinfection.",
     "MIT, with CI and a security policy", CORAL),
    ("snapconverter-gtav", "SnapConverter-GTAV", "Next.js, ONNX Runtime Web",
     "Turns GTA V Snapmatic photos into JPEG inside the browser. Nothing is uploaded, and an optional AI model upscales 4x on your own machine.",
     "Live demo: snap.napuiss.my.id", CYAN),
    ("napuiss-ngopi", "napuiss-ngopi", "Preact, Vite, PWA",
     "V60 coffee recipe calculator and brew timer. It installs like an app, works offline, and ships about 15 KB of JavaScript (gzip).",
     "Has tests, MIT", CYAN),
    ("masjid-alishlah-sidowungu", "masjid-alishlah-sidowungu", "React, Three.js, GSAP",
     "Website for a local mosque: live prayer times, study agenda, cash transparency and a donation flow. The content is demo data.",
     "Prototype", CYAN),
    ("remove-bg-classic", "remove-bg-classic", "Vanilla JS, Canvas API",
     "Removes photo backgrounds and resizes images in the browser, with an optional remove.bg API mode for cleaner cuts.",
     "Live demo: remove-bg-napuiss.vercel.app", CYAN),
]

if __name__ == "__main__":
    write("header.svg", header())
    for slug, title, stack, desc, info, accent in PROJECTS:
        write(f"p-{slug}.svg", panel(slug, title, stack, desc, info, accent, ""))
    print("wrote", 1 + len(PROJECTS), "svgs")
