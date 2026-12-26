# Enterprise Agentic Showcase

**[Open the hosted, read-only app](https://enterprise-agentic-showcase-cvbpnzmp8t3d5r8s8eoz7j.streamlit.app/)** · built by Subham Gupta · [Enterprise-to-Agentic (E2A) Framework: Guides and API Reference](https://subhamviky.github.io/e2a-docs/) · [Engineering portfolio](https://subhamviky.github.io/subhamviky/) · [GitHub profile](https://github.com/subhamviky)

**Concrete agent architecture source:** [Business case, use cases, HLD/LLD and verified boundaries](https://github.com/subhamviky/e2a-managed-providers/blob/main/docs/design/CONCRETE_AGENTS_DESIGN.md). The showcase is an explanatory tour, not a live managed-provider execution trace.

**Start here:** [Portfolio architecture and documentation map](docs/PORTFOLIO_ARCHITECTURE_AND_NAVIGATION.md) — role-based reading paths, framework/application boundaries, design documents, PDFs and evidence limitations.

**By target role:** [applied AI architect / specialist solutions architect](docs/PORTFOLIO_ARCHITECTURE_AND_NAVIGATION.md#start-here-choose-a-reading-path) (core transactional systems with API, cloud-native and agentic AI layers) · [forward deployed / applied AI engineer](docs/PORTFOLIO_ARCHITECTURE_AND_NAVIGATION.md#start-here-choose-a-reading-path) (concrete agents and the Finance GenAI Assistant) · [agentic AI platform architect](docs/PORTFOLIO_ARCHITECTURE_AND_NAVIGATION.md#start-here-choose-a-reading-path) (the E2A family, AI-assisted SDLC, and the ledger, settlement and reconciliation services).

**Agent patterns (MCP, RAG, A2A):** [interactive read-only tour](https://enterprise-agentic-showcase-cvbpnzmp8t3d5r8s8eoz7j.streamlit.app/agent-patterns) · [runnable examples](https://github.com/subhamviky/e2a-managed-providers/tree/main/examples/concrete_agents) · [design and evidence](https://github.com/subhamviky/e2a-managed-providers/blob/main/docs/design/CONCRETE_AGENT_ENGINEERING.md). The page explains synthetic examples; it does not execute live cloud agents.

**Agent patterns tour:** https://enterprise-agentic-showcase-cvbpnzmp8t3d5r8s8eoz7j.streamlit.app/agent-patterns
**Agent Framework Studio:** https://enterprise-agentic-showcase-cvbpnzmp8t3d5r8s8eoz7j.streamlit.app/framework-studio
**Finance GenAI Assistant — Interactive Replay:** https://enterprise-agentic-showcase-cvbpnzmp8t3d5r8s8eoz7j.streamlit.app/finance-assistant?tab=adaptive
**Engineering AI-DLC replay:** https://enterprise-agentic-showcase-cvbpnzmp8t3d5r8s8eoz7j.streamlit.app/finance-assistant?tab=engineering
No installation, account or key is needed. The hosted app replays recordings. It does not run live cloud transactions, and the live page needs a local install.

![The Payments and reconciliation page in replay mode, stepping through the recorded 14-step scenario](docs/images/showcase-financial-workflows.png)

*The Payments and reconciliation page in replay mode. This is a screenshot of the same app running locally, not a live cloud session.*

A small Streamlit app that tours four finance services and the frameworks they are built on:
financial-settlement-platform, payment-reconciliation-engine, order-to-cash-agentic-ai and
enterprise-finance-genai-assistant. It was developed recently, in December 2026, as a lightweight presentation and
exploration layer over the engineering landscape built earlier. It is a navigation and explanation layer and contains no
business logic of its own. For the strengths and decisions behind the landscape, see the
[engineering portfolio](https://subhamviky.github.io/subhamviky/).

## What is recorded, simulated or live

| Kind | What it is | Where you meet it |
|---|---|---|
| Recorded cloud execution | Output of the 14-step scenario that ran on Google Cloud on 29 Nov 2026, replayed unchanged | Payments and reconciliation |
| Synthetic stand-ins with a simulated model | The assistant's own code run in-process against stand-in services and a simulated model, recorded | Finance AI assistant, Guardrails and controls |
| Live, optional and local | You ask the real assistant code yourself, in memory, against stand-in services and a simulated model. It needs a local install | Run it locally |

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py
```

Python 3.10+ and one package (Streamlit). No cloud account, database, API key or network access.

A static website with the same content is being built in this repository, one page at a time:
[how to build and change it](docs/WEBSITE.md) · [what has moved so far](docs/STATIC_SITE_INVENTORY.md).

## What you will see

| Page | What it shows | Mode |
|---|---|---|
| Overview | How the services fit together, in one diagram | Explore |
| Agent Framework Studio | Read-only guided tour of framework contracts, patterns and build-time consumption (deep link path `/framework-studio`) | Explore |
| Request builder | Compose an AI-DLC, G2C or P0 request in a form built from A2C's request schema: twelve scenarios, fields that hide, lock or narrow as you answer, each rule's check, the JSON and the command. **Continue a project** mode composes the commands that follow: `aidlc-build --upgrade`, `aidlc-change`, `aidlc-session`, `aidlc-verify`, `aidlc-provenance` (eleven scenarios, options read by A2C from each command's parser). Nothing runs (deep link path `/request-builder`) | Explore |
| Configuration builder | Compose an E2A profile or config dict from E2A's configuration schema: every key with its type, default and environment variable, bindings per seam, tenant and agent scopes, and what E2A would refuse or warn about. Nothing runs (deep link path `/config-builder`) | Explore |
| API request builder | Compose a request to the four finance services (order to cash, reconciliation, settlement, the GenAI assistant) from each one's published OpenAPI document and synthetic examples: parameters, body fields and their checks, what the service would refuse, the request and a curl command. Nothing is sent (deep link path `/api-builder`) | Explore |
| Agent patterns: MCP, RAG, A2A | Thirteen concrete agent patterns, from MCP tool discovery and model-directed tool calls to retrieval-grounded answers, A2A delegation, an approval boundary, the offline eval gate and the recorded live Gemini run | Explore |
| Payments and reconciliation | A 14-step run from a paid order to a closed reconciliation exception, plus an editable table (or your own CSV) classified against a write-off limit | Replay, then Explore |
| Finance AI assistant | The assistant answering, proposing, being refused, and a write-off that needs a second person | Replay |
| Run it locally | Start from a recorded scenario, ask the real assistant code yourself, switch the signed-in person, approve or reject proposals. Optional install | Live |
| Guardrails and controls | Each control, shown by a recorded attempt to break it | Replay |
| Docs, repos and skills | The runtime, the code generator and where the documents are | Explore |
| Managed AI providers | By kind of AI call (deterministic, LLM only, safe agent call, tool call, RAG, MCP, managed agent runtime, operations): what E2A keeps, what a managed service supplies, and each provider's declared capabilities and bound classes, read from e2a-managed-providers' pinned profiles; plus the models × clouds matrix and the dispositions (path `/managed-providers`) | Explore |
| Capability-oriented algorithms | Eight business questions (a rate band, a calculation order, an approval scope, a route, due work, duplicate records, overlapping periods, value help) answered by capability-oriented-dsa's pinned standalone kernel, run in the app on synthetic data you edit, with refusals shown; then all its governed operations by structure (path `/capability-algorithms`) | Live |

The sidebar groups the pages into Start, Applications, Platforms and Builders. The pages were renamed on 22 December 2026. Links with the old paths (`/developer-studio`, `/workflows`, `/concrete-agents`, `/agentic-ai-scenarios`, `/governance`, `/frameworks`, `/live`) still open the same page, with their `?tab=` or `?view=`.

Every page carries a badge. **Replay** means the output was recorded from a real run and is the same every time.
Nothing is written anywhere: there is no database and the app server makes no outbound calls. The Managed AI providers page shows design figures from e2a-managed-providers at its pinned commit, so your browser loads those images from GitHub.

## Where the recordings come from

- `data/recordings/cloud_scenario.json`: output of the 14-step scenario that ran on 29 Nov 2026 against the
  landscape deployed on Google Cloud. It is kept as evidence because that time-limited trial environment will be torn down. Recreate with
  `tools/record_scenario_log.py` (keeps only PASS lines and their details; identifiers are dropped).
- `data/recordings/assistant_standins.json`: the assistant's own code (policy, approvals, firewall, tenant checks),
  run in-process against synthetic stand-in services and a simulated model. Recreate with
  `tools/record_assistant.py`; it needs the assistant's environment and is not needed to run the app.

## Tests

```bash
pip install pytest && python -m pytest tests
```

The tests render every page, step through the approval flow, and check that the recordings hold exactly one ledger
posting and no account or project identifiers.

## Live mode (optional)

```bash
pip install -r requirements-live.txt
streamlit run app.py
```

Needs Python 3.12+ and access to GitHub. The optional live install pins assistant commit `6f50bd303957a934cfc8579717248eba3f403e10`, which adopts E2A v1.18.0 and optional orchestration v0.4.1 and managed providers v0.2.7. The dedicated offline live-test CI job exercises this installed assistant; it does not use real cloud credentials or transactions. It runs inside the app against
synthetic stand-in services and a simulated model, in memory and per session. Without it the live page explains how to
enable it and everything else works. A hosted read-only copy has no live page for the same reason.

## Hosting a read-only copy

On Streamlit Community Cloud (free): New app, pick this repository, branch `main`, main file `app.py`.

The **Adaptive conversation** tab replays a captured assistant run using synthetic
stand-ins and the simulated model. It shows source categories, the proposed
adjustment, four-eyes approval and verified ledger readback. The recording
contains no raw record or approval IDs. Reproduce it with
`tools/record_adaptive.py` from the assistant's Python environment at the commit
named in the recording, with the adaptive extra installed and default offline
settings. The hosted view reads the bundled JSON.

### Engineering AI-DLC replay

The **Engineering AI-DLC** tab plays an offline recording from a disposable
synthetic repository. It covers direct source inspection, adaptive investigation
and follow-up, a scoped requirement refinement, operator review, governed
execution with a test failure and correction, status recovery, and a subsequent
change. The session refreshes its snapshot after a commit and continues the same dialogue with current evidence. The replay shows selected
evidence and never executes the recorded actions. Its three adaptive turns
use the bounded local repository specialist and record the validated logical
source capability version.

Use the A2C checkout at the commit listed in
`data/recordings/engineering_aidlc.json`. In an environment with that v1.9.0 checkout's
interactive extra, pytest, and managed providers v0.2.5 with the Gemini extra,
run `python tools/record_engineering.py /path/to/a2c-framework`. The recorder
requires a clean checkout and uses offline Gemini replay. It omits local paths,
change IDs, developer identifiers, raw source and provider request data.

## Documentation and evidence authority

Agent Framework Studio links the historical capability catalog and scaffold to their immutable pins. Its source snapshot remains dated 2026-12-18. A separate current-adoption section presents E2A v1.18.0, orchestration v0.4.1, managed providers v0.2.7, and the released reusable capabilities (`PagedIndex`, `build_profile_llm`, shared Gemini request construction, and retained abstract-class lifecycles). See the [canonical compatibility guide](https://github.com/subhamviky/e2a-framework/blob/main/docs/adaptive-compatibility.md). The Finance replay,
Engineering AI-DLC replay and scaffold transcript retain the versions and
conditions of the recorded runs. Treat Showcase links as reading paths
into owning-repository documentation.

Use the pinned-source verifier before updating catalog references. Verify
anonymous access on the hosted destinations before publishing a new public
link. The Streamlit-only runtime serves the recorded material and static
guide. The optional local assistant uses its separately declared dependency.
