---
title: Payments and reconciliation
description: One order from payment to a closed reconciliation exception, replayed from a recorded cloud run.
---

# Payments and reconciliation

{{ badge: replay cloud_scenario }}

Follow one order from payment to a closed reconciliation exception. These are the results of a 14-step scenario that ran against the deployed services. Each step passed.

{{ money_flow }}

## Step through the run

{{ replay }}

This is a replay of recorded output. Nothing here moves money or calls a service.

## Try it: how reconciliation sees a statement

{{ badge: browser }}

Edit the table, or upload your own CSV. Each bank line is compared with the settlement on its row, and differences are classified against the write-off limit. It is a simplified illustration, not the engine's matcher. Your data stays in this browser tab: nothing is saved or sent anywhere.

{{ reconcile }}

## Go deeper

- [Settlement design: ledger, outbox, saga](https://github.com/subhamviky/financial-settlement-platform/blob/main/docs/design/SETTLEMENT_PLATFORM_DESIGN.md)
- [Reconciliation design: matching and exceptions](https://github.com/subhamviky/payment-reconciliation-engine/blob/main/docs/design/RECONCILIATION_DESIGN.md)
- [The recording behind this page](https://github.com/subhamviky/enterprise-agentic-showcase/blob/main/data/recordings/cloud_scenario.json) and [the scenario that produced it](https://github.com/subhamviky/enterprise-finance-genai-assistant/blob/main/landscape/scenario.py)
- Next: [the finance assistant that explained this exception](page:finance-assistant)
