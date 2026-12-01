"""Shared design tokens for the profile assets. See ../DESIGN.md."""
import base64, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")

# One accent (coral), used only where something is flagged or changed.
THEMES = {
    "dark":  dict(bg="#0f1220", surface="#171b2e", line="#2b3050", text="#eef0f7", muted="#9aa3c0", accent="#ff6b6b"),
    "light": dict(bg="#f4f6fb", surface="#ffffff", line="#d3d9e8", text="#12162a", muted="#4a5470", accent="#cf3535"),
}
DISPLAY = "'Bricolage Grotesque', 'Segoe UI', system-ui, sans-serif"
SANS = "'Segoe UI', system-ui, -apple-system, Roboto, sans-serif"
MONO = "Consolas, 'SF Mono', Menlo, 'DejaVu Sans Mono', monospace"


def font_face():
    with open(os.path.join(HERE, "fonts", "bricolage-grotesque-700.woff2"), "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    return ("@font-face{font-family:'Bricolage Grotesque';font-weight:700;"
            f"src:url(data:font/woff2;base64,{b64}) format('woff2')}}")


def write(rel, text):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
