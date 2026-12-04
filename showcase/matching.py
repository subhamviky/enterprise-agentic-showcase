"""A deliberately simple, read-only illustration of reconciliation, for the what-if on the workflows page.

It pairs each bank line with the settlement named on the same row and classifies the difference. The real engine
(payment-reconciliation-engine) matches many-to-many and has far more rules; this only shows the idea.
"""
import csv
import io
from decimal import Decimal, InvalidOperation

COLUMNS = ["bank_line", "bank_amount", "settlement", "settlement_amount"]
MAX_ROWS = 200
SAMPLE = [("L-2001", "1000.00", "S-9001", "1000.00"), ("L-2002", "987.50", "S-9002", "1000.00"),
          ("L-2003", "450.00", "S-9003", "750.00"), ("L-2004", "75.00", "", "")]


def sample_csv() -> str:
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(COLUMNS)
    w.writerows(SAMPLE)
    return out.getvalue()


def _amount(value) -> Decimal | None:
    text = "" if value is None else str(value).strip().replace(",", "")
    if text in ("", "—", "nan", "None"):
        return None
    try:
        d = Decimal(text)
    except InvalidOperation:
        raise ValueError(f"not a number: {text!r}")
    if not d.is_finite():
        raise ValueError(f"not a number: {text!r}")
    return d


def parse_csv(text: str) -> list[dict]:
    reader = csv.DictReader(io.StringIO(text))
    missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
    if missing:
        raise ValueError("missing columns: " + ", ".join(missing))
    rows = []
    for row in reader:
        rows.append({c: (row.get(c) or "").strip() for c in COLUMNS})
        if len(rows) > MAX_ROWS:
            raise ValueError(f"at most {MAX_ROWS} rows")
    return rows


def classify(rows: list[dict], limit: Decimal) -> list[dict]:
    out = []
    for r in rows:
        line = str(r.get("bank_line") or "").strip()
        if not line and not str(r.get("bank_amount") or "").strip():
            continue                                        # a blank row in the editor
        try:
            bank, sett = _amount(r.get("bank_amount")), _amount(r.get("settlement_amount"))
        except ValueError as e:
            out.append({**r, "difference": None, "outcome": f"Cannot read this row ({e})"})
            continue
        if bank is None:
            outcome, diff = "No bank amount", None
        elif sett is None:
            outcome, diff = "No settlement found: stays an exception", None
        else:
            diff = sett - bank
            if diff == 0:
                outcome = "MATCHED"
            elif diff < 0:
                outcome = f"Bank line is {-diff} over the settlement: stays an exception (a write-off only covers shortfalls)"
            elif diff <= limit:
                outcome = f"Short by {diff}: a write-off can be proposed (a second person must approve)"
            else:
                outcome = f"Short by {diff}: above the limit, no proposal"
        out.append({**r, "difference": None if diff is None else str(diff), "outcome": outcome})
    return out
