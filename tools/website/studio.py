"""Agent Framework Studio: contracts, patterns and a generated scaffold, read from data/studio/."""
from html import escape

from showcase.studio_evidence import EVIDENCE, evidence_url, github_url
from tools.website import pages
from tools.website.parts import ROOT, bullets, card, cards, choices, code, data, details, figure, flow, load, table

DATA = ROOT / "data" / "studio"
FAMILIES = ("E2A", "E2A orchestration", "A2C")
LABELS = {"source-inspected": "Source inspected", "offline-test": "Tested offline", "emulator": "Emulator tested",
          "recorded-cloud": "Cloud recording", "recording": "Offline recording", "illustrative": "Illustrative"}
FLOWS = {
    "llm-only": ["Request", "Model", "Answer"],
    "deterministic": ["Request", "Capability", "Result"],
    "adaptive": ["Question", "AdaptiveEvidenceAgent", "ScopedRead", "Propose"],
    "specialist": ["Parent", "LogicalRead", "Specialist", "Evidence"],
    "governed-workflow": ["Proposal", "Authorize", "BaseWorkflow", "Confirm"],
}
FAMILY = {
    "name": "family",
    "title": "How the frameworks fit together",
    "nodes": {
        "build": ("Build time", "P0 · G2C · A2C · AI-DLC", "sc-person"),
        "app": ("Application", "domain code, tests", ""),
        "adaptive": ("e2a-orchestration", "optional", "sc-agent"),
        "core": ("E2A core", "contracts, governance", ""),
        "bindings": ("Managed providers", "optional bindings", "sc-agent"),
        "external": ("External systems", "models · APIs · stores", ""),
    },
    "wide": (800, 430, {"build": (400, 40), "app": (400, 150), "adaptive": (115, 280), "core": (400, 280),
                        "bindings": (685, 280), "external": (685, 390)}),
    "tall": (370, 640, {"build": (185, 40), "app": (185, 150), "adaptive": (95, 290), "core": (185, 420),
                        "bindings": (275, 290), "external": (275, 590)}),
    "edges": [
        ("scaffolds and verifies", False, {"wide": ("M400 70V116", 490, 98), "tall": ("M185 70V116", 270, 98)}),
        ("composes", False, {"wide": ("M325 180L190 246", 218, 206), "tall": ("M150 180L112 256", 88, 222)}),
        ("extends contracts", False, {"wide": ("M400 180V246", 468, 218), "tall": ("M185 180V386", 185, 346)}),
        ("configures", False, {"wide": ("M475 180L610 246", 586, 206), "tall": ("M220 180L258 256", 284, 222)}),
        ("reuses", False, {"wide": ("M205 280H306", 256, 270), "tall": ("M112 320L150 386", 90, 366)}),
        ("implements", False, {"wide": ("M595 280H494", 545, 270), "tall": ("M245 320L212 386", 276, 366)}),
        ("calls providers", False, {"wide": ("M685 310V356", 630, 338), "tall": ("M345 320V556", 298, 480)}),
        ("tools and adapters", True, {"wide": ("M470 150H782V390H758", 640, 142),
                                      "tall": ("M100 150H4V590H188", 68, 542)}),
    ],
}


def _studio(query: str) -> str:
    return pages.link("framework-studio", query.replace("&", "&amp;"))


def _chips(value) -> str:
    atoms = [value] if isinstance(value, str) else value or []
    return '<span class="sc-atoms">' + " ".join(
        f'<span class="sc-badge sc-e-{a}" title="{escape(EVIDENCE[a])}">{LABELS[a]}</span>' for a in atoms) + "</span>"


def _links(refs) -> str:
    out = []
    for ref in refs:
        label = ref["label"]
        if ref["repo"] == "enterprise-agentic-showcase" and not ref.get("ref") and "(main)" not in label:
            label += " (Showcase main)"
        out.append(f'<a href="{evidence_url(ref)}">{escape(label)}</a> {_chips(ref["evidence_kind"])}')
    return bullets(out) if out else ""


def studio_reuse(arg: str) -> str:
    """Current releases, kept apart from the pinned catalogue."""
    now = load(DATA / "current_reuse.json")
    r = now["releases"]
    items = "".join(
        f'<p><strong>{escape(c["title"])}: {escape(c["technique"])}</strong><br>{escape(c["description"])} '
        f'{escape(c["consumers"])}<br><a href="{c["source"]}">Released source</a> · '
        + " · ".join(f'<a href="{e["url"]}">{escape(e["label"])}</a>' for e in c["evidence"]) + "</p>"
        for c in now["capabilities"])
    return (f'<p>Checked {now["checked_at"]}: E2A {r["e2a"]} · orchestration {r["orchestration"]} · managed providers '
            f'{r["managed_providers"]}. Adapter package {r["adapter_package"]}; Java packages {r["java_packages"]}. '
            f'<a href="{now["compatibility_url"]}">Canonical compatibility guide</a></p>'
            f'<p class="sc-small">{escape(now["scope"])}</p>' + details("How the reusable techniques are applied", items))


def studio_family(arg: str) -> str:
    return figure(FAMILY, "E2A provides contracts for identity, approval and idempotency. Each application configures the "
                  "controls its workload requires. Build-time tools can generate scaffolds. Applications supply their own "
                  "domain logic, configuration and tests.")


def studio_start(arg: str) -> str:
    return cards((card(title, f"<p>{text}</p>", go=f'<a class="sc-primary" href="{_studio("view=" + view)}">{label}</a>')
                  for title, text, label, view in (
        ("Hiring and review", "Follow a business requirement through a governed execution pattern.", "Open Patterns", "patterns"),
        ("Architecture", "Compare framework contracts, ownership and extension points.", "Open Capabilities", "capabilities"),
        ("Engineering", "Inspect a generated project and its verified request.", "Open Build", "build"))), "three")


def studio_demonstrates(arg: str) -> str:
    out = []
    for item in load(DATA / "demonstrates.json")["items"]:
        query = f'view={item["view"]}' + (f'&q={item["catalog_ref"]}' if item.get("catalog_ref") else "")
        out.append(f'<article class="sc-card"><p>{escape(item["claim"])}</p>{_links(item["evidence_refs"])}'
                   f'<p class="sc-go"><a href="{_studio(query)}">{escape(item["label"])}</a></p></article>')
    return cards(out)


def studio_catalog(arg: str) -> str:
    """Every capability. filter.js adds the search; without it the full list shows."""
    groups = load(DATA / "catalog.json")["groups"]
    entries = [e for g in groups for e in g["entries"]]

    def options(values):
        return '<option value="">All</option>' + "".join(f"<option>{escape(v)}</option>" for v in values)
    out = ['<div class="sc-filter"><div class="sc-controls">'
           '<label>Search capabilities <input type="search" data-param="q" placeholder="Dispatcher, approval, budget…"></label>'
           f'<label>Category <select data-field="category">{options(sorted({e["category"] for e in entries}))}</select></label>'
           f'<label>Framework <select data-field="family">{options(FAMILIES)}</select></label></div>'
           f'<p class="sc-small sc-shown" role="status">Showing {len(entries)} of {len(entries)}</p>']
    for g in groups:
        out.append(f'<section class="sc-group"><h3>{escape(g["title"])}</h3>')
        for e in g["entries"]:
            src = e["source"]
            source = github_url(src["repo"], src["path"], src["ref"])
            links = [f'<a href="{source}">Source at pin</a>']
            if e.get("docs_url") and e["docs_url"] != source:
                links.append(f'<a href="{e["docs_url"]}">Docs at pin</a>')
            facts = "".join(f"<p><strong>{label}:</strong> {escape(e[key])}</p>" for key, label in (
                ("use_when", "Use when"), ("avoid_when", "Avoid when"), ("relationship", "Extension / relationship"),
                ("limitations", "Limitations")) if e.get(key))
            text = " ".join(str(e.get(k) or "") for k in ("symbol", "title", "plain_purpose", "family")).lower()
            more = _links(r for r in e.get("evidence_refs", []) if evidence_url(r) != source)
            out.append(f'<details class="sc-entry" data-text="{escape(text)}" data-category="{escape(e["category"])}" '
                       f'data-family="{escape(e["family"])}"><summary><strong>{escape(e["symbol"])}</strong> '
                       f'<span>{escape(e["plain_purpose"])}</span></summary>'
                       f'<p>{_chips(e["evidence_kind"])} {escape(e["family"])} · Package <code>{escape(e["package"])}</code></p>'
                       f'{facts}<p>{" · ".join(links)}</p>{more}</details>')
        out.append("</section>")
    return "".join(out) + '<p class="sc-none" hidden>No symbols match that search.</p></div>'


def studio_compare(arg: str) -> str:
    return table(["Pattern", "When to use", "Material write"],
                 [[p["title"], p["summary"], "yes" if p["id"] == "governed-workflow" else "no"]
                  for p in load(DATA / "patterns.json")["patterns"]])


def studio_patterns(arg: str) -> str:
    panels = []
    for p in load(DATA / "patterns.json")["patterns"]:
        replay, see = p.get("replay") or {}, ""
        if replay:
            query = f'tab={replay["tab"]}' if replay.get("tab") else ""
            see = (f'<p><a class="sc-primary" href="{pages.link(replay["page"].strip("/"), query)}">See it in action: '
                   f'{escape(replay["label"])}</a></p>')
        approval = ('<p class="sc-small">Approval also feeds Authorize when policy requires it.</p>'
                    if p["id"] == "governed-workflow" else "")
        panels.append((p["id"], p["title"], (
            f'<h3>{escape(p["title"])}</h3><p>{_chips(p["evidence_kind"])}</p>{flow(FLOWS[p["id"]])}{approval}'
            f'<p><strong>Business requirement.</strong> {escape(p["business_requirement"])}</p>'
            f'<p><strong>Why this pattern.</strong> {escape(p["why_pattern"])}</p>'
            f'<p class="sc-key">{escape(p["where_seen"])}</p>{see}'
            f'<p><strong>Framework entry point.</strong> <code>{escape(p["entry_point"])}</code></p>'
            f'<p><strong>Reusable capabilities</strong></p>{bullets(escape(c) for c in p["reusable_capabilities"])}'
            + cards([card("Framework owns", f'<p>{escape(p["relationships"])}</p>'),
                     card("Application owns", f'<p>{escape(p["application_owns"])}</p>')])
            + f'<p class="sc-stop"><strong>Enterprise controls.</strong> {escape(p["controls"])}</p>'
            f'<p><strong>Deliberately not used</strong></p>{bullets(escape(x) for x in p["not_used"])}'
            f'<p><strong>Source and evidence</strong></p>{_links(p["source_refs"])}')))
    return choices("pattern", "list", "Execution pattern", panels)


def studio_build(arg: str) -> str:
    f, a2c = load(DATA / "build_fixture.json"), load(DATA / "studio_pins.json")["a2c_framework"]["commit"]
    p = f["provenance"]
    links = ((github_url("a2c-framework", "examples/requests/python-gcp-service.json", a2c), "Exact request at pin"),
             (github_url("a2c-framework", "examples/requests", a2c, directory=True), "A2C examples/requests at pin"),
             (github_url("a2c-framework", "README.md", a2c), "A2C README at pin"))
    transcript = "https://github.com/subhamviky/enterprise-agentic-showcase/blob/main/data/studio/build_verification.txt"
    return (
        f'<h3>{escape(f["title"])}</h3><p>Explore an offline scaffold produced by P0, G2C and A2C. Commands are shown for '
        f'local use. {_chips(p["evidence_kind"])}</p>'
        f'<p><strong>Business requirement.</strong> {escape(f["business_requirement"])}</p>'
        + cards(card(s["title"], f'<p>{escape(s["summary"])}</p>') for s in f["stages"])
        + f'<p class="sc-small">{escape(p["scaffold_note"])}</p>'
        + details("How this fixture was produced", f'<p><strong>Command</strong></p>{code(p["generator_command"])}'
                  f'<p>A2C <code>{p["a2c_tag"]}</code> at <code>{p["a2c_commit"][:12]}</code>. Request sha256 '
                  f'<code>{p["request_sha256"]}</code>. {escape(p["generated_tests"])}</p>'
                  f'<p><a href="{transcript}">Reproduction transcript</a></p>')
        + "<h3>Inspect the scaffold</h3>"
        + details("Validated request and local CLI", data(f["request"]) + code(f["cli"]) + f'<p>{escape(f["cli_note"])}</p>')
        + details("Representative project tree", code("\n".join(f["project_tree"]))).replace("<details>", "<details open>")
        + details("Generated class and extension points", code(f["representative_class"]))
        + '<p class="sc-stop">The generator provides the class shell, the hook names and a placeholder '
          "<code>_evaluate_output</code> that returns <code>1.0</code>. The application must add acceptance criteria (valid "
          "JSON, required fields, citations). Returning 1.0 accepts any parseable output. It is not completed business "
          "logic.</p>"
        + cards([card("Framework-owned", bullets(escape(x) for x in f["framework_owns"])),
                 card("Application-owned", bullets(escape(x) for x in f["application_owns"]))])
        + "<p>The image-py-service scaffold is a verified generation example. It is not the Finance GenAI Assistant. The "
          "assistant is a completed application that consumes the same contracts.</p>"
        + bullets(f'<a href="{url}">{label}</a>' for url, label in links))


def studio_snapshot(arg: str) -> str:
    pins = load(DATA / "studio_pins.json")
    rows = [pins[k] for k in ("e2a_framework", "e2a_orchestration", "a2c_framework", "e2a_managed_providers")]
    body = (f'<p>Snapshot dated {pins["generated_at"]}; not the current release matrix.</p>'
            + bullets(f'{escape(r["repo"].split("/")[1])} <code>{r.get("tag") or r["version"]}</code> '
                      f'(<code>{r["commit"][:12]}…</code>) · <a href="'
                      f'{github_url(r["repo"].split("/")[1], "pyproject.toml", r["commit"])}">manifest at pin</a>' for r in rows)
            + f'<p>{escape(pins["compatibility_note"])}</p>')
    return details("Verified Studio source snapshot (historical)", body)


def evidence_key(arg: str) -> str:
    return details("How to read the evidence labels", bullets(f"{_chips(k)} {escape(v)}" for k, v in EVIDENCE.items()))


COMPONENTS = {f.__name__: f for f in (studio_reuse, studio_family, studio_start, studio_demonstrates, studio_catalog,
                                      studio_compare, studio_patterns, studio_build, studio_snapshot, evidence_key)}
