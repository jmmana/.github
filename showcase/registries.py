"""Download counts from PyPI, npm and NuGet: lifetime totals and daily series.

Every function takes the package names from the repository's ``showcase.toml`` and returns
plain numbers. Network errors propagate; ``showcase.py`` decides what to keep when a registry
is down.
"""

import json
import re
from datetime import date, timedelta
from functools import cache
from urllib.parse import quote
from urllib.request import Request, urlopen

AGENT = "showcase-download-cards/1"
NUGET_SEARCH = (
    "https://azuresearch-usnc.nuget.org/query",
    "https://azuresearch-ussc.nuget.org/query",
)


def get(url):
    with urlopen(Request(url, headers={"User-Agent": AGENT}), timeout=20) as response:
        return response.read().decode("utf-8", "replace")


def get_json(url):
    return json.loads(get(url))


# --- Lifetime totals -----------------------------------------------------------------------


@cache
def pepy(package):
    """pepy.tech's own data for its project page: the total and downloads per day and version.

    This is the source of the number pepy.tech and its shields.io badge show, so the card, the
    chart and the page a reader clicks through to all agree. Cached for the run.
    """
    return get_json(f"https://pepy.tech/api/v2/projects/{quote(package)}")


def pypi_total(package):
    """Lifetime PyPI downloads as pepy.tech shows them (mirrors and CI included)."""
    try:
        return int(pepy(package)["total_downloads"])
    except (OSError, ValueError, KeyError, TypeError):
        html = get(f"https://pepy.tech/projects/{quote(package)}")
    match = re.search(r'"name":\s*"Total downloads",\s*"value":\s*(\d+)', html)
    if match is None:
        raise ValueError(f"pepy total not found for {package}")
    return int(match.group(1))


def npm_created(package):
    """The day the package was first published, where its download history starts."""
    return get_json(f"https://registry.npmjs.org/{quote(package, safe='@')}")["time"]["created"][
        :10
    ]


def npm_total(package, since, today):
    """Lifetime npm downloads. The API refuses ranges over 18 months, so sum one year at a time."""
    total, start, end = 0, date.fromisoformat(since), date.fromisoformat(today)
    while start <= end:
        stop = min(start.replace(year=start.year + 1) - timedelta(days=1), end)
        url = f"https://api.npmjs.org/downloads/point/{start}:{stop}/{quote(package, safe='@')}"
        total += get_json(url)["downloads"]
        start = stop + timedelta(days=1)
    return total


def nuget_total(package):
    """Lifetime NuGet downloads.

    NuGet Search runs two regional replicas whose counts can drift apart for days (one stalled at
    497 while nuget.org showed 730). Downloads only grow, so the larger count is the fresher one.
    """
    counts = []
    for base in NUGET_SEARCH:
        try:
            data = get_json(f"{base}?q=packageid:{quote(package)}&prerelease=true")["data"]
        except (OSError, ValueError, KeyError):
            continue
        counts += [
            row["totalDownloads"]
            for row in data
            if row.get("id", "").casefold() == package.casefold()
            and type(row.get("totalDownloads")) is int
        ]
    if not counts:
        raise ValueError(f"NuGet count unavailable for {package}")
    return max(counts)


# --- Daily series --------------------------------------------------------------------------


def npm_daily(package, start, end):
    """Downloads per day, ``{"2026-12-05": 34, ...}``."""
    url = f"https://api.npmjs.org/downloads/range/{start}:{end}/{quote(package, safe='@')}"
    return {row["day"]: row["downloads"] for row in get_json(url)["downloads"]}


def pypi_daily(package):
    """Downloads per day from pepy.tech, summed over versions; pypistats.org if pepy is down."""
    try:
        return {day: sum(versions.values()) for day, versions in pepy(package)["downloads"].items()}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass
    rows = get_json(f"https://pypistats.org/api/packages/{quote(package.lower())}/overall")["data"]
    return {row["date"]: row["downloads"] for row in rows if row["category"] == "with_mirrors"}
