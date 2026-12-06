"""Count a repository's downloads, keep its history and draw its README images.

    python3 showcase.py --config showcase.toml --out out --repo owner/name

``out`` may already hold ``history.json`` from the last run; the action restores it from the
images branch. Everything else in ``out`` is rewritten. Totals never go backwards: a registry
that is down keeps its last known count.
"""

import argparse
import json
import re
import sys
import tomllib
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import quote, urlsplit

import registries
from author import BUTTONS, author_card, button
from cards import REGISTRIES, card, total_pill
from chart import chart
from icons import ICONS
from links import ecosystem_button
from style import THEMES, file_name

HERE = Path(__file__).resolve().parent
DAYS = 30  # the chart's window
MIN_DAYS = 14  # a young project's chart starts at its first download, but shows at least this
KEEP_DAYS = 400
HEADINGS = {
    "en": {"chart": "Downloads", "author": "Built by"},
    "es": {"chart": "Descargas", "author": "Autor"},
}
ALT = {
    "en": {
        "total": "Total downloads across {names}",
        "card": "{name} downloads",
        "chart": "Downloads per day",
        "author": "Built by {name}",
        "hello": "Hi {first}, I found {repo} on GitHub",
    },
    "es": {
        "total": "Descargas totales en {names}",
        "card": "Descargas de {name}",
        "chart": "Descargas por día",
        "author": "Hecho por {name}",
        "hello": "Hola {first}, vi {repo} en GitHub",
    },
}


def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def measure(label, read):
    try:
        return read()
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"{label}: unavailable ({type(error).__name__}: {error})", file=sys.stderr)
        return None


def valid(value):
    return type(value) is int and value >= 0


def load(config_path):
    """The repository's config, with the standard author strip under ``author``."""
    config = tomllib.loads(Path(config_path).read_text(encoding="utf-8"))
    author = tomllib.loads((HERE / "author.toml").read_text(encoding="utf-8"))
    author.update(config.get("author", {}))
    packages = {
        r: list(config.get("packages", {}).get(r, []))
        for r in REGISTRIES
        if config.get("packages", {}).get(r)
    }
    buttons = []
    for entry in config.get("buttons", []):
        if entry.get("icon") not in ICONS:
            raise ValueError(f"button {entry.get('label')!r}: unknown icon {entry.get('icon')!r}")
        slug = re.sub(r"[^a-z0-9]+", "-", entry["label"].lower()).strip("-")
        buttons.append({**entry, "slug": f"button-{slug}"})
    return {
        "packages": packages,
        "languages": list(config.get("languages", ["en"])),
        "analytics": config.get("analytics", ""),
        "buttons": buttons,
        "author": author,
    }


def listing(names, lang):
    """``PyPI, npm and NuGet`` / ``PyPI, npm y NuGet``."""
    if len(names) < 2:
        return "".join(names)
    return ", ".join(names[:-1]) + (" and " if lang == "en" else " y ") + names[-1]


def button_label(entry, lang):
    return entry.get(f"label_{lang}") or entry["label"]


def lifetime(packages, history, today):
    """Lifetime downloads per registry: per package, the larger of fresh and last known."""
    known = history.setdefault("packages", {})
    since = history.setdefault("npm_since", {})
    readers = {
        "pypi": registries.pypi_total,
        "nuget": registries.nuget_total,
        "npm": lambda name: registries.npm_total(name, since[name], today),
    }
    totals = {}
    for registry, names in packages.items():
        seen = known.setdefault(registry, {})
        for name in names:
            if registry == "npm" and name not in since:
                created = measure(f"npm {name} created", lambda n=name: registries.npm_created(n))
                if created is None:
                    continue
                since[name] = created
            fresh = measure(f"{registry} {name}", lambda n=name, r=registry: readers[r](n))
            seen[name] = max((v for v in (seen.get(name), fresh) if valid(v)), default=0)
        totals[registry] = sum(seen.get(name, 0) for name in names)
    return totals


def daily(packages, history, days):
    """Downloads per day. PyPI and npm publish them; NuGet's come from our end-of-day totals."""
    store = history.setdefault("daily", {})
    snapshots = history.setdefault("totals_by_day", {})
    for registry, names in packages.items():
        series = store.setdefault(registry, {})
        if registry == "nuget":
            snaps = snapshots.get(registry, {})
            for day, value in snaps.items():
                before = (date.fromisoformat(day) - timedelta(days=1)).isoformat()
                if before in snaps:
                    series[day] = max(0, value - snaps[before])
            continue
        fresh = {}
        for name in names:
            if registry == "pypi":
                got = measure(f"pypi {name} daily", lambda n=name: registries.pypi_daily(n))
            else:
                got = measure(
                    f"npm {name} daily",
                    lambda n=name: registries.npm_daily(n, days[0], days[-1]),
                )
            if got is None:
                break  # keep the stored days rather than undercount a multi-package sum
            for day, value in got.items():
                fresh[day] = fresh.get(day, 0) + value
        else:
            series.update(fresh)
    return {r: store.get(r, {}) for r in packages}


def prune(history, today):
    oldest = (date.fromisoformat(today) - timedelta(days=KEEP_DAYS)).isoformat()
    for key in ("daily", "totals_by_day"):
        for series in history.get(key, {}).values():
            for day in [d for d in series if d < oldest]:
                del series[day]


def contacts(author, repo, lang):
    """``(kind, label, url)`` for every contact the author filled in, in display order."""
    first = author["name"].split()[0]
    repo_name = repo.split("/")[-1]
    rows = []
    if author.get("linkedin"):
        rows.append(("linkedin", "", author["linkedin"]))
    if author.get("whatsapp"):
        digits = re.sub(r"\D", "", author["whatsapp"])
        hello = quote(ALT[lang]["hello"].format(first=first, repo=repo_name))
        rows.append(("whatsapp", "", f"https://wa.me/{digits}?text={hello}"))
    if author.get("telegram"):
        rows.append(("telegram", "", f"https://t.me/{author['telegram'].lstrip('@')}"))
    if author.get("email"):
        rows.append(("email", author["email"], f"mailto:{author['email']}"))
    if author.get("website"):
        rows.append(("website", urlsplit(author["website"]).hostname, author["website"]))
    return rows


def draw(config, totals, series, days, since, repo):
    """Every image, keyed by file name."""
    files = {}
    total = sum(totals.values())
    for lang in config["languages"]:
        for theme in THEMES:
            if totals:
                files[file_name("total", theme, lang)] = total_pill(total, theme, lang)
                files[file_name("chart", theme, lang)] = chart(series, days, theme, lang, since)
            for registry, count in totals.items():
                files[file_name(registry, theme, lang)] = card(registry, count, theme, lang)
            files[file_name("author", theme, lang)] = author_card(config["author"], theme, lang)
        for kind, label, _ in contacts(config["author"], repo, lang):
            files[file_name(kind, None, lang)] = button(kind, label, lang)
        for entry in config.get("buttons", []):
            files[file_name(entry["slug"], None, lang)] = ecosystem_button(
                button_label(entry, lang), entry["icon"], entry.get("color")
            )
    return files


def card_links(packages, history):
    first = {r: names[0] for r, names in packages.items()}
    links = {}
    if "pypi" in first:
        links["pypi"] = f"https://pepy.tech/projects/{first['pypi']}"
    if "npm" in first:
        since = history.get("npm_since", {}).get(first["npm"], "")
        links["npm"] = f"https://npm-stat.com/charts.html?package={first['npm']}" + (
            f"&amp;from={since}" if since else ""
        )
    if "nuget" in first:
        links["nuget"] = f"https://www.nuget.org/packages/{first['nuget']}"
    return links


def picture(base, kind, lang, alt, href=None, themed=True):
    if themed:
        dark, light = file_name(kind, "dark", lang), file_name(kind, "light", lang)
        image = (
            f'<picture><source media="(prefers-color-scheme: dark)" srcset="{base}/{dark}">'
            f'<img alt="{alt}" src="{base}/{light}"></picture>'
        )
    else:
        image = f'<img alt="{alt}" src="{base}/{file_name(kind, None, lang)}" height="36">'
    return f'<a href="{href}">{image}</a>' if href else image


def snippet(config, totals, history, repo, branch):
    """The README blocks for this repository, ready to paste, one section per language.

    A repository without packages gets only the author strip.
    """
    base = f"https://raw.githubusercontent.com/{repo}/{branch}"
    links = card_links(config["packages"], history)
    registry_names = [REGISTRIES[r] for r in totals]
    author = config["author"]
    out = ["<!-- Generated by jmmana/.github/showcase. STANDARD.md says where each block goes. -->"]
    for lang in config["languages"]:
        alt, head = ALT[lang], HEADINGS[lang]
        ecosystem = [
            f'<a href="{entry.get(f"url_{lang}") or entry["url"]}">'
            f'<img alt="{button_label(entry, lang)}" '
            f'src="{base}/{file_name(entry["slug"], None, lang)}" height="36"></a>'
            for entry in config.get("buttons", [])
        ]
        if ecosystem or totals:
            out += ["", f"<!-- {lang}: header, under the promise paragraph -->", *ecosystem]
        if totals:
            anchor = "#" + head["chart"].lower()
            out += [
                *([""] if ecosystem else []),
                picture(
                    base,
                    "total",
                    lang,
                    alt["total"].format(names=listing(registry_names, lang)),
                    config["analytics"] or anchor,
                ),
                "",
                *(
                    picture(base, r, lang, alt["card"].format(name=REGISTRIES[r]), links.get(r))
                    for r in totals
                ),
                "",
                f"<!-- {lang}: downloads section, before the author section -->",
                f"## {head['chart']}",
                "",
                '<div align="center">',
                "",
                picture(base, "chart", lang, alt["chart"], config["analytics"] or None),
                "",
                "</div>",
            ]
        buttons = [
            picture(
                base,
                kind,
                lang,
                BUTTONS[kind][2][lang] if BUTTONS[kind][2] else label,
                url,
                themed=False,
            )
            for kind, label, url in contacts(author, repo, lang)
        ]
        out += [
            "",
            f"<!-- {lang}: author section, the last section of the README -->",
            f"## {head['author']}",
            "",
            '<div align="center">',
            "",
            picture(
                base,
                "author",
                lang,
                alt["author"].format(name=author["name"]),
                author.get("linkedin") or author.get("website"),
            ),
            "",
            *buttons,
            "",
            "</div>",
        ]
    return "\n".join(out) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--repo", required=True, help="owner/name, for links in the snippet")
    parser.add_argument("--branch", default="badges")
    parser.add_argument("--today", default=date.today().isoformat())
    args = parser.parse_args(argv)

    config = load(args.config)
    history = read_json(args.out / "history.json")
    today = args.today
    end = date.fromisoformat(today) - timedelta(days=1)
    days = [(end - timedelta(days=i)).isoformat() for i in range(DAYS - 1, -1, -1)]

    totals = lifetime(config["packages"], history, today)
    for registry, value in totals.items():
        history.setdefault("totals_by_day", {}).setdefault(registry, {})[today] = value
    series = daily(config["packages"], history, days)
    first = min(
        (d for s in series.values() for d, v in s.items() if v and d >= days[0]), default=None
    )
    if first:
        days = days[max(0, min(days.index(first) if first in days else 0, DAYS - MIN_DAYS)) :]
    since = {}
    if "nuget" in series:
        known = sorted(series["nuget"]) or [today]
        since["nuget"] = known[0]
    prune(history, today)

    args.out.mkdir(parents=True, exist_ok=True)
    for name, content in draw(config, totals, series, days, since, args.repo).items():
        (args.out / name).write_text(content, encoding="utf-8")
    total = sum(totals.values())
    summary = {"date": today, "total": total, "registries": totals}
    endpoint = {
        "schemaVersion": 1,
        "label": "total downloads",
        "message": f"{total:,}",
        "color": "3B82F6",
    }
    for name, data in (
        ("history.json", history),
        ("summary.json", summary),
        ("total-endpoint.json", endpoint),
    ):
        (args.out / name).write_text(
            json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8"
        )
    (args.out / "snippet.md").write_text(
        snippet(config, totals, history, args.repo, args.branch), encoding="utf-8"
    )
    print(f"{args.repo}: {total:,} downloads {totals}")


if __name__ == "__main__":
    main()
