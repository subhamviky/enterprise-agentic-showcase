"""The website's content: pages, links, recordings and the Python its pages run. Behaviour: tests_browser/."""
import json
import re
from pathlib import Path

import pytest

from showcase import browser_api, content, matching
from tools.website import build
from tools.website.components import BADGES, scenario
from tools.website.pages import APP_URL, BY_SLUG, GROUPS, PAGES, link

ROOT = Path(__file__).resolve().parents[1]
READY = [p for p in PAGES if p.ready]
INVENTORY = (ROOT / "docs" / "STATIC_SITE_INVENTORY.md").read_text(encoding="utf-8")


def text_of(page) -> str:
    return build.render(page)


def test_menu_matches_the_app():
    """Same groups, same order, same addresses, same titles, same forwards."""
    app = (ROOT / "app.py").read_text(encoding="utf-8")
    for page in PAGES:
        assert f"views/{page.view}.py" in app
        assert page.title in app and page.group in GROUPS
        for address in (page.slug, *page.old):
            assert not address or f'"{address}"' in app, address
    views = {p.stem for p in (ROOT / "showcase" / "views").glob("*.py")} - {"__init__"}
    assert views == {p.view for p in PAGES}
    files = dict(re.findall(r'(\w+) = st\.Page\("showcase/views/(\w+)\.py"', app))
    menu = {group: [files[name] for name in re.findall(r"\w+", names.partition(", *[")[0])]
            for group, names in re.findall(r'^    "(\w+)": \[(.+)\],$', app, re.M)}
    assert menu == {group: [p.view for p in PAGES if p.group == group] for group in GROUPS}


def test_inventory_covers_every_page_parameter_and_recording():
    for page in PAGES:
        assert re.search(rf"\| {re.escape(page.title)} \| `/{page.slug}` \|.*{'✅' if page.ready else '⏳'} \|", INVENTORY), page
        assert all(f"`/{old}`" in INVENTORY for old in page.old)
    used = set()
    for file in (ROOT / "showcase").rglob("*.py"):
        used |= set(re.findall(r'query_params(?:\.get\(|\[)"(\w+)"', file.read_text(encoding="utf-8")))
    assert used and all(f"`{name}`" in INVENTORY for name in used)
    for file in (ROOT / "data").iterdir():
        assert f"data/{file.name}/" in INVENTORY
    for file in (ROOT / "data" / "recordings").glob("*.json"):
        assert f"`data/recordings/{file.name}`" in INVENTORY


@pytest.mark.parametrize("page", READY, ids=lambda p: p.slug or "overview")
def test_page_is_complete(page):
    text = text_of(page)
    assert "{{" not in text and "](page:" not in text
    assert "All data is synthetic" in text and "Plain-English glossary" in text
    for href in re.findall(r'(?:href="|\]\()([^")\s]+)', text):
        if href.startswith("#"):
            slugs = {re.sub(r"[^\w]+", "-", h.lower()).strip("-") for h in re.findall(r"^## (.+)$", text, re.M)}
            assert href[1:] in slugs, href
        elif href.startswith("."):
            target = href.removeprefix("./").partition("?")[0].strip("/")
            assert target in BY_SLUG and BY_SLUG[target].ready, href
        else:
            assert href.startswith("https://"), href


def test_links_follow_a_page_as_it_moves():
    assert link("payments-reconciliation", "step=4") == "./payments-reconciliation/?step=4"
    assert link("guardrails") == APP_URL + "guardrails"


def test_overview_keeps_the_apps_text():
    text = text_of(BY_SLUG[""])
    app = (ROOT / "showcase" / "views" / "overview.py").read_text(encoding="utf-8")
    app = re.sub(r'"\s*\n\s*f?"', "", app)
    for phrase in ("money must move once and balance", "selected demonstrations of transferable principles",
                   "production scale, cost and operations are not claimed"):
        assert phrase in app and phrase in text
    for wanted in (content.POSITIONING, content.PROFESSIONAL_AGENTIC_AI_WORK, *(p["name"] for p in content.PROJECTS),
                   *(r["role"] for r in content.ROLE_PATHS), *(row[0] for row in content.JOURNEY)):
        assert wanted in text.replace("&#x27;", "'"), wanted


def test_replay_shows_the_recording_unchanged():
    recording, notes = scenario()
    assert list(notes["steps"]) == [s["step"] for s in recording["steps"]]
    for step in notes["steps"].values():
        assert step["from"] in notes["lanes"] and step["to"] in notes["lanes"] and step["kind"] in notes["kinds"]
    from html import unescape
    shown = unescape(text_of(BY_SLUG["payments-reconciliation"]))
    for step in recording["steps"]:
        assert step["title"] in shown and step["detail"] in shown
    assert recording["correlation_id"] in shown and BADGES["replay"] in shown


def test_the_browser_and_the_app_classify_alike():
    rows = [dict(zip(matching.COLUMNS, r)) for r in matching.SAMPLE]
    got = json.loads(browser_api.call("reconcile", json.dumps({"rows": rows, "limit": "250.00"})))
    from decimal import Decimal
    assert got["rows"] == matching.classify(rows, Decimal("250.00"))
    assert sum(got["counts"].values()) == len(rows)
    for bad in ("", "abc", "NaN", "Infinity", "-1"):
        assert "error" in browser_api.reconcile(rows, bad)
    assert browser_api.read_csv("\ufeff" + matching.sample_csv())["rows"] == rows
    assert "error" in browser_api.read_csv("not,a,statement\n1,2,3\n")


def test_the_browser_gets_every_module_it_imports():
    """browser_api and what it imports from showcase/ are packed, and nothing outside the standard library is used."""
    import ast
    import sys
    for name in build.MODULES:
        for node in ast.walk(ast.parse((ROOT / "showcase" / name).read_text(encoding="utf-8"))):
            if isinstance(node, ast.ImportFrom) and node.module == "showcase":
                assert all(f"{a.name}.py" in build.MODULES for a in node.names)
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                top = {(node.module or "").split(".")[0]} if isinstance(node, ast.ImportFrom) else {
                    a.name.split(".")[0] for a in node.names}
                assert top <= sys.stdlib_module_names, top


def test_the_app_still_installs_only_streamlit():
    lines = [x for x in (ROOT / "requirements.txt").read_text().splitlines() if x and not x.startswith("#")]
    assert len(lines) == 1 and lines[0].startswith("streamlit")
    assert re.fullmatch(r"[\s\S]*zensical==[\d.]+\n", (ROOT / "tools/website/requirements.txt").read_text())
