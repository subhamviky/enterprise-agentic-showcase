---
title: Guardrails and controls
description: Each control, shown by a recorded attempt to break it.
hide: [toc]
---

# Guardrails and controls

{{ badge: replay assistant_standins }}

Controls are shown by what happens when they are tested: each row below is a recorded attempt and its outcome.

## Controls, tested

{{ controls }}

## Why the design holds

- **Local atomicity.** Within the settlement service, a payment and its ledger entries are one database transaction. They all happen or none do.
- **Distributed recovery.** Across services there is no shared transaction. Callers get a typed answer (POSTED, PENDING or REFUSED), replay with the same Idempotency-Key, and reconciliation catches whatever is left.
- **Outbox.** The intent to publish an event is saved with the change. A relay publishes at least once, and consumers ignore repeats.
- **Safe retry by default.** Generated clients retry only calls marked idempotent, and only on retryable errors, within a budget.

## What this evidence does and does not claim

{{ evidence_categories }}
