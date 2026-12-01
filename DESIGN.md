# Design direction

Profile README for Navyz Abdillah Zikhav, a student working on phishing and malware detection and on small web apps. Readers are recruiters, lecturers and collaborators who give it a few seconds. The job of the page: show what he builds and let them open a project.

## Decisions, with reasons

- **One accent, coral.** Used only where something is flagged or changes: the lookalike domain in the banner, the shield, the test samples, the crossed-out shortcut, the slider, the timer arc, the crescent, the cut-out outline. Everything else is neutral, so the coral reads as "look here". Matches the subject: detection.
- **Dark and light, both.** Each image has a dark and a light version and GitHub picks by the visitor's theme. Neither is a default; the dark one suits security work, the light one is for readers on a light setting.
- **Display type: Bricolage Grotesque 700 (OFL), embedded.** A grotesque with a little character, readable at small sizes. Only the characters used are embedded (11 KB). Body copy is native text in the visitor's own font so it stays readable on phones.
- **Illustration, not icon tiles.** Each project has a drawing of what it actually does (a flagged page, a split of test samples, a restored USB folder, a before/after photo, a V60 with a timer, a mosque arch, a cut-out silhouette). One coral element per drawing.
- **Text is text.** Titles, descriptions and links are real markdown so they scale, wrap and can be selected on a phone. Images carry only the art and the header.
- **One motion.** The banner scans the link once, then the verdict appears. It stops for reduced-motion visitors and the final state is the default.
- **No** gradient text, background grid, glow, glass, view counters, or badge walls.

## Tokens

| | Dark | Light |
|---|---|---|
| background | `#0f1220` | `#f4f6fb` |
| surface | `#171b2e` | `#ffffff` |
| line | `#2b3050` | `#d3d9e8` |
| text | `#eef0f7` | `#12162a` |
| muted | `#9aa3c0` | `#4a5470` |
| accent | `#ff6b6b` | `#cf3535` |

Muted text on background is 4.5:1 or better in both themes. Radius: 12 on tiles, 16 on banners. No shadows.

## Rebuild

`python scripts/build_assets.py` draws the header, illustrations and README banners. `python scripts/build_stats.py` draws the stats panel and runs daily in `.github/workflows/daily-quote.yml`.
