"""The shared look: Poppins embedded in every SVG, exact text widths, gradients and themes.

GitHub renders README images with ``<img>``, which cannot load outside fonts, so each SVG carries
small WOFF2 subsets of Poppins (SIL OFL 1.1, ``assets/fonts/OFL.txt``). That keeps the cards
identical on macOS, Windows and Linux.
"""

import base64
import json
from functools import cache
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
FALLBACK = "-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"
FONTS = {"600": "poppins-600-latin.woff2", "800": "poppins-800-numbers.woff2"}
THEMES = ("light", "dark")

# Brand accents. Teal is the projects' frame; orange and slate come from the WarlockCode logo.
TEAL = "#14b8a6"
ORANGE = "#fdac36"
SLATE = "#363e48"


@cache
def _font(weight):
    return base64.b64encode((ASSETS / "fonts" / FONTS[weight]).read_bytes()).decode()


@cache
def _metrics():
    return json.loads((ASSETS / "fonts" / "metrics.json").read_text(encoding="utf-8"))


def text_width(text, size, weight="600", spacing=0.0):
    """Rendered width of ``text`` in Poppins, from the subset's advance widths (no kerning)."""
    font = _metrics()[weight]
    fallback = font["advance"].get("M", font["em"] * 0.7)
    units = sum(font["advance"].get(ch, fallback) for ch in text)
    return units * size / font["em"] + spacing * len(text)


def style(numbers=True):
    """``<style>`` with the embedded fonts. Classes: ``l`` labels (600), ``n`` numbers (800)."""
    faces = [("Showcase600", "600")] + ([("Showcase800", "800")] if numbers else [])
    rules = "".join(
        f"@font-face{{font-family:{name};src:url(data:font/woff2;base64,{_font(weight)}) "
        "format('woff2')}"
        for name, weight in faces
    )
    rules += f".l{{font-family:Showcase600,{FALLBACK};font-weight:600}}"
    rules += f".n{{font-family:Showcase800,{FALLBACK};font-weight:800}}"
    return f"<style>{rules}</style>"


def gradient(gid, colors, vertical=False):
    x2, y2 = ("0", "1") if vertical else ("1", "0")
    start, end = colors
    return (
        f'<linearGradient id="{gid}" x1="0" y1="0" x2="{x2}" y2="{y2}">'
        f'<stop offset="0" stop-color="{start}"/><stop offset="1" stop-color="{end}"/>'
        "</linearGradient>"
    )


def glow(blur=2.4):
    return (
        '<filter id="glow" x="-10%" y="-20%" width="120%" height="140%">'
        f'<feGaussianBlur stdDeviation="{blur}"/></filter>'
    )


def file_name(kind, theme=None, lang="en"):
    """``pypi-dark.svg`` for English, ``pypi-dark-es.svg`` for Spanish, ``linkedin.svg``."""
    parts = [kind] + ([theme] if theme else []) + ([] if lang == "en" else [lang])
    return "-".join(parts) + ".svg"


def svg(width, height, title, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:g}" height="{height:g}" '
        f'viewBox="0 0 {width:g} {height:g}" role="img" aria-label="{title}">'
        f"<title>{title}</title>{body}</svg>\n"
    )
