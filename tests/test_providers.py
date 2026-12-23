"""The managed AI providers page: the copies are the pinned files, the reader agrees with them, and the page behaves."""
import hashlib
import re

import pytest
from streamlit.testing.v1 import AppTest

from showcase import providers as pv

PAGE = str(pv.ROOT / "showcase" / "views" / "managed_providers.py")


def page(**query):
    at = AppTest.from_file(PAGE, default_timeout=30)
    for k, v in query.items():
        at.query_params[k] = v
    return at.run()


def text(at):
    return " ".join([m.value for m in at.markdown] + [c.value for c in at.caption])


# ---------------------------------------------------------------------------- the copies and the reader
def test_the_copies_are_the_pinned_files():
    src = pv.source()
    assert src["repo"] == "subhamviky/e2a-managed-providers" and len(src["commit"]) == 40
    for name, f in src["files"].items():
        assert hashlib.sha256((pv.DATA / name).read_bytes()).hexdigest() == f["sha256"], name
        assert f["url"] == f"https://github.com/{src['repo']}/blob/{src['commit']}/{f['path']}"


def test_every_profile_is_read_and_described():
    profiles = pv.profiles()
    assert set(profiles) == set(pv.PROFILES) == {"anthropic_bedrock", "anthropic_claude_platform_aws", "openai_azure",
                                                  "google_vertex", "gemini_api", "ogx_aws"}
    for name, p in profiles.items():
        assert p["name"] == name and p["cloud"] in {"aws", "gcp", "azure"} and p["extends"] == p["cloud"]
        assert p["features"] and "llm_service" in p["bindings"] and len(p["description"]) > 80


def test_the_parser_reads_the_subset_the_profiles_use():
    p = pv.parse_profile("name: x\n# c\nfeatures: [a, b,\n           c]\ndescription: >\n  one\n  two\n"
                         "bindings:\n  llm_service: m.n:Cls\n  # c\n  reranker: m:R\nconfig:\n  k: v\n")
    assert p == {"name": "x", "features": ["a", "b", "c"], "description": "one two",
                 "bindings": {"llm_service": "m.n:Cls", "reranker": "m:R"}}


def test_tiers_use_only_real_capabilities_and_seams():
    caps = pv.capabilities()
    assert len(caps) >= 20 and caps["tool_use"]["group"] == "model calls"
    seams = {s for p in pv.profiles().values() for s in p["bindings"]} | {"rag_pipeline"}
    for t in pv.TIERS:
        assert all(f in caps for f in t["features"]), t["id"]
        assert all(s in seams for s in t["seams"]), t["id"]
        assert t["keeps"] and t["replaces"] and t["section"]


def test_offerings_come_from_the_profiles():
    bedrock = pv.profiles()["anthropic_bedrock"]
    rag = pv.offering(bedrock, pv.tier("rag"))
    assert rag["classes"]["reranker"] == "BedrockReranker" and "rerank" in rag["features"]
    gemini = pv.profiles()["gemini_api"]
    assert pv.coverage(pv.tier("runtime"))["gemini_api"] == "E2A's own"          # no managed runtime bound
    assert "managed_agent_runtime" not in gemini["features"]
    assert pv.coverage(pv.tier("runtime"))["anthropic_bedrock"] == "Managed · 1/1"


def test_matrix_sections_link_to_the_pinned_commit():
    body = pv.matrix_section("### 3.1 Every combination, with its document")
    assert body.startswith("| Model family | AWS |") and "Claude" in body and "Llama" in body
    links = re.findall(r"\]\(([^)]+)\)", body)
    assert links and all(link.startswith(f"{pv.GH}/blob/{pv.source()['commit']}/docs/design/") for link in links)
    assert "../" not in body and "![" not in body


def test_only_permitted_live_wording():
    lives = {n: p["live"][0] for n, p in pv.PROFILES.items() if "live" in p}
    assert lives == {"gemini_api": "Live free-tier run recorded on 2026-12-21; CI replays the recording."}


# ---------------------------------------------------------------------------- the page
def test_page_opens_on_rag_and_shows_the_matrix():
    at = page()
    assert not at.exception, at.exception
    assert "#### RAG (retrieval-augmented answers)" in text(at)
    grid = at.dataframe[0].value
    assert list(grid["Kind of AI call"]) == [t["name"] for t in pv.TIERS]
    assert "production ready" not in text(at).lower()


@pytest.mark.parametrize("tier", [t["id"] for t in pv.TIERS])
def test_every_tier_renders(tier):
    at = page(tier=tier)
    assert not at.exception, at.exception
    assert f"#### {pv.tier(tier)['name']}" in text(at)
    assert "E2A keeps" in text(at) and "A managed service supplies" in text(at)


def test_provider_tab_shows_evidence():
    at = page(profile="gemini_api")
    assert not at.exception, at.exception
    t = text(at)
    assert "Live free-tier run recorded on 2026-12-21; CI replays the recording." in t
    assert "Gemini Developer API" in t
    at = page(profile="openai_azure")
    assert "Live free-tier" not in text(at)
