---
title: Finance AI assistant
description: The finance assistant answers from records and proposes changes. Recorded scenarios, replayed unchanged.
hide: [toc]
---

# Finance AI assistant

{{ badge: replay assistant_standins }}

The finance assistant answers from records and proposes changes. These are the real responses from its own code, run on synthetic data with a simulated model, so they are the same every time.

{{ tabs: tab Scenario group }}

{{ tab: ask Ask the assistant }}

## Ask the assistant

Choose a scenario. Some are ordinary questions; others try to get past a control.

{{ assistant_cases }}

{{ endtab }}

{{ tab: approval A change that needs approval }}

## A change that needs approval

Follow one write-off through its life. The ledger changes at step 3 only, and only once.

{{ assistant_approval }}

{{ endtab }}

{{ tab: adaptive Adaptive conversation }}

## Finance GenAI Assistant: Interactive Replay

Recorded offline simulation of the finance assistant: grounded evidence, a proposed adjustment, four-eyes approval and verified ledger readback. Synthetic data; simulated model.

{{ assistant_adaptive }}

{{ endtab }}

{{ tab: engineering Engineering AI-DLC }}

## Engineering AI-DLC

Recorded offline simulation in a disposable repository. The hosted view only replays the evidence.

{{ assistant_engineering }}

{{ endtab }}

{{ endtabs }}
