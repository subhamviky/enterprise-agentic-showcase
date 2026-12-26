# From the Streamlit app to the website: inventory

What the earlier Streamlit app had, and what replaced each part on the website. Nothing was dropped. The app is retired;
its last version, with the source files named below, is the tag
[`v1.0.0`](https://github.com/subhamviky/enterprise-agentic-showcase/tree/v1.0.0). `tests/test_website.py` fails if a page
or a recording is missing here.

**Status:** ✅ on the website

## Pages

The four menu groups, their order and every address stayed as they were. A fifth group, Architecture and Evidence, is new. The list is kept in
[`tools/website/pages.py`](../tools/website/pages.py).

| Group | Page | Address | Source | What a reader could do in the app | On the website | Status |
|---|---|---|---|---|---|---|
| Start | Overview | `/` | `overview.py` | Choose a role path, see the architecture diagram, read what is real, open sources | Same content; diagram with its own phone layout; search button; list of all pages | ✅ |
| Start | Docs, repos and skills | `/docs` | `frameworks.py` | Open guides, design documents, repositories and learning paths | Same links as cards | ✅ |
| Start | Run it locally | `/run-locally` | `live.py` | Ask the real assistant code, switch person, approve or reject, reset (local install only) | Install steps on the website; the tool itself is `local_app.py` | ✅ |
| Applications | Payments and reconciliation | `/payments-reconciliation` | `workflows.py` | Step through the 14-step run, read all steps, edit or upload a statement, change the write-off limit, download a sample | Step player with a link to each step, all steps, the same table run by the same Python in the browser | ✅ |
| Applications | Finance AI assistant | `/finance-assistant` | `agentic.py` | Four recorded tabs: ask, refuse and approve, adaptive conversation, engineering AI-DLC | Recorded replays with the same tabs and links | ✅ |
| Applications | Agent patterns: MCP, RAG, A2A | `/agent-patterns` | `concrete_agents.py` | Role paths, thirteen implementation steps with source links | Same steps, each with its own link | ✅ |
| Applications | Guardrails and controls | `/guardrails` | `governance.py` | Each control with the recorded attempt to break it | Same content | ✅ |
| Platforms | Agent Framework Studio | `/framework-studio` | `developer_studio.py` | Tour, capability search with category and framework filters, five patterns, build replay | Same views; diagrams with a phone layout | ✅ |
| Platforms | Managed AI providers | `/managed-providers` | `managed_providers.py` | By capability, by provider, model and cloud matrix, how to decide | Same views, each with its own link; the design figures are served by the website | ✅ |
| Platforms | Capability-oriented algorithms | `/capability-algorithms` | `algorithms.py` | Choose a business question, edit its data, switch on a failure, browse the catalogue | Same kernel, run in the browser | ✅ |
| Builders | Request builder | `/request-builder` | `request_builder.py`, `command_form.py` | Compose a request (12 scenarios) or a continuing command (11), break a rule, download | Same rules, run in the browser | ✅ |
| Builders | Configuration builder | `/config-builder` | `config_builder.py` | Build a profile or config, bindings, scopes, break a rule, download | Same rules, run in the browser | ✅ |
| Builders | API request builder | `/api-builder` | `api_builder.py` | Compose a request to four services, see refusals, copy or download curl | Same rules, run in the browser; nothing is sent | ✅ |
| Architecture and Evidence | Reading guide | `/reading-guide` | new; [the guide in `docs/`](PORTFOLIO_ARCHITECTURE_AND_NAVIGATION.md) | Nothing in the app; the guide is read on GitHub | Reading paths by role and time, the layers, every design document | ✅ |
| Architecture and Evidence | Evidence and limitations | `/evidence` | new; `data/website/evidence.json` | Nothing in the app | Eight results with their limits and sources, the recordings, what is not claimed | ✅ |
| Architecture and Evidence | AI-assisted SDLC and A2C | `/ai-assisted-sdlc` | new; `data/website/evidence.json` | Nothing in the app | How the services were scaffolded, how changes are checked, limits | ✅ |

Older addresses still forward: `/developer-studio`, `/workflows`, `/concrete-agents`,
`/agentic-ai-scenarios`, `/governance`, `/frameworks`, `/live`.

## Links into a page

Other repositories and the portfolio use these, so they must keep working.

| Page | Parameters | Status |
|---|---|---|
| Payments and reconciliation | `step` (new: opens one recorded step) | ✅ |
| Finance AI assistant | `tab`; new: `case`, `step`, `turn`, `task` open one recorded exchange or step | ✅ |
| Agent patterns: MCP, RAG, A2A | `step` (new: opens one implementation step) | ✅ |
| Agent Framework Studio | `view`, `q`, `pattern` | ✅ |
| Managed AI providers | `tier`, `profile`; new: `view` opens one of the five parts | ✅ |
| Capability-oriented algorithms | `question`; new: `view`, `structure` | ✅ |
| Request builder | `scenario`, `command`; new: `mode` | ✅ |
| Configuration builder | `preset` | ✅ |
| Reading guide | new: `role` | ✅ |
| API request builder | `service`, `example` | ✅ |

## Shared parts

| Part | Source | On the website | Status |
|---|---|---|---|
| Page labels: Explore, Replay, Live | `showcase/ui.py` | Same labels, plus "Runs in your browser" | ✅ |
| Origin and date of a recording | `showcase/ui.py` | Beside the label | ✅ |
| Glossary, synthetic-data statement | sidebar | At the end of every page | ✅ |
| Portfolio, docs and profile links | sidebar | Footer of every page | ✅ |
| Six evidence kinds of the Studio | `showcase/studio_evidence.py` | Unchanged | ✅ |
| Eight Graphviz diagrams | `showcase/content.py`, `developer_studio.py` | SVG with a desktop and a phone layout, or a row of steps for the five patterns. They fit the screen, so the diagram width slider is not needed | ✅ |

## Recordings and data

Files stay where they are, because other repositories link to them.

| Data | Used by | Status |
|---|---|---|
| `data/recordings/cloud_scenario.json` | Payments and reconciliation | ✅ |
| `data/recordings/assistant_standins.json` | Finance AI assistant, Guardrails and controls | ✅ |
| `data/recordings/adaptive_conversation.json` | Finance AI assistant | ✅ |
| `data/recordings/engineering_aidlc.json` | Finance AI assistant | ✅ |
| `data/studio/` | Agent Framework Studio | ✅ |
| `data/providers/` | Managed AI providers | ✅ |
| `data/algorithms/` | Capability-oriented algorithms | ✅ |
| `data/request_builder/` | Request builder | ✅ |
| `data/config_builder/` | Configuration builder | ✅ |
| `data/api_builder/` | API request builder | ✅ |

`data/website/cloud_scenario_steps.json` is new and written for the website: who takes part in each recorded step. It is
kept apart from the recording, which is unchanged. `data/website/evidence.json` is also new: results from the other
repositories, each with the words it rests on. `tools/verify_request_schema.py` checks those words at the pinned commits.

## The earlier address and the local app

| File | What it does |
|---|---|
| `app.py` | Shown at the earlier Streamlit address. Says that the showcase has moved, and links each old address to the same page here with its parameters |
| `local_app.py` | Asks the real assistant code on a reader's own machine |

## Tests

Tests of the rules and the data (`matching`, `request_schema`, `config_schema`, `api_schema`, `algorithms`, `providers`,
the pinned copies, the recordings) stayed, because the website runs the same modules. Tests that drove a Streamlit page
were replaced by `tests/test_tools.py`, `tests/test_website.py` (content) and `tests_browser/` (behaviour in a real
browser). Before the app was retired, a test compared each of its sentences with the website.
