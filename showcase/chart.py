"""The README analytics chart: downloads per day for the last 30 days, stacked by registry.

The bars are always drawn at full height, so a renderer that freezes the first frame still shows
the data. The motion is decoration on top: one sheen sweeps across the bars when the page loads
(CSS inside the SVG, which survives GitHub's image proxy) and never plays under reduced motion.
"""

from datetime import date
from xml.sax.saxutils import escape

from cards import CARD, NUMBER, REGISTRIES
from style import TEAL, glow, gradient, style, svg, text_width

WIDTH, HEIGHT = 800, 268
LEFT, RIGHT, TOP, BOTTOM = 32, 768, 112, 222
MONTHS = {
    "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    "es": ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"],
}
WORDS = {
    "en": {
        "title": "DOWNLOADS · LAST {n} DAYS",
        "empty": "No downloads in this period yet",
        "since": "{name} daily counts since {day}",
    },
    "es": {
        "title": "DESCARGAS · ÚLTIMOS {n} DÍAS",
        "empty": "Aún no hay descargas en este periodo",
        "since": "{name}: conteo diario desde el {day}",
    },
}


def day_label(day, lang):
    d = date.fromisoformat(day)
    month = MONTHS[lang][d.month - 1]
    return f"{month} {d.day}" if lang == "en" else f"{d.day} {month}"


def nice(value):
    """The smallest round scale at or above ``value``: 1, 1.2, 1.5 ... 6 or 8 times 10^k."""
    step = 1
    while True:
        for factor in (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8):
            if value <= factor * step:
                return round(factor * step)
        step *= 10


def chart(series, days, theme="dark", lang="en", since=None):
    """``series`` maps a registry to ``{day: downloads}``; ``days`` lists the bars, oldest first.

    ``since`` maps a registry to the first day its daily count is known, when that is later than
    the first bar, so the chart says why the early bars lack that registry.
    """
    colors, words = CARD[theme], WORDS[lang]
    registries = [r for r in REGISTRIES if r in series]
    stacks = [[series[r].get(day) or 0 for r in registries] for day in days]
    sums = {r: sum(series[r].get(day) or 0 for day in days) for r in registries}
    total = sum(sums.values())
    top = nice(max((sum(s) for s in stacks), default=0) or 1)
    title = escape(words["title"].format(n=len(days)))

    defs = "".join(
        gradient(f"g{r}", tuple(reversed(NUMBER[theme][r])), vertical=True) for r in registries
    )
    sweep = RIGHT - LEFT + 260
    css = (
        "<style>.sheen{animation:sweep 1.9s cubic-bezier(.45,.05,.25,1) .35s both}"
        f"@keyframes sweep{{to{{transform:translateX({sweep}px)}}}}"
        "@media (prefers-reduced-motion:reduce){.sheen{animation:none}}</style>"
    )
    parts = [
        f"<defs>{gradient('bg', colors['bg'], vertical=True)}"
        f"{gradient('sum', NUMBER[theme]['nuget'])}{defs}{glow(3)}"
        '<linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset=".5" stop-color="#fff" stop-opacity=".55"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>',
        style(),
        css,
        f'<rect x="6.5" y="4.5" width="{WIDTH - 13}" height="{HEIGHT - 9}" rx="16" fill="none" '
        f'stroke="{TEAL}" stroke-opacity="{colors["glow"]}" stroke-width="3" filter="url(#glow)"/>',
        f'<rect x="6.5" y="4.5" width="{WIDTH - 13}" height="{HEIGHT - 9}" rx="16" '
        f'fill="url(#bg)" stroke="{TEAL}" stroke-opacity=".6"/>',
        f'<text class="l" x="{LEFT}" y="40" font-size="11.5" letter-spacing="2" '
        f'fill="{colors["text"]}">{title}</text>',
        f'<text class="n" x="{LEFT}" y="82" font-size="34" fill="url(#sum)">{total:,}</text>',
    ]

    # Legend, right-aligned: a dot, the registry and its sum for the period.
    x = RIGHT
    for r in reversed(registries):
        value = f"{sums[r]:,}"
        name = REGISTRIES[r]
        x -= text_width(value, 15, "600")
        parts.append(
            f'<text class="l" x="{x:.1f}" y="78" font-size="15" fill="{colors["text"]}">'
            f"{value}</text>"
        )
        x -= text_width(name, 11, "600", 0.6) + 8
        parts.append(
            f'<text class="l" x="{x:.1f}" y="77" font-size="11" letter-spacing=".6" '
            f'fill="{colors["text"]}" fill-opacity=".75">{name.upper()}</text>'
        )
        x -= 14
        parts.append(f'<circle cx="{x + 4:.1f}" cy="73" r="4.5" fill="url(#g{r})"/>')
        x -= 22

    # Grid: the baseline plus half and full scale, labelled on the right.
    for fraction in (0.5, 1):
        y = BOTTOM - (BOTTOM - TOP) * fraction
        parts.append(
            f'<line x1="{LEFT}" y1="{y:g}" x2="{RIGHT}" y2="{y:g}" stroke="#94a3b8" '
            'stroke-opacity=".22" stroke-dasharray="3 5"/>'
            f'<text class="l" x="{RIGHT}" y="{y - 5:g}" text-anchor="end" font-size="9.5" '
            f'fill="{colors["text"]}" fill-opacity=".55">{int(top * fraction):,}</text>'
        )
    parts.append(
        f'<line x1="{LEFT}" y1="{BOTTOM}" x2="{RIGHT}" y2="{BOTTOM}" stroke="#94a3b8" '
        'stroke-opacity=".45"/>'
    )

    slot = (RIGHT - LEFT) / max(len(days), 1)
    width = slot * 0.62
    if total == 0:
        parts.append(
            f'<text class="l" x="{WIDTH / 2:g}" y="{(TOP + BOTTOM) / 2 + 4:g}" '
            f'text-anchor="middle" font-size="13" fill="{colors["text"]}" fill-opacity=".7">'
            f"{escape(words['empty'])}</text>"
        )
    shapes = []
    for i, stack in enumerate(stacks):
        height = sum(stack) / top * (BOTTOM - TOP)
        if height <= 0:
            continue
        x0 = LEFT + i * slot + (slot - width) / 2
        segments, y = [], BOTTOM
        for r, value in zip(registries, stack, strict=True):
            h = value / top * (BOTTOM - TOP)
            if h > 0:
                y -= h
                segments.append(
                    f'<rect x="{x0:.2f}" y="{y:.2f}" width="{width:.2f}" height="{h:.2f}" '
                    f'fill="url(#g{r})"/>'
                )
        shape = (
            f'<rect x="{x0:.2f}" y="{BOTTOM - height:.2f}" width="{width:.2f}" '
            f'height="{height:.2f}" rx="{min(4, width / 2):.2f}"/>'
        )
        shapes.append(shape)
        parts.append(
            f'<clipPath id="c{i}">{shape}</clipPath>'
            f'<g clip-path="url(#c{i})">{"".join(segments)}</g>'
        )
    if shapes:
        parts.append(
            f'<clipPath id="bars">{"".join(shapes)}</clipPath><g clip-path="url(#bars)">'
            f'<rect class="sheen" x="{LEFT - 200}" y="{TOP - 10}" width="140" '
            f'height="{BOTTOM - TOP + 20}" fill="url(#sheen)" opacity=".7"/></g>'
        )

    if days:
        for anchor, x, day in (("start", LEFT, days[0]), ("end", RIGHT, days[-1])):
            parts.append(
                f'<text class="l" x="{x}" y="244" text-anchor="{anchor}" font-size="10" '
                f'fill="{colors["text"]}" fill-opacity=".6">{day_label(day, lang)}</text>'
            )
    notes = [
        words["since"].format(name=REGISTRIES[r], day=day_label(day, lang))
        for r, day in (since or {}).items()
        if r in series and days and day > days[0]
    ]
    if notes:
        parts.append(
            f'<text class="l" x="{WIDTH / 2:g}" y="244" text-anchor="middle" font-size="10" '
            f'fill="{colors["text"]}" fill-opacity=".6">{escape(" · ".join(notes))}</text>'
        )
    return svg(WIDTH, HEIGHT, f"{title}: {total:,}", "".join(parts))
