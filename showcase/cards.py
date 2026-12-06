"""Download cards: a total pill and one card per registry.

Every image comes in a light and a dark theme (the README picks one with ``<picture>``) and in
each language the repository lists. The SVGs carry no timestamp, so they only change when a
number changes.
"""

from xml.sax.saxutils import escape

from icons import ICONS
from style import TEAL, glow, gradient, style, svg, text_width

REGISTRIES = {"pypi": "PyPI", "npm": "npm", "nuget": "NuGet"}
WORDS = {
    "en": {"downloads": "downloads", "total": "total downloads"},
    "es": {"downloads": "descargas", "total": "descargas totales"},
}
# Number gradients per registry: brighter on dark, deeper on light (large text, >= 3:1 on white).
NUMBER = {
    "dark": {
        "pypi": ("#2dd4bf", "#34d399"),
        "npm": ("#f87171", "#fb7185"),
        "nuget": ("#38bdf8", "#60a5fa"),
    },
    "light": {
        "pypi": ("#0d9488", "#059669"),
        "npm": ("#dc2626", "#e11d48"),
        "nuget": ("#0369a1", "#2563eb"),
    },
}
CARD = {
    "dark": {"bg": ("#10201f", "#0b1315"), "text": "#e2e8f0", "icon": "#ffffff", "glow": ".55"},
    "light": {"bg": ("#ffffff", "#f1faf8"), "text": "#334155", "icon": "#0f172a", "glow": ".35"},
}
PILL = {
    "dark": {"bg": "#11171d", "stroke": "#475569", "text": "#e5e7eb"},
    "light": {"bg": "#ffffff", "stroke": "#cbd5e1", "text": "#334155"},
}


def short(count):
    """Compact like the mockup (7.9K, 1.0K, 730), always rounded down so it never overstates."""
    if count < 1000:
        return str(count)
    if count < 100_000:
        return f"{count // 100 / 10:.1f}K"
    if count < 1_000_000:
        return f"{count // 1000}K"
    return f"{count // 100_000 / 10:.1f}M"


def card(source, count, theme="dark", lang="en"):
    """One registry card: icon, two-line label, divider and the count in large type."""
    colors, words = CARD[theme], WORDS[lang]
    value, name = short(count), REGISTRIES[source]
    label = (
        (name.upper(), words["downloads"].upper())
        if lang == "en"
        else (words["downloads"].upper(), name.upper())
    )
    title = escape(
        f"{name} {words['downloads']}: {count:,}"
        if lang == "en"
        else f"{words['downloads'].capitalize()} de {name}: {count:,}"
    )
    size = 36 if text_width(value, 36, "800") <= 104 else 30
    body = (
        f"<defs>{gradient('bg', colors['bg'], vertical=True)}"
        f"{gradient('num', NUMBER[theme][source])}{glow()}</defs>{style()}"
        f'<rect x="6.5" y="4.5" width="251" height="75" rx="15" fill="none" stroke="{TEAL}" '
        f'stroke-opacity="{colors["glow"]}" stroke-width="3" filter="url(#glow)"/>'
        f'<rect x="6.5" y="4.5" width="251" height="75" rx="15" fill="url(#bg)" stroke="{TEAL}" '
        'stroke-opacity=".6"/>'
        f'<path d="{ICONS[source]}" transform="translate(21 28) scale(1.1667)" '
        f'fill="{colors["icon"]}"/>'
        f'<text class="l" x="62" y="38.5" font-size="11" letter-spacing=".6" '
        f'fill="{colors["text"]}">{label[0]}</text>'
        f'<text class="l" x="62" y="53.5" font-size="11" letter-spacing=".6" '
        f'fill="{colors["text"]}">{label[1]}</text>'
        '<line x1="146.5" y1="24" x2="146.5" y2="60" stroke="#94a3b8" stroke-opacity=".4"/>'
        f'<text class="n" x="202" y="{42 + size * 0.36:g}" text-anchor="middle" '
        f'font-size="{size}" fill="url(#num)">{value}</text>'
    )
    return svg(264, 84, title, body)


def total_pill(total, theme="dark", lang="en"):
    """The exact total: a letter-spaced label with the sum in a blue pill on its right."""
    colors = PILL[theme]
    label = WORDS[lang]["total"].upper()
    value = f"{total:,}"
    left = round(text_width(label, 12.5, "600", 2.4)) + 40
    right = round(text_width(value, 21, "800")) + 44
    width = left + right + 6
    title = escape(f"{WORDS[lang]['total'].capitalize()}: {value}")
    body = (
        f"<defs>{gradient('val', ('#2563eb', '#3b82f6'))}</defs>{style()}"
        f'<rect x="3.5" y="3.5" width="{width - 7}" height="37" rx="18.5" fill="{colors["bg"]}" '
        f'stroke="{colors["stroke"]}"/>'
        f'<text class="l" x="{3 + left / 2 + 1.2:g}" y="26.5" text-anchor="middle" '
        f'font-size="12.5" letter-spacing="2.4" fill="{colors["text"]}">{label}</text>'
        f'<rect x="{3 + left}" y="3" width="{right}" height="38" rx="19" fill="url(#val)"/>'
        f'<text class="n" x="{3 + left + right / 2:g}" y="29.6" text-anchor="middle" '
        f'font-size="21" fill="#ffffff">{value}</text>'
    )
    return svg(width, 44, title, body)
