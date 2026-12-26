---
title: Run it locally
description: Ask the real assistant code your own questions, on your own machine.
---

# Run it locally

{{ badge: live }}

Ask the real assistant code, running inside a small app on your machine, against synthetic stand-in services and a simulated model. The same rules apply as in the recordings: roles, approvals, firewall, tenant checks.

This website does not run the assistant. To look without installing anything, open the [recorded scenarios](page:finance-assistant).

## Install and start

You need Python 3.12+ and access to GitHub. No account, API key, database or cloud service.

```bash
git clone https://github.com/subhamviky/enterprise-agentic-showcase.git
cd enterprise-agentic-showcase
pip install -r requirements-live.txt
streamlit run app.py
```

Your browser opens the app. Choose **Run it locally** in its menu.

## What to try

{{ local_examples }}

- **Change the person.** Sign in as Ana (investigator), Bo (finance-approver) or Vic (viewer), then ask the same question again.
- **Approve or reject.** A proposal waits on the page. Try to approve it as Ana, who proposed it, then as Bo.
- **Ask your own question.** Bank lines in this synthetic world: L-1001 (short 12.50), L-1002, L-1003 (short 300.00, above the 250.00 write-off limit).
- **Start again.** Reset the synthetic world at any time. It lives in your session only; nothing is saved.
