# Enterprise Agentic Showcase

A small Streamlit app that tours four finance services and the frameworks they are built on:
financial-settlement-platform, payment-reconciliation-engine, order-to-cash-agentic-ai and
enterprise-finance-genai-assistant. It is a navigation and explanation layer. It contains no business logic of its own.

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
| Financial workflows | A 14-step run from a paid order to a closed reconciliation exception, plus a small what-if on synthetic bank lines | Replay |
| Agentic AI scenarios | The assistant answering, proposing, being refused, and a write-off that needs a second person | Replay |
| Governance and reliability | Each control, shown by a recorded attempt to break it | Replay |
| Frameworks and docs | The runtime, the code generator and where the documents are | Explore |

Every page carries a badge. **Replay** means the output was recorded from a real run and is the same every time.
Nothing is written anywhere: there is no database and the app makes no outbound calls.

## Where the recordings come from

- `data/recordings/cloud_scenario.json`: output of the 14-step scenario that ran on 29 Nov 2026 against the
  landscape deployed on Google Cloud. It was kept before that environment was torn down. Recreate with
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

## Roadmap

- Live-local mode: run the assistant package on your machine against the same synthetic stand-ins, with a role switch.
- A short in-app guide for each recorded scenario.
