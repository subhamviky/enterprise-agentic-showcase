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

FRAMEWORKS = [
    {"name": "e2a-framework", "what": "The runtime: idempotency claims, retryability, outbox, governance stages and a "
     "release gate, in the same shape for deterministic and probabilistic components.",
     "docs": [("Architecture journey", "e2a-framework/blob/main/docs/architecture-journey/README.md"),
              ("Invariants across runtimes", "e2a-framework/blob/main/docs/architecture-journey/01-invariants-across-runtimes.md"),
              ("Deterministic to probabilistic", "e2a-framework/blob/main/docs/architecture-journey/02-deterministic-to-probabilistic.md"),
              ("The journey", "e2a-framework/blob/main/docs/architecture-journey/03-journey.md")]},
    {"name": "a2c-framework", "what": "Generates service code from a specification, with a manifest of file hashes, "
     "a record of what was generated versus hand-edited, and generated contract tests for non-functional rules.",
     "docs": [("README", "a2c-framework#readme")]},
    {"name": "e2a-managed-providers", "what": "Provider adapters so the same runtime can run on managed cloud services.",
     "docs": [("README", "e2a-managed-providers#readme")]},
    {"name": "capability-oriented-dsa", "what": "Data structures and algorithms organised by the capability they give a service.",
     "docs": [("README", "capability-oriented-dsa#readme")]},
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
