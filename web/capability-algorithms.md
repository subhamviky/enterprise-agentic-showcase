---
title: Capability-oriented algorithms
description: Everyday business questions answered by governed algorithms, on data you can edit in your browser.
hide: [toc]
---

# Capability-oriented algorithms

{{ badge: browser }}

Everyday enterprise questions (a rate band, a calculation order, an approval scope) are classical data structures and algorithms underneath. Pick a question, edit the synthetic data, and the governed kernel answers: it checks its preconditions first and reports a miss or a refusal as an outcome with a stable code, never a silent wrong answer.

{{ algorithm_source }}

{{ tabs: view Capability-oriented algorithms }}

{{ tab: questions By business question }}

## By business question

{{ questions }}

{{ tool: algorithms }}

{{ endtab }}

{{ tab: structures By structure and algorithm }}

## By structure and algorithm

{{ algorithm_catalogue }}

{{ endtab }}

{{ tab: why Why a governed entry point }}

## Why a governed entry point

The algorithms are classical; none of them is new. What the governed layer adds is the contract enterprise developers already rely on:

- **Preconditions are checked.** A binary search over an unsorted table returns a wrong answer without warning; the governed call refuses it with `PRECONDITION_FAILED`.
- **A miss is an outcome, not an exception.** `NOT_FOUND` comes back as a status you branch on, and for a band lookup it still carries the insertion point, which is the answer.
- **Stable error codes.** `PRECONDITION_FAILED`, `INVALID_INPUT` and the others are part of the contract, so a caller can handle them.
- **One entry point and a descriptor per operation.** Cost, state changes and conditions are declared, the same way E2A's base classes declare what each hook may do.

**Its limits, stated by the project:** in-memory state, no persistence and no audit trail; `tenant_id` is a label that isolates no data; idempotency records are process-local. At data scale, database indexes and hierarchy views are the right tools.

{{ endtab }}

{{ endtabs }}
