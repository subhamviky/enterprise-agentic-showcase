---
title: Configuration builder
description: Compose an E2A profile or config dict and see what E2A would refuse or warn about.
hide: [toc]
---

# Configuration builder

{{ badge: browser }}

Compose an E2A profile, or the config dict a service passes in code. The keys, their types, defaults and environment variables, the seams and the scope rules come from E2A's configuration schema. Nothing runs and nothing is bound: you get the JSON, the environment variables it uses, and what E2A would refuse or warn about.

{{ config_source }}

## Compose a profile or a config

{{ tool: config }}
