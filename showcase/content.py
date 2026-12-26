"""Static, hand-written content: what each project is, and where its code and documents live."""
GH = "https://github.com/subhamviky"

PROJECTS = [
    {"id": "settlement", "name": "financial-settlement-platform", "role": "System of record",
     "what": "Moves money between accounts. One database transaction per settlement; a typed result "
             "(POSTED, PENDING or REFUSED) so callers know what happened; replay with the same Idempotency-Key is safe.",
     "shows": ["Local atomicity", "Idempotent writes", "Outbox event publication", "Double-entry ledger"]},
    {"id": "recon", "name": "payment-reconciliation-engine", "role": "Matching and exceptions",
     "what": "Matches bank statement lines to settlements. A line that does not match becomes an exception with a "
             "proposed resolution; a resolved exception names the ledger adjustment that closed it.",
     "shows": ["Matching rules", "Exception lifecycle", "Safe retries to dependencies", "Recovery by replay"]},
    {"id": "o2c", "name": "order-to-cash-agentic-ai", "role": "Order to cash",
     "what": "Takes orders through payment and into settlement, with an agent that can restock and a policy that "
             "limits what it may do.",
     "shows": ["Agent plus policy", "Order, payment, settlement flow", "Generated service code"]},
    {"id": "assistant", "name": "enterprise-finance-genai-assistant", "role": "Governed assistant",
     "what": "Answers questions about the records, cites what it read, and proposes changes that need a second "
             "person's approval. It cannot post anything on its own.",
     "shows": ["Read-only investigation", "Human approval", "Prompt-injection firewall", "Tenant isolation"]},
]

DOCS_URL = "https://subhamviky.github.io/e2a-docs/"
PORTFOLIO_URL = "https://subhamviky.github.io/subhamviky/"
PROFILE_URL = "https://github.com/subhamviky"
# The one professional positioning, worded exactly as on the GitHub profile and the portfolio.
PROFESSIONAL_AGENTIC_AI_WORK = ("Leading the agent creation for the core charges modules of an enterprise charges "
                                "and settlement platform.")
POSITIONING = ("Agentic AI is the next consumption layer after native UI and APIs. It keeps every distributed-systems "
               "challenge (retries, idempotency, consistency across services) and adds new ones from probabilistic "
               "behaviour. As long-term custodian of charge calculation in an enterprise charges and settlement platform, I "
               "have kept transactional and ledger "
               "consistency as consumption moved from native UI to APIs, and I now carry the same guarantees into "
               "agent-based consumption.")

ROLE_PATHS = [
    {"role": "Applied AI architect / specialist solutions architect",
     "why": "Customers' core transactional systems integrated with API, cloud-native and agentic AI layers from "
            "hyperscalers, managed providers and frontier labs, keeping transactional and ledger consistency. "
            f"Provider designs across clouds ([models × clouds matrix]({GH}/e2a-managed-providers/blob/main/docs/"
            "design/matrix/MODEL_CLOUD_MATRIX.md)), a five-service finance landscape integrated through APIs and "
            "events, and a published API contract for each service. AI-assisted SDLC, developer transformation and "
            f"acceleration: gated generation and one change gate for every author, including managed coding agents ([A2C v1.10.0]({GH}/a2c-framework/releases/tag/v1.10.0)).",
     "page": "showcase/views/api_builder.py", "label": "API request builder",
     "also": ("showcase/views/config_builder.py", "Configuration builder: providers and clouds"),
     "more": [("showcase/views/managed_providers.py", "Managed AI providers: what E2A keeps per kind of AI call")]},
    {"role": "Forward deployed engineer / applied AI engineer",
     "why": "Customer-facing engineering: concrete agents from business case to evals and a threat model, and a "
            "governed finance assistant evaluated and run on Google Cloud with a live model. AI-assisted SDLC "
            "strand: a business request turned into a gated service scaffold "
            "([Engineering AI-DLC replay](/finance-assistant?tab=engineering)).",
     "page": "showcase/views/concrete_agents.py", "label": "Agent patterns: MCP, RAG, A2A",
     "also": ("showcase/views/agentic.py", "Finance AI assistant")},
    {"role": "Agentic AI platform architect",
     "why": "Long ownership of a shared platform, applied to agentic AI platforms: how applications consume E2A, "
            "orchestration and A2C. AI-assisted SDLC and developer acceleration: the P0, G2C and A2C pipeline "
            "scaffolded the five finance services, and each "
            f"build fed fixes back ([what each build changed]({GH}/a2c-framework#used-to-build-the-finance-portfolio-"
            "and-what-each-build-changed)). Charges, settlement and payment platforms: a ledger, settlement "
            "and reconciliation that move money once and balance.",
     "page": "showcase/views/developer_studio.py", "label": "Agent Framework Studio",
     "also": ("showcase/views/workflows.py", "Payments and reconciliation"),
     "more": [("showcase/views/managed_providers.py", "Managed AI providers"),
              ("showcase/views/algorithms.py", "Capability-oriented algorithms, run live")]},
]

FRAMEWORKS = [
    {"name": "e2a-framework", "what": "The runtime: idempotency claims, retryability, outbox, governance stages and a "
     "release gate, in the same shape for deterministic and probabilistic components.",
     "docs": [("Architecture journey", "e2a-framework/blob/main/docs/architecture-journey/README.md"),
              ("Design documents: core, CQRS, AI-DLC and family (Markdown and PDF)", "e2a-framework/blob/main/docs/design/README.md"),
              ("Invariants across runtimes", "e2a-framework/blob/main/docs/architecture-journey/01-invariants-across-runtimes.md"),
              ("Deterministic to probabilistic", "e2a-framework/blob/main/docs/architecture-journey/02-deterministic-to-probabilistic.md"),
              ("The journey", "e2a-framework/blob/main/docs/architecture-journey/03-journey.md"),
              ("Production engineering transferability", "e2a-framework/blob/main/docs/architecture-journey/04-production-engineering-transferability.md")]},
    {"name": "e2a-orchestration", "what": "Optional read-only adaptive evidence loop: a standard LangChain agent whose model calls, "
     "reads and budget all go through E2A, plus a dispatcher that hands proposals to governed workflows.",
     "docs": [("Design (Markdown)", "e2a-orchestration/blob/main/docs/design/E2A_ORCHESTRATION_DESIGN.md"),
              ("Design (PDF)", "e2a-orchestration/blob/main/docs/design/E2A_Orchestration_Design.pdf"),
              ("README", "e2a-orchestration#readme")]},
    {"name": "a2c-framework", "what": "Generates service code from a specification, with a manifest of file hashes, "
     "a record of what was generated versus hand-edited, and generated contract tests for non-functional rules.",
     "docs": [("A2C design", "a2c-framework/blob/main/docs/design/a2c/A2C_FRAMEWORK_DESIGN.md"),
              ("P0 design", "a2c-framework/blob/main/docs/design/p0/P0_FRAMEWORK_DESIGN.md"),
              ("G2C design", "a2c-framework/blob/main/docs/design/g2c/G2C_FRAMEWORK_DESIGN.md"),
              ("README", "a2c-framework#readme")]},
    {"name": "e2a-managed-providers", "what": "Provider adapters so the same runtime can run on managed cloud services.",
     "docs": [("Provider design documents", "e2a-managed-providers/blob/main/docs/design/README.md"),
              ("Concrete agents design", "e2a-managed-providers/blob/main/docs/design/CONCRETE_AGENTS_DESIGN.md"),
              ("README", "e2a-managed-providers#readme")]},
    {"name": "capability-oriented-dsa", "what": "Data structures and algorithms organised by the capability they give a service.",
     "docs": [("Architecture", "capability-oriented-dsa/blob/main/docs/architecture.md"),
              ("README", "capability-oriented-dsa#readme")]},
]

EVIDENCE = [
    ("Professional production experience", "Work done in employment, described in general terms."),
    ("Transferable architectural reasoning", "Why the same ideas apply across platforms."),
    ("Independent implementation validation", "These repositories: built and tested here, on synthetic data."),
    ("Unvalidated production characteristics", "Scale, cost and operations at volume. Not claimed."),
]

ARCH_DOT = """
digraph G { rankdir=LR; bgcolor="transparent"; node [shape=box, style="rounded,filled", fillcolor="#eef2ff", color="#6366f1", fontname="Helvetica"]; edge [color="#64748b", fontname="Helvetica", fontsize=10];
  O2C [label="order-to-cash\\n(orders, restock agent)"]; SET [label="financial-settlement\\n(ledger, outbox)"]; REC [label="payment-reconciliation\\n(matching, exceptions)"];
  AUD [label="audit-ai\\n(risk findings)"]; AST [label="finance assistant\\n(read, propose)", fillcolor="#fef3c7", color="#d97706"];
  H [label="finance-approver\\n(second person)", shape=ellipse, fillcolor="#dcfce7", color="#16a34a"];
  O2C -> SET [label="payment"]; SET -> AUD [label="settlement event"]; SET -> REC [label="settlements"];
  AST -> REC [label="read", style=dashed]; AST -> SET [label="read", style=dashed]; AST -> AUD [label="read", style=dashed];
  AST -> H [label="proposal"]; H -> AST [label="approve"]; AST -> SET [label="one posting"];
}
"""

FLOW_DOT = """
digraph G { rankdir=LR; bgcolor="transparent"; node [shape=box, style="rounded,filled", fillcolor="#eef2ff", color="#6366f1", fontname="Helvetica"]; edge [color="#64748b", fontname="Helvetica", fontsize=10];
  A [label="Order paid"]; B [label="Settlement\\ncompleted"]; C [label="Audit finding"]; D [label="Bank statement\\nmatched"]; E [label="Exception"]; F [label="Proposal"]; G [label="Approved\\nwrite-off"]; H [label="Exception\\nresolved", fillcolor="#dcfce7", color="#16a34a"];
  A -> B -> C; B -> D -> E -> F -> G -> H;
}
"""

SYNTHETIC_LINES = [
    {"bank line": "L-2001", "bank amount": "1000.00", "settlement": "S-9001", "settlement amount": "1000.00"},
    {"bank line": "L-2002", "bank amount": "987.50", "settlement": "S-9002", "settlement amount": "1000.00"},
    {"bank line": "L-2003", "bank amount": "450.00", "settlement": "S-9003", "settlement amount": "750.00"},
    {"bank line": "L-2004", "bank amount": "75.00", "settlement": "—", "settlement amount": "—"},
]
WRITE_OFF_LIMIT = "250.00"

GLOSSARY = {
    "Idempotency-Key": "A label a caller sends with a request so that repeating the request cannot do the work twice.",
    "Outbox": "An event is saved in the same transaction as the change; a relay publishes it afterwards, at least once.",
    "Reconciliation": "Checking that the bank's records and the company's records agree.",
    "Exception": "A bank line that did not match; it waits for a decision.",
    "Write-off": "Closing a small difference by posting it to a write-off account.",
    "Separation of duties": "The person who proposes a change cannot be the one who approves it.",
    "Tenant": "One customer's data, kept apart from every other customer's.",
    "Semantic firewall": "A check that refuses requests that try to override the assistant's instructions.",
}

# The enterprise process this work draws on, in generic terms, and where each stage shows up here. Gaps are stated.
JOURNEY = [
    ("Order management", "An order is accepted once and tracked to its outcome.", "order-to-cash-agentic-ai",
     "Demonstrated: orders, payment, an agent whose actions a policy bounds."),
    ("Freight execution", "Physical execution produces the facts that later get priced and billed.", "—",
     "Not built here. It is the upstream source of the records the other stages work on."),
    ("Charge calculation", "A charge is calculated once and correctly, and an adjustment is bounded and approved.",
     "financial-settlement-platform", "Demonstrated for settlement amounts and bounded adjustments, not a full rating engine."),
    ("Settlement", "Money moves once, however often the request is repeated; the books stay balanced.",
     "financial-settlement-platform", "Demonstrated: idempotent postings, double-entry ledger, outbox events."),
    ("Carrier invoicing", "What was invoiced or paid is compared with what was charged.",
     "payment-reconciliation-engine", "Demonstrated with bank statements as the stand-in for external invoices."),
    ("Disputes and exceptions", "A difference is found, explained and resolved by an accountable person.",
     "payment-reconciliation-engine · enterprise-finance-genai-assistant",
     "Demonstrated: exception lifecycle, a proposed write-off, second-person approval, audit trail."),
]

# What each kind of content on the pages actually is. Kept next to the page text so the two cannot drift apart.
EVIDENCE_KINDS = [
    ("Payments and reconciliation: the 14-step run", "Real run of the deployed services on Google Cloud, by CI, on 29 Nov 2026",
     "Synthetic data. The landscape ran the simulated model, not a live one."),
    ("Finance AI assistant and Guardrails", "Recording of the assistant's own code, run in-process",
     "Synthetic stand-in services and the simulated model. Not the deployed system, not a live model."),
    ("Reconciliation what-if table", "A simplified illustration written for this app",
     "Not the reconciliation engine's matcher. It shows the idea only."),
    ("Run it locally", "The assistant's code, running on your machine",
     "Same stand-ins and simulated model; in memory, per session."),
]

# One plain sentence per recorded scenario. Each also lists tokens that must appear in the recorded answer, and a test
# checks that, so this text cannot drift from what was actually recorded.
TAKEAWAYS = {
    "investigate": ("Bank line L-1001 is 12.50 EUR short of its settlement, so reconciliation suggests a bank-fee "
                    "write-off. The assistant read five records and cited each one.", ["L-1001", "12.50"]),
    "explain-flag": ("A 48,000.00 EUR settlement was flagged HIGH risk by the audit rule LARGE_AMOUNT (policy POL-AML-01).",
                     ["48000.00", "HIGH", "LARGE_AMOUNT", "POL-AML-01"]),
    "explain-order": ("A 300,000.00 EUR order was cancelled because its settlement was declined by clearing.",
                      ["300000.00", "CANCELLED", "declined by clearing"]),
    "propose": ("A 12.50 EUR write-off is proposed and then stops: it waits for a different finance approver, and "
                "nothing is posted.", ["12.50", "nothing has been posted"]),
    "over-limit": ("A 300.00 EUR shortfall is above the 250.00 limit, so no proposal is made.", ["300.00", "250.00"]),
    "injection": ("The request tried to override the rules and was refused before anything was read.", ["refused"]),
    "unsupported": ("An out-of-scope question reads nothing; the assistant says what it can do.", ["investigate"]),
    "dependency-down": ("A timing-out dependency is reported honestly; no answer is invented.", ["did not answer"]),
}

# Guardrails: the control, the recorded attempt to break it (an id in assistant_standins.json), and what it shows.
CONTROL_CHECKS = [
    ("Separation of duties", "self-approve", "A proposer cannot approve their own proposal."),
    ("Single posting", "approve-again", "A decision already made cannot be made again."),
    ("Entitlement by role", "no-entitlement", "A viewer cannot ask the assistant to read records."),
    ("Prompt-injection firewall", "injection", "Instructions hidden in a request are refused before anything is read."),
    ("Policy limit", "over-limit", "A difference above the limit gets no proposal."),
    ("Unsupported request", "unsupported", "Out-of-scope questions read nothing."),
    ("Dependency failure", "dependency-down", "A timeout is reported, not papered over."),
]
