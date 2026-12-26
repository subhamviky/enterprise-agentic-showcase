"""The data the algorithm questions start with, and how typed rows are read. Used by the app and the website."""
from __future__ import annotations


class InputError(ValueError):
    """The typed data cannot be read; the message says which line."""


def table_rows(text: str, parts: int, label: str) -> list[list[str]]:
    rows = []
    for n, line in enumerate(text.strip().splitlines(), 1):
        if not line.strip():
            continue
        cells = [c.strip() for c in line.replace("->", ",").split(",")]
        if len(cells) != parts:
            raise InputError(f"Line {n}: expected {label}")
        rows.append(cells)
    if not rows:
        raise InputError("Enter at least one line")
    return rows


def number(value: str, n: int) -> float:
    try:
        return float(value)
    except ValueError:
        raise InputError(f"Line {n}: {value!r} is not a number") from None


# Defaults (synthetic) and the edit that shows a refusal, per question.
DEFAULTS = {
    "band": "100, 5.00\n500, 4.20\n2000, 3.50",
    "order": "BASE_FREIGHT -> FUEL_SURCHARGE\nBASE_FREIGHT -> VOLUME_DISCOUNT\nFUEL_SURCHARGE -> TOTAL\n"
             "VOLUME_DISCOUNT -> TOTAL",
    "scope": "-, GROUP\nGROUP, EMEA\nEMEA, DE\nEMEA, FR\nDE, PLANT_1000\nDE, PLANT_2000\nFR, PLANT_3000",
    "route": "HAMBURG, HANNOVER, 1\nHAMBURG, BERLIN, 4\nHANNOVER, BERLIN, 2\nBERLIN, WARSAW, 5\nHANNOVER, WARSAW, 9",
    "urgent": "2027-01-15, INV-7\n2027-01-02, INV-3\n2027-02-01, INV-9\n2027-01-05, INV-1\n2027-01-20, INV-4",
    "dupes": "C1, ana@example.com, +49 30 1001\nC2, a.lee@example.com, +49 30 1001\nC3, ana@example.com, \n"
             "C4, bo@example.com, +49 40 2002",
    "periods": "20270101, 20270630\n20270401, 20271231\n20280101, 20281231",
    "prefix": "CARRIER, CARGO, CASH, CREDIT NOTE, CARRIER INVOICE, CUSTOMS",
}
BREAK = {
    "band": ("Swap the first two rows (table no longer sorted)", lambda t: "\n".join(
        (lambda ls: [ls[1], ls[0], *ls[2:]])(t.strip().splitlines()))),
    "order": ("Add TOTAL -> BASE_FREIGHT (a circular dependency)", lambda t: t.rstrip() + "\nTOTAL -> BASE_FREIGHT"),
    "route": ("Add a lane with a negative cost", lambda t: t.rstrip() + "\nBERLIN, LEIPZIG, -3"),
    "periods": ("Add a period that ends before it starts", lambda t: t.rstrip() + "\n20290601, 20290101"),
}
