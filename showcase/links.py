"""Header buttons: where the project is listed, integrated or demonstrated.

They share the contact buttons' shape (36 px, Poppins on a solid color, the same in both themes),
so every README's header looks alike whatever the project links to.
"""

from xml.sax.saxutils import escape

from icons import ICONS
from style import SLATE, style, svg, text_width

# Default background per icon. Each keeps white text at 4.5:1 or more.
COLORS = {
    "mcp": "#0f766e",
    "langchain": "#1c3c3c",
    "docker": "#1d63ed",
    "github": "#24292f",
    "npm": "#b91c2b",
    "nuget": "#064b83",
    "pypi": "#275795",
    "globe": SLATE,
    "book": SLATE,
    "play": "#6d28d9",
}


def pill_button(text, icon, background):
    """A 36 px button: ``icon`` is SVG markup drawn in the 14..32 x 9..27 box."""
    width = round(44 + text_width(text, 13, "600") + 16)
    body = (
        f"{style(numbers=False)}"
        f'<rect width="{width}" height="36" rx="9" fill="{background}"/>{icon}'
        f'<text class="l" x="42" y="22.6" font-size="13" fill="#ffffff">{escape(text)}</text>'
    )
    return svg(width, 36, escape(text), body)


def icon_path(name, color="#ffffff"):
    return f'<path d="{ICONS[name]}" transform="translate(14 9) scale(.75)" fill="{color}"/>'


def ecosystem_button(label, icon, color=None):
    """One header button from the repository's ``[[buttons]]`` config."""
    return pill_button(label, icon_path(icon), color or COLORS.get(icon, SLATE))
