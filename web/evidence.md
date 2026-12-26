---
title: Evidence and limitations
description: What was run, what it showed, and what it does not show.
---

# Evidence and limitations

{{ badge: explore }}

What was run, what it showed, and what it does not show. All data is synthetic, and every result links to the record it comes from.

## Four levels of evidence

{{ levels }}

A second label on each page says what kind of page it is: Explore (static content), Replay (recorded output), Runs in your browser, or Live (runs on your machine).

## Results

{{ results }}

## What the integration tests prove

{{ proven }}

## The recordings on this website

Pages marked Replay show these files unchanged.

{{ recordings }}

## How to read the evidence

These are different kinds of evidence, and one does not stand in for another:

- **Recorded cloud runs** show that deployed services worked together at that time.
- **Live-model runs** show how one model behaved on the days it was tried.
- **Simulated models and stand-in services** show that the routing, checks and approvals work. They say nothing about a real model's answers.
- **Mocked or local connections** show that a protocol is spoken correctly. They do not show a deployed gateway.

{{ evidence_kinds }}

## What is not claimed

- Production throughput, availability, cost or operating history
- Use by a team, a company or real customers
- Answer quality of models that were not run
- An externally deployed managed MCP gateway

Before relying on a capability, check the owning repository's current code, tests and CI. [Report something that looks wrong](https://github.com/subhamviky/enterprise-agentic-showcase/issues) (public GitHub issues).
