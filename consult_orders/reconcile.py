"""Compare what the doctor advised with what the hospital billed for the visit."""
import csv


def load_billing(path: str, visit_id: str):
    """Return {code: row} for one visit from a billing CSV (visit_id,item_code,item_name,amount)."""
    with open(path, newline="") as f:
        return {r["item_code"]: r for r in csv.DictReader(f) if r["visit_id"] == visit_id}


def reconcile(advised, billed):
    """Return rows of (status, item_code, name, evidence).

    NOT BILLED     advised in the consult, no bill line: likely lost revenue or the
                   patient went elsewhere. This is the leakage the front desk should chase.
    BILLED         advised and billed.
    NOT ADVISED    billed but not heard in the consult: worth an audit (or a gap in the scribe).
    """
    rows, advised_codes = [], set()
    for item in advised:
        advised_codes.add(item.code)
        status = "BILLED" if item.code in billed else "NOT BILLED"
        rows.append((status, item.code, item.name, item.evidence))
    for code, row in billed.items():
        if code not in advised_codes:
            rows.append(("NOT ADVISED", code, row["item_name"], ""))
    return rows
