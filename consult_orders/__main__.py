"""CLI: python -m consult_orders data/consult_01.txt --billing data/billing.csv --visit V001"""
import argparse
import json
import os

from . import extract, grounding, reconcile


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("transcript")
    p.add_argument("--billing", required=True)
    p.add_argument("--visit", required=True)
    p.add_argument("--llm", action="store_true", help="use Groq LLM extraction (needs GROQ_API_KEY)")
    p.add_argument("--json", action="store_true", help="print the full report as JSON")
    a = p.parse_args()

    transcript = open(a.transcript, encoding="utf-8").read()
    skipped = []
    if a.llm and os.environ.get("GROQ_API_KEY"):
        from .llm import extract_with_llm
        items = extract_with_llm(transcript)
    else:
        items, skipped = extract.extract(transcript)
    grounded, rejected = grounding.check(items, transcript)
    rows = reconcile.reconcile(grounded, reconcile.load_billing(a.billing, a.visit))

    if a.json:
        print(json.dumps({
            "visit": a.visit,
            "advised": [i.to_dict() for i in grounded],
            "rejected_ungrounded": [{**i.to_dict(), "reason": r} for i, r in rejected],
            "mentioned_not_advised": skipped,
            "reconciliation": [dict(zip(["status", "code", "name", "evidence"], r)) for r in rows],
        }, indent=2, ensure_ascii=False))
        return
    print(f"Visit {a.visit}: {len(grounded)} advised items, {len(rejected)} rejected as ungrounded\n")
    for status, code, name, evidence in rows:
        flag = "!!" if status == "NOT BILLED" else "  "
        print(f"{flag} {status:<12} {code:<11} {name:<26} {evidence[:60]}")
    for s in skipped:
        print(f"   (skipped {s['name']}: {s['reason']})")


if __name__ == "__main__":
    main()
