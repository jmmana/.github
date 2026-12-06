"""The author strip: a "built by" card with the WarlockCode face, and contact buttons.

GitHub blocks outside images inside an SVG, so the logo travels inside the file as a data URI.
"""

import base64
from functools import cache
from xml.sax.saxutils import escape

from icons import ICONS
from style import ASSETS, ORANGE, SLATE, glow, gradient, style, svg, text_width

LOGO = ASSETS / "logo-face-132.png"  # 89x132, from https://warlockcode.com/logos/logo-face.png
LOGO_RATIO = 89 / 132
AUTHOR = {
    "dark": {
        "bg": ("#1c222a", "#12161c"),
        "name": "#f8fafc",
        "text": "#cbd5e1",
        "kicker": ORANGE,
        "glow": ".5",
        "tile": "#ffffff",
    },
    "light": {
        "bg": ("#ffffff", "#fff7eb"),
        "name": "#0f172a",
        "text": "#475569",
        "kicker": "#b45309",
        "glow": ".3",
        "tile": "#ffffff",
    },
}
KICKER = {"en": "BUILT BY", "es": "HECHO POR"}
# Button color, icon color, label. Backgrounds keep white text at 4.5:1 or more.
BUTTONS = {
    "linkedin": ("#0a66c2", "#ffffff", {"en": "Connect on LinkedIn", "es": "Conecta en LinkedIn"}),
    "whatsapp": ("#075e54", "#25d366", {"en": "Chat on WhatsApp", "es": "Escríbeme por WhatsApp"}),
    "telegram": (
        "#1c74b8",
        "#ffffff",
        {"en": "Message on Telegram", "es": "Escríbeme por Telegram"},
    ),
    "email": (SLATE, ORANGE, None),  # the label is the address itself
    "website": (SLATE, None, None),  # the label is the host; the icon is the logo
}


@cache
def logo_uri():
    return "data:image/png;base64," + base64.b64encode(LOGO.read_bytes()).decode()


def author_card(author, theme="dark", lang="en"):
    """Logo tile, "built by", the name and a one-line tagline."""
    colors = AUTHOR[theme]
    name = author["name"]
    tagline = author.get(f"tagline_{lang}") or author.get("tagline_en", "")
    kicker = KICKER[lang]
    text = max(
        text_width(name, 19, "600"),
        text_width(tagline, 11.5, "600"),
        text_width(kicker, 10, "600", 2),
    )
    width = round(92 + text + 26)
    logo_h = 46
    logo_w = logo_h * LOGO_RATIO
    title = escape(f"{KICKER[lang].capitalize()} {name}")
    body = (
        f"<defs>{gradient('bg', colors['bg'], vertical=True)}{glow()}</defs>{style(numbers=False)}"
        f'<rect x="6.5" y="4.5" width="{width - 13}" height="75" rx="15" fill="none" '
        f'stroke="{ORANGE}" stroke-opacity="{colors["glow"]}" stroke-width="3" '
        'filter="url(#glow)"/>'
        f'<rect x="6.5" y="4.5" width="{width - 13}" height="75" rx="15" fill="url(#bg)" '
        f'stroke="{ORANGE}" stroke-opacity=".55"/>'
        f'<rect x="20" y="14" width="56" height="56" rx="14" fill="{colors["tile"]}" '
        f'stroke="{ORANGE}" stroke-opacity=".7"/>'
        f'<image href="{logo_uri()}" x="{48 - logo_w / 2:.2f}" y="{42 - logo_h / 2:g}" '
        f'width="{logo_w:.2f}" height="{logo_h}"/>'
        f'<text class="l" x="92" y="31" font-size="10" letter-spacing="2" '
        f'fill="{colors["kicker"]}">{kicker}</text>'
        f'<text class="l" x="92" y="53" font-size="19" fill="{colors["name"]}">'
        f"{escape(name)}</text>"
        f'<text class="l" x="92" y="69.5" font-size="11.5" fill="{colors["text"]}">'
        f"{escape(tagline)}</text>"
    )
    return svg(width, 84, title, body)


def button(kind, label, lang="en"):
    """A contact button, 36 px tall, the same in both themes."""
    background, icon_color, labels = BUTTONS[kind]
    text = labels[lang] if labels else label
    width = round(44 + text_width(text, 13, "600") + 16)
    if kind == "website":
        icon = (
            '<circle cx="23" cy="18" r="11" fill="#ffffff"/>'
            f'<image href="{logo_uri()}" x="{23 - 8 * LOGO_RATIO:.2f}" y="10" '
            f'width="{16 * LOGO_RATIO:.2f}" height="16"/>'
        )
    else:
        icon = (
            f'<path d="{ICONS[kind]}" transform="translate(14 9) scale(.75)" fill="{icon_color}"/>'
        )
    body = (
        f"{style(numbers=False)}"
        f'<rect width="{width}" height="36" rx="9" fill="{background}"/>{icon}'
        f'<text class="l" x="42" y="22.6" font-size="13" fill="#ffffff">{escape(text)}</text>'
    )
    return svg(width, 36, escape(text), body)
