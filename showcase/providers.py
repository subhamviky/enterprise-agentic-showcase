"""Managed AI providers, read from pinned copies of e2a-managed-providers: no provider code is imported.

data/providers/ holds byte-for-byte copies of the ten provider profiles (YAML), the package's
Capability enum (capabilities.py) and the models x clouds matrix (MODEL_CLOUD_MATRIX.md), at the
commit in data/providers/source.json. tools/verify_request_schema.py compares the copies with
that commit.

What each provider offers (its features and the class bound to each seam) is read from the
profiles. What E2A keeps and what a managed service may replace is the core design's disposition
model (docs/design/core/E2A_MANAGED_PROVIDERS_CORE_DESIGN.md, Sections 2 to 4), summarised per
capability tier in TIERS below; each tier names the section it comes from.
"""
from __future__ import annotations

import ast
import json
import re
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "providers"
GH = "https://github.com/subhamviky/e2a-managed-providers"


@lru_cache(maxsize=1)
def source() -> dict:
    return json.loads((DATA / "source.json").read_text(encoding="utf-8"))


def pinned_url(path: str) -> str:
    """A link to a file of e2a-managed-providers at the pinned commit."""
    return f"{GH}/blob/{source()['commit']}/{path}"


def raw_url(path: str) -> str:
    return f"https://raw.githubusercontent.com/subhamviky/e2a-managed-providers/{source()['commit']}/{path}"


# ---------------------------------------------------------------------------- profiles
def parse_profile(text: str) -> dict:
    """The keys this page needs from a provider profile: name, provider, cloud, extends, description,
    features and bindings. The profiles use a small YAML subset (scalars, one folded scalar, one flow
    list over several lines, one-level mappings), so a full YAML parser is not needed."""
    out: dict = {"bindings": {}}
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#") or line.startswith(" "):
            i += 1
            continue
        key, _, rest = line.partition(":")
        rest = rest.strip()
        if key == "description" and rest == ">":
            body = []
            i += 1
            while i < len(lines) and (lines[i].startswith(" ") or not lines[i].strip()):
                body.append(lines[i].strip())
                i += 1
            out["description"] = " ".join(b for b in body if b)
            continue
        if key == "features":
            flow = rest
            while "]" not in flow:
                i += 1
                flow += " " + lines[i].strip()
            out["features"] = [f.strip() for f in flow.strip("[] ").split(",") if f.strip()]
        elif key == "bindings":
            i += 1
            while i < len(lines) and (lines[i].startswith("  ") or not lines[i].strip()):
                if lines[i].strip() and not lines[i].strip().startswith("#"):
                    seam, _, target = lines[i].strip().partition(":")
                    out["bindings"][seam.strip()] = target.strip()
                i += 1
            continue
        elif key in ("name", "provider", "cloud", "extends"):
            out[key] = rest
        i += 1
    return out


def bound_class(target: str) -> str:
    """'e2a_managed.clouds.aws.bedrock:BedrockReranker' -> 'BedrockReranker'."""
    return target.rpartition(":")[2]


# Facts about each profile that the YAML does not carry: who the model provider is, the hosting
# pattern (core design 3.2 and 3.5; the direct API designs for gemini_api and grok_api), the provider design
# document, and the evidence beyond the offline tests every profile has.
PROFILES = {
    "anthropic_bedrock": {
        "short": "Claude · Bedrock", "label": "Claude on Amazon Bedrock", "family": "Claude", "pattern": "P3 cloud-operated distribution",
        "doc": "docs/design/anthropic/CLAUDE_ON_AMAZON_BEDROCK_DESIGN.md",
        "hld": "docs/design/anthropic/images/b1_bedrock_hld.png"},
    "anthropic_claude_platform_aws": {
        "short": "Claude Platform · AWS", "label": "Claude Platform on AWS", "family": "Claude", "pattern": "P2 provider platform through a cloud account",
        "doc": "docs/design/anthropic/ANTHROPIC_OPERATED_CLAUDE_DESIGN.md",
        "hld": "docs/design/anthropic/images/a1_anthropic_operated_hld.png"},
    "openai_azure": {
        "short": "OpenAI · Foundry", "label": "OpenAI in Microsoft Foundry", "family": "OpenAI GPT", "pattern": "P3 cloud-operated distribution",
        "doc": "docs/design/openai/OPENAI_IN_MICROSOFT_FOUNDRY_DESIGN.md",
        "hld": "docs/design/openai/images/f1_foundry_openai_hld.png"},
    "google_vertex": {
        "short": "Gemini · Google Cloud", "label": "Gemini on Google Cloud Agent Platform", "family": "Gemini", "pattern": "P3 cloud-operated distribution",
        "doc": "docs/design/gemini/GEMINI_ON_GOOGLE_CLOUD_DESIGN.md",
        "hld": "docs/design/gemini/images/gc1_gemini_google_cloud_hld.png"},
    "gemini_api": {
        "short": "Gemini API", "label": "Gemini Developer API (free tier)", "family": "Gemini", "pattern": "P1 direct provider API",
        "doc": "docs/design/gemini/GEMINI_API_DESIGN.md",
        "hld": "docs/design/gemini/images/gm1_gemini_api_hld.png",
        "live": ("Live free-tier run recorded on 2026-12-21; CI replays the recording.",
                 "docs/design/evidence/live-gemini-20261221.md")},
    "ogx_aws": {
        "short": "Llama · OGX on AWS", "label": "Llama on Amazon Bedrock through OGX", "family": "Llama", "pattern": "P3 and P5 (Bedrock behind OGX)",
        "doc": "docs/design/meta/OGX_SELF_HOSTED_LLAMA_DESIGN.md",
        "hld": "docs/design/meta/images/x1_ogx_hld.png"},
    "grok_api": {
        "short": "Grok API", "label": "Grok API", "family": "Grok", "pattern": "P1 direct provider API",
        "doc": "docs/design/grok/GROK_API_DESIGN.md",
        "hld": "docs/design/grok/images/x1_grok_api_hld.png"},
    "grok_azure": {
        "short": "Grok · Foundry", "label": "Grok in Microsoft Foundry", "family": "Grok", "pattern": "P3 cloud-operated distribution",
        "doc": "docs/design/grok/GROK_IN_MICROSOFT_FOUNDRY_DESIGN.md",
        "hld": "docs/design/grok/images/x3_foundry_grok_hld.png"},
    "grok_bedrock": {
        "short": "Grok · Bedrock", "label": "Grok on Amazon Bedrock", "family": "Grok", "pattern": "P3 cloud-operated distribution",
        "doc": "docs/design/grok/GROK_ON_AMAZON_BEDROCK_DESIGN.md",
        "hld": "docs/design/grok/images/x4_bedrock_grok_hld.png"},
    "grok_vertex": {
        "short": "Grok · Google Cloud", "label": "Grok on Google Cloud", "family": "Grok", "pattern": "P3 cloud-operated distribution",
        "doc": "docs/design/grok/GROK_ON_GOOGLE_CLOUD_DESIGN.md",
        "hld": "docs/design/grok/images/x5_google_grok_hld.png"},
}
EVIDENCE = ("Implemented: exercised by this repository's offline tests (contract suites, emulators, replay of "
            "real SDK traffic). Not proof of a provider's production behaviour.")


@lru_cache(maxsize=1)
def profiles() -> dict[str, dict]:
    out = {}
    for name in PROFILES:
        p = parse_profile((DATA / f"{name}.yaml").read_text(encoding="utf-8"))
        out[name] = {**p, **PROFILES[name], "file": source()["files"][f"{name}.yaml"]}
    return out


# ---------------------------------------------------------------------------- capabilities
@lru_cache(maxsize=1)
def capabilities() -> dict[str, dict]:
    """The Capability enum from the pinned capabilities.py: value -> {name, group, note}."""
    text = (DATA / "capabilities.py").read_text(encoding="utf-8")
    out, group = {}, ""
    body = text[text.index("class Capability"):text.index("\n\n\n", text.index("class Capability"))]
    for line in body.splitlines()[1:]:
        s = line.strip()
        if s.startswith("#"):
            group = s.lstrip("# ").strip()
            continue
        m = re.match(r'([A-Z_]+)\s*=\s*("[^"]+")\s*(?:#\s*(.*))?$', s)
        if m:
            out[ast.literal_eval(m.group(2))] = {"name": m.group(1), "group": group, "note": m.group(3) or ""}
    return out


# ---------------------------------------------------------------------------- capability tiers
# The first level of the page. Each tier is a kind of AI call a business asks for; "features" are
# Capability values from the profiles, "seams" are the profile bindings that implement them.
# "keeps" and "replaces" summarise the core design's disposition model for that tier.
TIERS = [
    {"id": "deterministic", "name": "Deterministic (no model)",
     "question": "The answer must be exact and repeatable: a posting, a settlement, a rule.",
     "features": ["idempotency_store", "checkpoint_store"], "seams": [],
     "keeps": "The whole call. Workflow claim and idempotency, checkpoint and resume, the material-effect "
              "boundary and the physical outcome stay E2A's (RETAIN). E2A's deterministic CQRS profile runs "
              "these services with no model at all.",
     "replaces": "Only storage: the cloud's store (DynamoDB, Firestore, Cosmos DB) is bound to E2A's store "
                 "ports, while E2A keeps the state machine (REPLACE storage, state machine RETAIN).",
     "section": "4.1 and 4.3", "figure": "docs/design/core/images/05_seq_transactional.png"},
    {"id": "llm_only", "name": "LLM only (reasoning, no tools)",
     "question": "Summarise, classify, extract or draft, with no effect on any system.",
     "features": ["structured_output", "streaming", "prompt_caching", "reasoning_effort", "batch"],
     "seams": ["llm_service"],
     "keeps": "The outer contract of an inference call: the deadline, the canonical entry, one retry authority "
              "(provider SDK retries set to 0) and a typed result. E2A still validates the output contract.",
     "replaces": "Native model features replace E2A's own implementations: structured output, prompt caching "
                 "and reasoning control. A reasoning-only agent (LLMOnlyAgent) is a REPLACE candidate: it has "
                 "no material invariant to keep.",
     "section": "4.1 and 4.3", "figure": None},
    {"id": "safe_call", "name": "Safe agent call (guardrails and refusals)",
     "question": "A model answers customers or staff: unsafe input and output must be stopped, refusals handled.",
     "features": ["guardrails", "refusal_fallback", "refusal_fallback_server", "prompt_registry"],
     "seams": ["guardrail_stage", "prompt_registry"],
     "keeps": "The order of governance stages, fail-closed behaviour and the typed outcome (REFUSED versus "
              "FAILED); business authorisation, which provider safety is not.",
     "replaces": "The safety classifier itself (Bedrock Guardrails, Model Armor, Azure AI Content Safety) runs "
                 "as an E2A ingress stage (EXTEND). A provider refusal is mapped to E2A's ModelRefusal (ADAPT); "
                 "a provider-native fallback runs first, then E2A's model routes (COMPOSE). Prompts may live in "
                 "a managed prompt registry (REPLACE).",
     "section": "4.1 and 4.3", "figure": "docs/design/openai/images/f2_seq_foundry_guarded_call.png"},
    {"id": "tool_call", "name": "Tool call (reads and actions)",
     "question": "The model looks up data or proposes an action in a system of record.",
     "features": ["tool_use"], "seams": ["llm_service"],
     "keeps": "Tool policy, io_read and io_modify, approval and the physical outcome. A material effect (a "
              "payment, a posting) goes through E2A's io_modify and is confirmed against the system of record, "
              "never inferred from model output (RETAIN).",
     "replaces": "The model's native message and tool-call format is mapped to E2A's canonical input "
                 "(_build_messages: ADAPT). The provider never owns business idempotency, approval or "
                 "system-of-record truth.",
     "section": "3.3 and 4.3", "figure": "docs/design/core/images/05_seq_transactional.png"},
    {"id": "rag", "name": "RAG (retrieval-augmented answers)",
     "question": "Answers must cite the company's own documents and policies.",
     "features": ["embeddings", "vector_search", "hybrid_search", "rerank", "managed_retrieval"],
     "seams": ["embedding_model", "vector_index", "reranker", "rag_pipeline"],
     "keeps": "The ports, the tenant namespace of the index and answer acceptance (RETAIN): a managed index "
              "never decides whether an answer is good enough to return.",
     "replaces": "Embedding, vector index and reranking are managed services behind E2A's ports (REPLACE "
                 "implementation). Fully managed retrieval may replace the pipeline when the replacement gate "
                 "holds; otherwise the managed parts are composed (COMPOSE).",
     "section": "3.3 and 4.1", "figure": "docs/design/core/images/11_rag_choice.png"},
    {"id": "mcp", "name": "MCP (tools over the Model Context Protocol)",
     "question": "Tools are published once as MCP servers and reused by many agents.",
     "features": ["mcp_connector", "mcp_gateway"], "seams": ["mcp_gateway_tool"],
     "keeps": "Tenant and tool policy around every MCP call, and material effects (RETAIN unless the "
              "replacement gate is proven).",
     "replaces": "The transport: a managed MCP gateway (AgentCore Gateway, API Management, an IAP-fronted "
                 "gateway) or the provider's own MCP connector (REPLACE transport; EXTEND with policy).",
     "section": "3.3 and 4.1", "figure": "docs/design/anthropic/images/a2_seq_managed_agents_mcp.png"},
    {"id": "runtime", "name": "Managed agent runtime (delegated loop)",
     "question": "A provider's or a cloud's agent service runs the agent loop for a bounded task.",
     "features": ["managed_agent_runtime"], "seams": ["delegated_runtime"],
     "keeps": "Everything with a material effect. The managed runtime gets read tools only: a material tool "
              "is refused (MaterialToolRefused) and delegated_max_turns bounds the loop. Material or durable "
              "workflows keep E2A's workflow (RETAIN).",
     "replaces": "The agent loop itself, for a contained read-only workflow (conditional REPLACE of the "
                 "workflow; EXTEND of the runtime).",
     "section": "3.3 and 4.3", "figure": "docs/design/core/images/06_seq_delegated_read_only.png"},
    {"id": "operations", "name": "Operations (telemetry, infrastructure, release)",
     "question": "The service must be observable, reproducible and released through a gate.",
     "features": ["telemetry", "infra_as_code", "release_pipeline"],
     "seams": ["observability_engine", "infra_provisioner", "release_pipeline"],
     "keeps": "E2A context in every trace, and the intent and evidence gates of a release (RETAIN).",
     "replaces": "Physical rendering: the cloud's monitoring, Terraform rendering and CI (REPLACE physical "
                 "rendering; EXTEND telemetry with E2A context).",
     "section": "4.1", "figure": None},
]


# How the core design decides each responsibility, and the evidence labels its documents use.
DISPOSITIONS = [
    {"Disposition": "RETAIN", "Rule": "No managed service supplies the enterprise guarantee",
     "Result": "E2A's template method or port stays authoritative"},
    {"Disposition": "REPLACE", "Rule": "A managed service supplies the capability and every point of the gate",
     "Result": "Bind the managed service to the seam directly; remove E2A's duplicate"},
    {"Disposition": "EXTEND", "Rule": "A managed service does the work but not the full guarantee",
     "Result": "Managed execution, surrounded by E2A policy, state, outcome or confirmation"},
    {"Disposition": "ADAPT", "Rule": "Only a format or protocol translation is needed",
     "Result": "A thin codec or client adapter, with no business logic"},
    {"Disposition": "COMPOSE", "Rule": "The responsibility spans the model provider, the cloud and E2A",
     "Result": "One seam, with each owner's part named"},
]
DOCUMENT_LABELS = [
    {"Label": "Implemented", "Meaning": "In the repositories and exercised by their tests (contract suites, "
     "emulators, offline replay of real SDK traffic); not proof of a provider's production behaviour"},
    {"Label": "E2A contract", "Meaning": "The E2A port exists with a contract suite; the provider binding is "
     "described, not implemented"},
    {"Label": "Documented", "Meaning": "The provider's own documentation describes it (source and date in the "
     "provider document); not implemented here"},
    {"Label": "To validate", "Meaning": "Logically sound but not stated by the provider as supported; confirm "
     "with the provider before use"},
]


def tier(tier_id: str) -> dict:
    return next(t for t in TIERS if t["id"] == tier_id)


def offering(profile: dict, t: dict) -> dict:
    """What one profile offers for one tier: the tier's features it declares, and the classes bound to
    the tier's seams. Empty means E2A's own implementation serves the tier for that profile."""
    features = [f for f in t["features"] if f in profile.get("features", [])]
    classes = {s: bound_class(profile["bindings"][s]) for s in t["seams"] if s in profile["bindings"]}
    return {"features": features, "classes": classes}


def coverage(t: dict) -> dict[str, str]:
    """profile -> a short cell for the overview matrix."""
    out = {}
    for name, p in profiles().items():
        o = offering(p, t)
        if t["id"] == "deterministic":
            out[name] = "E2A + cloud store"
        elif o["features"]:
            out[name] = f"Managed · {len(o['features'])}/{len(t['features'])}"
        else:
            out[name] = "E2A's own"
    return out


# ---------------------------------------------------------------------------- matrix document
def _absolute_links(markdown: str, doc_path: str) -> str:
    """Rewrite the matrix document's relative links to the pinned commit on GitHub."""
    base = doc_path.rsplit("/", 1)[0]

    def fix(m: re.Match) -> str:
        target = m.group(2)
        if target.startswith(("http://", "https://", "#")):
            return m.group(0)
        parts = (base + "/" + target).split("/")
        stack: list[str] = []
        for part in parts:
            if part == "..":
                stack.pop()
            elif part not in ("", "."):
                stack.append(part)
        return f"[{m.group(1)}]({pinned_url('/'.join(stack))})"

    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", fix, markdown)


def matrix_section(heading: str) -> str:
    """The text of one section of the pinned MODEL_CLOUD_MATRIX.md, from its heading to the next heading of
    the same or a higher level, with links made absolute."""
    text = (DATA / "MODEL_CLOUD_MATRIX.md").read_text(encoding="utf-8")
    level = len(heading) - len(heading.lstrip("#"))
    start = text.index(heading + "\n")
    rest = text[start + len(heading) + 1:]
    m = re.search(rf"^#{{1,{level}}} ", rest, flags=re.M)
    body = rest[: m.start()] if m else rest
    body = re.sub(r"!\[[^\]]*\]\([^)]*\)\n?", "", body)          # figures are shown separately
    return _absolute_links(body.strip(), source()["files"]["MODEL_CLOUD_MATRIX.md"]["path"])
