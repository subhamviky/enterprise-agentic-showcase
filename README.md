# Enterprise Agentic Showcase

A small Streamlit app that tours four finance services and the frameworks they are built on:
financial-settlement-platform, payment-reconciliation-engine, order-to-cash-agentic-ai and
enterprise-finance-genai-assistant. It is a navigation and explanation layer. It contains no business logic of its own.

**Hosted read-only copy:** https://enterprise-agentic-showcase-cvbpnzmp8t3d5r8s8eoz7j.streamlit.app/ (replay pages only; the live page needs a local install).

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py
```

Python 3.10+ and one package (Streamlit). No cloud account, database, API key or network access.

## What you will see

| Page | What it shows | Mode |
|---|---|---|
| Overview | How the services fit together, in one diagram | Explore |
| Financial workflows | A 14-step run from a paid order to a closed reconciliation exception, plus an editable table (or your own CSV) classified against a write-off limit | Replay, then Explore |
| Agentic AI scenarios | The assistant answering, proposing, being refused, and a write-off that needs a second person | Replay |
| Try it live (local) | Start from a recorded scenario, ask the real assistant code yourself, switch the signed-in person, approve or reject proposals. Optional install | Live |
| Governance and reliability | Each control, shown by a recorded attempt to break it | Replay |
| Frameworks and docs | The runtime, the code generator and where the documents are | Explore |

Every page carries a badge. **Replay** means the output was recorded from a real run and is the same every time.
Nothing is written anywhere: there is no database and the app makes no outbound calls.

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

Needs Python 3.12+ and access to GitHub. This installs the assistant package, which then runs inside the app against
synthetic stand-in services and a simulated model, in memory and per session. Without it the live page explains how to
enable it and everything else works. A hosted read-only copy has no live page for the same reason.

## Hosting a read-only copy

On Streamlit Community Cloud (free): New app, pick this repository, branch `main`, main file `app.py`.
