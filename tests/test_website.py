"""The website's content: pages, links, recordings and the Python its pages run. Behaviour: tests_browser/."""
import json
import re
from pathlib import Path

import pytest

from showcase import browser_api, content, matching
from tools.website import build
from tools.website.components import BADGES, scenario
from tools.website.pages import BY_SLUG, GROUPS, PAGES, link

ROOT = Path(__file__).resolve().parents[1]
INVENTORY = (ROOT / "docs" / "STATIC_SITE_INVENTORY.md").read_text(encoding="utf-8")


def text_of(page) -> str:
    return build.render(page)


def test_addresses_are_unique_and_every_page_is_in_a_group():
    addresses = [a for p in PAGES for a in (p.slug, *p.old)]
    assert len(addresses) == len(set(addresses)) and {p.group for p in PAGES} == set(GROUPS)
    assert {p.stem for p in (ROOT / "web").glob("*.md")} == {p.slug or "index" for p in PAGES}


def test_inventory_covers_every_page_parameter_and_recording():
    for page in PAGES:
        assert re.search(rf"\| {re.escape(page.title)} \| `/{page.slug}` \|.*✅ \|", INVENTORY), page
        assert all(f"`/{old}`" in INVENTORY for old in page.old)
    for file in (ROOT / "data").iterdir():
        assert f"data/{file.name}/" in INVENTORY
    for file in (ROOT / "data" / "recordings").glob("*.json"):
        assert f"`data/recordings/{file.name}`" in INVENTORY


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.slug or "overview")
def test_page_is_complete(page):
    text = text_of(page)
    assert "{{" not in text and "](page:" not in text
    assert "All data is synthetic" in text and "Plain-English glossary" in text
    def headings(of: str) -> set[str]:
        return {re.sub(r"[^\w]+", "-", h.lower()).strip("-") for h in re.findall(r"^## (.+)$", of, re.M)}
    for href in re.findall(r'(?:href="|\]\()([^")\s]+)', text):
        if href.startswith("#"):
            assert href[1:] in headings(text), href
        elif href.startswith(".") and not href.startswith("./assets/"):
            path, _, part = href.removeprefix("./").partition("#")
            target = path.partition("?")[0].strip("/")
            assert target in BY_SLUG, href
            assert not part or part in headings(text_of(BY_SLUG[target])), href
        elif href.startswith("./assets/"):
            assert href.startswith("./assets/figures/"), href
        else:
            assert href.startswith("https://"), href


def test_links_follow_a_page_as_it_moves():
    assert link("payments-reconciliation", "step=4") == "./payments-reconciliation/?step=4"
    assert link("request-builder", "scenario=x") == "./request-builder/?scenario=x"


def test_overview_states_its_positioning_and_limits():
    text = text_of(BY_SLUG[""])
    for phrase in ("money must move once and balance", "selected demonstrations of transferable principles",
                   "production scale, cost and operations are not claimed"):
        assert phrase in text
    for wanted in (content.POSITIONING, content.PROFESSIONAL_AGENTIC_AI_WORK, *(p["name"] for p in content.PROJECTS),
                   *(r["role"] for r in content.ROLE_PATHS)):
        assert wanted in text.replace("&#x27;", "'"), wanted


def test_every_page_and_result_says_how_far_it_is_proven():
    from tools.website.evidence import evidence
    from tools.website.levels import LEVELS, NOT_HERE, PAGE_LEVELS
    assert set(PAGE_LEVELS) == {p.slug for p in PAGES} - {"", "evidence"}          # those two show all four levels
    for slug, (name, detail, note) in PAGE_LEVELS.items():
        assert name in LEVELS and text_of(BY_SLUG[slug]).count('class="sc-proof"') == 1 and note.endswith("."), slug
    for result in evidence()["results"]:
        assert result["level"] in LEVELS and result["with"], result["title"]
    used = [entry[0] for entry in PAGE_LEVELS.values()] + [r["level"] for r in evidence()["results"]]
    assert "production" not in used                                                # nothing here runs in production
    assert all(detail for name, detail, _ in PAGE_LEVELS.values() if name == "recorded")
    for slug in ("", "evidence"):
        assert NOT_HERE in text_of(BY_SLUG[slug]) and text_of(BY_SLUG[slug]).count("sc-l-") >= len(LEVELS)


def test_the_overview_opens_with_time_then_role_then_evidence():
    text = text_of(BY_SLUG[""])
    order = [text.index(part) for part in ("5 minutes", "20 minutes", "Hands-on", *(r["role"] for r in content.ROLE_PATHS), "sc-levels")]
    assert order == sorted(order)
    minutes = {total: sum(map(int, re.findall(r"\((\d+)&nbsp;min\)", card))) for total, card in
               zip((5, 20), re.findall(r'<ol class="sc-path">.*?</ol>', text))}
    assert minutes == {5: 5, 20: 20}
    assert all(row[0] in text_of(BY_SLUG["reading-guide"]) for row in content.JOURNEY)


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


def test_the_browser_classifies_like_the_module():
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
    packed = {f.relative_to(ROOT).as_posix() for pattern in build.MODULES for f in ROOT.glob(pattern)}
    for name in (n for n in packed if n.startswith("showcase/")):
        for node in ast.walk(ast.parse((ROOT / name).read_text(encoding="utf-8"))):
            if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("showcase"):
                folder = node.module.replace(".", "/")
                for wanted in node.names:                                     # a module, or a name inside one
                    file = f"{folder}/{wanted.name}.py"
                    assert (file if (ROOT / file).exists() else
                            f"{folder}.py" if (ROOT / f"{folder}.py").exists() else f"{folder}/__init__.py") in packed
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                top = {(node.module or "").split(".")[0]} if isinstance(node, ast.ImportFrom) else {
                    a.name.split(".")[0] for a in node.names}
                assert top <= sys.stdlib_module_names | {"kernel"}, (name, top)      # kernel: data/algorithms


def test_the_forwarding_page_installs_only_streamlit():
    lines = [x for x in (ROOT / "requirements.txt").read_text().splitlines() if x and not x.startswith("#")]
    assert len(lines) == 1 and lines[0].startswith("streamlit")
    assert re.fullmatch(r"[\s\S]*zensical==[\d.]+\n", (ROOT / "tools/website/requirements.txt").read_text())


def plain(text: str) -> str:
    """Text without Markdown or HTML, so strings of the data and the website's pages compare."""
    from html import unescape
    text = re.sub(r":\w+-badge\[", "", re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text))
    text = unescape(re.sub(r"<[^>]+>", " ", text))
    return re.sub(r"[\W_]+", " ", text).strip().lower()


def test_every_recorded_item_is_on_the_assistant_page():
    from html import unescape
    shown = unescape(text_of(BY_SLUG["finance-assistant"]))
    recorded = json.loads((ROOT / "data/recordings/assistant_standins.json").read_text(encoding="utf-8"))["items"]
    for item in recorded:
        assert json.dumps(item, indent=2, ensure_ascii=False) in shown, item["id"]
    for name, key in (("adaptive_conversation", "turns"), ("engineering_aidlc", "steps")):
        for step in json.loads((ROOT / f"data/recordings/{name}.json").read_text(encoding="utf-8"))[key]:
            assert step["label"] in shown


def test_studio_shows_the_whole_catalogue_and_every_pattern():
    text = plain(text_of(BY_SLUG["framework-studio"]))
    data = ROOT / "data" / "studio"
    for group in json.loads((data / "catalog.json").read_text(encoding="utf-8"))["groups"]:
        for entry in group["entries"]:
            for key in ("symbol", "plain_purpose", "use_when", "avoid_when", "relationship", "limitations"):
                assert plain(entry.get(key) or "") in text, (entry["id"], key)
    for pattern in json.loads((data / "patterns.json").read_text(encoding="utf-8"))["patterns"]:
        for key in ("business_requirement", "why_pattern", "controls", "application_owns", "relationships", "where_seen"):
            assert plain(pattern[key]) in text, (pattern["id"], key)


def test_providers_show_every_tier_profile_and_matrix_row():
    from showcase import providers as pv
    text = plain(text_of(BY_SLUG["managed-providers"]))
    for t in pv.TIERS:
        assert all(plain(t[k]) in text for k in ("name", "question", "keeps", "replaces")), t["id"]
    for p in pv.profiles().values():
        assert plain(p["description"]) in text and all(plain(pv.bound_class(c)) in text for c in p["bindings"].values())
    for heading in ("### 3.1 Every combination, with its document", "### 3.2 Reading the matrix",
                    "## 5. What each cloud contributes around the model"):
        for cell in re.split(r"[|\n]", pv.matrix_section(heading)):
            assert re.fullmatch(r"[\s-]*", cell) or plain(cell) in text, cell


def test_a_busy_server_is_asked_again(monkeypatch):
    import io
    import urllib.request
    from urllib.error import HTTPError
    from tools.website import build
    answers = [HTTPError("u", 503, "busy", {}, None), TimeoutError(), io.BytesIO(b"file"), HTTPError("u", 404, "gone", {}, None)]

    def answer(url, timeout):
        got = answers.pop(0)
        if isinstance(got, Exception):
            raise got
        return got
    monkeypatch.setattr(urllib.request, "urlopen", answer)
    assert build.download("u", waits=(0, 0, 0)) == b"file"
    with pytest.raises(HTTPError):
        build.download("u", waits=(0, 0, 0))
    assert not answers


def test_the_reading_guide_shows_every_path_and_document_of_the_guide_in_docs():
    from html import unescape
    from tools.website import guide
    page = unescape(text_of(BY_SLUG["reading-guide"]))
    text = guide.section("Start here: choose a reading path") + guide.section("Source-of-truth documentation")
    paths = [r for r in guide.rows(guide.section("Start here: choose a reading path")) if " → " in r[1]]
    assert len(paths) == 10 and all(name in page for name, _ in paths)
    for line in (line for line in text.splitlines() if line.startswith("|")):
        for label, target in re.findall(r"\[([^\]]+)\]\((https://[^)]+)\)", line):
            if not guide.SHOWCASE.match(target):
                assert f'href="{target}"' in page, label
    assert "streamlit" not in page.lower()                                   # links to the showcase open this website
    for address in ("https://subhamviky.github.io/enterprise-agentic-showcase/finance-assistant?tab=adaptive",
                    "https://subhamviky.github.io/enterprise-agentic-showcase/finance-assistant/?tab=adaptive"):
        assert guide.html(f"[a]({address})") == '<a href="./finance-assistant/?tab=adaptive">a</a>'
    with pytest.raises(KeyError):
        guide.html("[a](https://subhamviky.github.io/enterprise-agentic-showcase/no-such-page/)")


def test_every_result_has_limits_and_a_source_that_can_be_checked():
    from tools.verify_request_schema import evidence, pins, quotes
    data = evidence()
    for r in data["results"]:
        assert all(r[k] for k in ("kind", "date", "title", "ran", "result", "limits")), r["title"]
        assert bool(r["source"]) == bool(r["quotes"]) and (r["source"] or "](page:" in r["result"])
    assert {source for source, _ in quotes(data)} == set(data["sources"])
    for s in data["sources"].values():
        assert re.fullmatch(r"[0-9a-f]{40}", s["commit"]) and (s["repo"], s["commit"]) in pins()
    steps = json.loads((ROOT / "data/recordings/cloud_scenario.json").read_text(encoding="utf-8"))["steps"]
    assert any(f"All {len(steps)} recorded steps" in r["result"] for r in data["results"])


def test_the_link_check_tells_gone_from_busy(tmp_path, capsys):
    from http.server import BaseHTTPRequestHandler, HTTPServer
    from threading import Thread
    from tools import check_links

    class Server(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(int(self.path.strip("/")))
            self.end_headers()

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Server)
    Thread(target=server.serve_forever, daemon=True).start()
    root = f"http://127.0.0.1:{server.server_port}"
    try:
        states = [check_links.check(f"{root}/{code}", waits=())[0] for code in (200, 404, 410, 403, 429, 503)]
        assert states == ["ok", "gone", "gone", "not checked", "not checked", "not checked"]
        page = tmp_path / "docs" / "index.html"
        page.parent.mkdir()
        page.write_text(f'<a class="x" href="{root}/200#part">a</a> <a href={root}/404>b</a> <a href="{check_links.OWN}">c</a>')
        assert set(check_links.addresses(tmp_path)) == {f"{root}/200", f"{root}/404"}
        assert check_links.main(["--site", str(tmp_path)]) == 1
        assert f"gone (404): {root}/404" in capsys.readouterr().out
    finally:
        server.shutdown()


def test_links_into_this_repository_name_a_file_that_exists():
    for page in PAGES:
        for path in re.findall(r"/enterprise-agentic-showcase/(?:blob|tree)/main/([^\"#)\s]+)", text_of(page)):
            assert (ROOT / path).exists(), f"{page.title} links to {path}"


def test_every_page_says_where_to_continue():
    """All pages but the overview, which lists every page: the same kinds in the same order, one of them on this website."""
    from tools.website.related import KINDS, MOST, RELATED, address
    assert set(RELATED) == {p.slug for p in PAGES} - {""}
    for slug, (repository, links) in RELATED.items():
        kinds = [KINDS.index(kind) for kind, _, _ in links]
        targets = [target for _, target, _ in links]
        assert kinds == sorted(kinds) and 3 <= len(links) <= MOST and len(set(targets)) == len(targets), slug
        assert f"showcase:{slug}" not in targets and any(t.startswith("showcase:") for t in targets), slug
        text = text_of(BY_SLUG[slug])
        assert text.count('class="sc-trail"') == text.count('class="sc-continue"') == 1, slug
        assert f"{content.GH}/{repository}" in text and all(address(t)[1] in text for t in targets), slug
