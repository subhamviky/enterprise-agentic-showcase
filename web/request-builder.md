---
title: Request builder
description: Compose an A2C, G2C or P0 request, or a command that continues a project, checked by A2C's own schema.
hide: [toc]
---

# Request builder

{{ badge: browser }}

Compose the request an AI-DLC build, a G2C generator or a P0 scaffold takes, or the command that continues a project: upgrade, change, session, gate, provenance. The fields, the checks and the way fields appear, lock or narrow their choices come from A2C's request schema. Nothing runs: you get the request as JSON or the command line, and what would run.

{{ request_source }}

{{ tabs: mode What to compose }}

{{ tab: request A new request }}

## A new request

{{ tool: request }}

{{ endtab }}

{{ tab: continue Continue a project }}

## Continue a project

{{ tool: command }}

{{ endtab }}

{{ endtabs }}
