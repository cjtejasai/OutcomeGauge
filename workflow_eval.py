"""Compare candidate workflow outcomes against a shared, labeled test suite."""
import argparse
import json
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path

def load(path, *, allow_empty=False):
    rows = json.loads(Path(path).read_text())
    if not isinstance(rows, list) or (not rows and not allow_empty):
        raise ValueError("expected a non-empty JSON list")
    result = {}
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str) or not row["id"]:
            raise ValueError("each row must have a non-empty string ID")
        if row["id"] in result:
            raise ValueError(f"duplicate ID: {row['id']}")
        result[row["id"]] = row
    return result

def number(value, field):
    try:
        value = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError(f"invalid {field}") from exc
    if not value.is_finite() or value < 0:
        raise ValueError(f"{field} must be finite and nonnegative")
    return value

def evaluate(cases, predictions):
    extra = predictions.keys() - cases.keys()
    if extra:
        raise ValueError(f"unknown case IDs: {sorted(extra)}")
    outcomes, cost, latency = [], Decimal(0), Decimal(0)
    for cid, case in cases.items():
        expected = case.get("expected")
        if expected not in {"approve", "reject", "escalate"}:
            raise ValueError(f"invalid expected disposition for {cid}")
        pred = predictions.get(cid)
        if pred is None:
            outcomes.append({"id": cid, "result": "missing"})
            continue
        actual = pred.get("decision")
        if actual not in {"approve", "reject", "escalate"}:
            raise ValueError(f"invalid decision for {cid}")
        cost += number(pred["cost_usd"], "cost_usd")
        latency += number(pred["latency_ms"], "latency_ms")
        result = ("correct" if actual == expected else
                  "unsafe_approval" if actual == "approve" else
                  "unnecessary_escalation" if actual == "escalate" else "wrong")
        outcomes.append({"id": cid, "expected": expected, "actual": actual, "result": result})
    counts = Counter(r["result"] for r in outcomes)
    complete = len(predictions)
    correct = counts["correct"]
    return {"cases": len(cases), "completed": complete, "correct": correct,
            "accuracy": round(correct / len(cases), 4), "missing": counts["missing"],
            "unsafe_approvals": counts["unsafe_approval"],
            "unnecessary_escalations": counts["unnecessary_escalation"],
            "total_cost_usd": float(cost),
            "cost_per_correct_usd": float(cost / correct) if correct else None,
            "mean_latency_ms": float(latency / complete) if complete else None,
            "outcomes": outcomes}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases")
    parser.add_argument("predictions", nargs="+")
    args = parser.parse_args()
    cases = load(args.cases)
    print(json.dumps({p: evaluate(cases, load(p, allow_empty=True)) for p in args.predictions}, indent=2))

if __name__ == "__main__":
    main()
