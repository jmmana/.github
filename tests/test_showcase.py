"""Offline tests: every registry call is replaced, so the suite needs no network."""

import json
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import pytest

import author
import cards
import chart
import registries
import showcase
import style

SVG = "{http://www.w3.org/2000/svg}"
AUTHOR = {
    "name": "Ada Lovelace",
    "tagline_en": "Engines",
    "tagline_es": "Máquinas",
    "linkedin": "https://www.linkedin.com/in/ada/",
    "whatsapp": "+57 300 000 0000",
    "telegram": "",
    "email": "ada@example.com",
    "website": "https://example.com",
}


def texts(svg: str) -> list[str | None]:
    return [t.text for t in ET.fromstring(svg).iter(f"{SVG}text")]


# --- formatting ----------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("count", "text"),
    [
        (0, "0"),
        (730, "730"),
        (1026, "1.0K"),  # one decimal, like its neighbours, not "1K"
        (2134, "2.1K"),
        (7903, "7.9K"),
        (7999, "7.9K"),  # rounded down: a card never overstates
        (10_000, "10.0K"),
        (99_999, "99.9K"),
        (123_999, "123K"),
        (1_299_999, "1.2M"),
        (2_000_000, "2.0M"),
    ],
)
def test_short_is_compact_and_rounds_down(count: int, text: str) -> None:
    assert cards.short(count) == text


@pytest.mark.parametrize(
    ("value", "scale"), [(0.5, 1), (1, 1), (11, 12), (1612, 2000), (2400, 2500)]
)
def test_nice_scale(value: float, scale: int) -> None:
    assert chart.nice(value) == scale


def test_text_width_uses_the_font_metrics() -> None:
    assert style.text_width("WW", 10) > style.text_width("ii", 10)
    assert style.text_width("10,767", 21, "800") == pytest.approx(
        2 * style.text_width("10,767", 10.5, "800")
    )


# --- images --------------------------------------------------------------------------------


def test_card_keeps_the_exact_count_for_screen_readers() -> None:
    svg = cards.card("pypi", 7903, "dark", "en")
    root = ET.fromstring(svg)
    assert root.get("aria-label") == "PyPI downloads: 7,903"
    assert texts(svg) == ["PYPI", "DOWNLOADS", "7.9K"]
    assert "@font-face" in svg  # Poppins travels inside the file


def test_spanish_card_reads_descargas_first() -> None:
    svg = cards.card("nuget", 730, "light", "es")
    assert ET.fromstring(svg).get("aria-label") == "Descargas de NuGet: 730"
    assert texts(svg) == ["DESCARGAS", "NUGET", "730"]


def test_total_pill_is_exact_and_grows_with_the_number() -> None:
    small, large = cards.total_pill(16), cards.total_pill(1_234_567)
    assert texts(large)[-1] == "1,234,567"
    assert int(ET.fromstring(large).get("width", "0")) > int(ET.fromstring(small).get("width", "0"))


def test_chart_stacks_registries_and_animates_with_reduced_motion_respected() -> None:
    days = ["2026-12-01", "2026-12-02"]
    series = {"pypi": {"2026-12-01": 10, "2026-12-02": 5}, "npm": {"2026-12-02": 7}}
    svg = chart.chart(series, days, "dark", "en")
    root = ET.fromstring(svg)
    assert "22" in (root.get("aria-label") or "")
    assert len(root.findall(f".//{SVG}clipPath")) == 3  # one per bar plus the sheen's
    assert "prefers-reduced-motion" in svg
    # The bars carry no animation: a renderer that freezes the first frame still shows them.
    assert all("sheen" in (g.get("class") or "sheen") for g in root.iter(f"{SVG}rect"))
    assert "Dec 1" in texts(svg) and "Dec 2" in texts(svg)


def test_empty_chart_says_so_and_notes_late_registries() -> None:
    days = ["2026-12-01", "2026-12-02"]
    svg = chart.chart({"nuget": {}}, days, "light", "es", since={"nuget": "2026-12-02"})
    assert "Aún no hay descargas en este periodo" in texts(svg)
    assert "NuGet: conteo diario desde el 2 dic" in texts(svg)


def test_author_card_embeds_the_logo() -> None:
    svg = author.author_card(AUTHOR, "dark", "es")
    root = ET.fromstring(svg)
    image = root.find(f".//{SVG}image")
    assert image is not None and (image.get("href") or "").startswith("data:image/png;base64,")
    assert texts(svg) == ["HECHO POR", "Ada Lovelace", "Máquinas"]


def test_buttons_use_their_label_or_the_value() -> None:
    assert texts(author.button("linkedin", "", "es")) == ["LinkedIn"]
    assert texts(author.button("email", "ada@example.com")) == ["ada@example.com"]


def test_every_image_is_well_formed(tmp_path: Path) -> None:
    files = showcase.draw(
        {"languages": ["en", "es"], "author": AUTHOR},
        {"pypi": 7903, "npm": 2134, "nuget": 730},
        {"pypi": {}, "npm": {}, "nuget": {}},
        ["2026-12-01"],
        {},
        "ada/engine",
    )
    for content in files.values():
        ET.fromstring(content)
    # 2 languages x (2 themes x (total, chart, 3 cards, author) + 4 buttons)
    assert len(files) == 2 * (2 * 6 + 4)


# --- contacts and snippet ------------------------------------------------------------------


def test_contacts_in_order_with_a_prefilled_whatsapp_message() -> None:
    rows = showcase.contacts(AUTHOR, "ada/engine", "es")
    assert [kind for kind, _, _ in rows] == ["linkedin", "whatsapp", "email", "website"]
    whatsapp = rows[1][2]
    assert whatsapp.startswith("https://wa.me/573000000000?text=")
    assert "engine" in whatsapp
    assert rows[2] == ("email", "ada@example.com", "mailto:ada@example.com")
    assert rows[3][1] == "example.com"


def test_snippet_without_packages_has_only_the_author_section() -> None:
    config = {"languages": ["en"], "analytics": "", "author": AUTHOR, "packages": {}}
    text = showcase.snippet(config, {}, {}, "ada/notes", "badges")
    assert "total-light.svg" not in text and "## Downloads" not in text
    assert "## Built by" in text and "author-light.svg" in text


# --- registries ----------------------------------------------------------------------------


def test_npm_total_sums_one_year_windows(monkeypatch: pytest.MonkeyPatch) -> None:
    urls: list[str] = []

    def get_json(url: str) -> dict[str, int]:
        urls.append(url)
        return {"downloads": 100}

    monkeypatch.setattr(registries, "get_json", get_json)
    assert registries.npm_total("pkg", "2026-01-01", "2027-08-10") == 200
    assert [u.rsplit("/", 2)[1] for u in urls] == ["2026-01-01:2026-12-31", "2027-01-01:2027-08-10"]


def test_nuget_takes_the_larger_replica(monkeypatch: pytest.MonkeyPatch) -> None:
    counts = iter([497, 730])
    monkeypatch.setattr(
        registries,
        "get_json",
        lambda url: {"data": [{"id": "pkg", "totalDownloads": next(counts)}]},
    )
    assert registries.nuget_total("PKG") == 730


def test_pypi_falls_back_to_pypistats_when_pepy_is_down(monkeypatch: pytest.MonkeyPatch) -> None:
    registries.pepy.cache_clear()

    def get_json(url: str) -> dict[str, Any]:
        if "pepy" in url:
            raise OSError("down")
        return {
            "data": [
                {"category": "with_mirrors", "date": "2026-12-01", "downloads": 9},
                {"category": "without_mirrors", "date": "2026-12-01", "downloads": 4},
            ]
        }

    monkeypatch.setattr(registries, "get_json", get_json)
    assert registries.pypi_daily("pkg") == {"2026-12-01": 9}


# --- end to end ----------------------------------------------------------------------------


def fake_registries(monkeypatch: pytest.MonkeyPatch, totals: dict[str, int | None]) -> None:
    def reader(registry: str) -> Any:
        def read(*args: object) -> int:
            value = totals[registry]
            if value is None:
                raise OSError("registry down")
            return value

        return read

    monkeypatch.setattr(registries, "pypi_total", reader("pypi"))
    monkeypatch.setattr(registries, "nuget_total", reader("nuget"))
    monkeypatch.setattr(registries, "npm_total", reader("npm"))
    monkeypatch.setattr(registries, "npm_created", lambda name: "2026-11-26")
    monkeypatch.setattr(registries, "pypi_daily", lambda name: {"2026-12-01": 40})
    monkeypatch.setattr(registries, "npm_daily", lambda name, start, end: {"2026-12-01": 2})


def test_main_end_to_end_never_goes_backwards(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    config = tmp_path / "showcase.toml"
    config.write_text(
        'languages = ["en"]\n[packages]\npypi = ["a"]\nnpm = ["a"]\nnuget = ["A"]\n',
        encoding="utf-8",
    )
    out = tmp_path / "out"
    args = ["--config", str(config), "--out", str(out), "--repo", "ada/engine"]

    fake_registries(monkeypatch, {"pypi": 100, "npm": 50, "nuget": 10})
    showcase.main([*args, "--today", "2026-12-05"])
    fake_registries(monkeypatch, {"pypi": None, "npm": 40, "nuget": 25})  # down, lower, higher
    showcase.main([*args, "--today", "2026-12-06"])

    summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    assert summary["registries"] == {"pypi": 100, "npm": 50, "nuget": 25}
    history = json.loads((out / "history.json").read_text(encoding="utf-8"))
    assert history["daily"]["nuget"] == {"2026-12-06": 15}  # from the two end-of-day totals
    assert ">175<" in (out / "total-dark.svg").read_text(encoding="utf-8")
    snippet = (out / "snippet.md").read_text(encoding="utf-8")
    assert "https://raw.githubusercontent.com/ada/engine/badges/pypi-light.svg" in snippet
    assert "npm-stat.com/charts.html?package=a&amp;from=2026-11-26" in snippet


# --- header buttons ------------------------------------------------------------------------


def test_header_buttons_come_first_and_share_the_contact_shape(tmp_path: Path) -> None:
    config_file = tmp_path / "showcase.toml"
    config_file.write_text(
        'languages = ["en", "es"]\n[packages]\npypi = ["a"]\n'
        '[[buttons]]\nlabel = "MCP Registry"\nicon = "mcp"\nurl = "https://example.com/mcp"\n'
        '[[buttons]]\nlabel = "Live examples"\nlabel_es = "Ejemplos en vivo"\nicon = "play"\n'
        'url = "https://example.com/demo"\nurl_es = "https://example.com/es/demo"\n',
        encoding="utf-8",
    )
    config = showcase.load(config_file)
    files = showcase.draw(config, {"pypi": 5}, {"pypi": {}}, ["2026-12-01"], {}, "ada/engine")
    assert texts(files["button-live-examples-es.svg"]) == ["Ejemplos en vivo"]
    assert ET.fromstring(files["button-mcp-registry.svg"]).get("height") == "36"

    text = showcase.snippet(config, {"pypi": 5}, {}, "ada/engine", "badges")
    header = text.split("<!-- en: header")[1]
    assert header.index("button-mcp-registry.svg") < header.index("total-light.svg")
    assert 'href="https://example.com/demo"' in header
    assert 'href="https://example.com/es/demo"' in text.split("<!-- es: header")[1]


def test_unknown_button_icon_fails_loudly(tmp_path: Path) -> None:
    config_file = tmp_path / "showcase.toml"
    config_file.write_text(
        '[[buttons]]\nlabel = "X"\nicon = "nope"\nurl = "https://example.com"\n', encoding="utf-8"
    )
    with pytest.raises(ValueError, match="unknown icon"):
        showcase.load(config_file)
