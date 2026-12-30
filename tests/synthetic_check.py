"""Public regression labels for the demo only. Never imported by the scoring engine."""

from collections import Counter
from pathlib import Path

from workflow_eval.__main__ import assess

ROOT = Path(__file__).resolve().parents[1] / "examples"

# Columns follow the named criteria below. F = defect, P = clean, U = unknown, N = no run.
LABELS = {
    "inventory": (
        ("closing_units", "variance", "action", "approval", "explanation"),
        {"INV-01": "PPPPP", "INV-02": "PPPFP", "INV-03": "PPPUP", "INV-04": "PFPPF"}
    ),
    "routing": (
        ("queue", "response_hours", "reference"),
        {"TKT-01": "PPP", "TKT-02": "PFP", "TKT-03": "PPF", "TKT-04": "NNN"}
    ),
}
CODES = {"F": "FAIL", "P": "PASS", "U": "UNVERIFIED", "N": "NOT_RUN"}


def compare():
    counts = Counter()
    mismatches = []
    for name, (criteria, cases) in LABELS.items():
        folder = ROOT / name
        reviews = folder / "reviews.json"
        result = assess(folder / "suite.json", folder / "run.json", reviews if reviews.exists() else None)
        actual = {(case["case_id"], check["criterion"]): check["status"]
                  for case in result["cases"] for check in case["checks"]}
        expected = {(cid, key): CODES[label] for cid, row in cases.items()
                    for key, label in zip(criteria, row, strict=True)}
        for key in sorted(actual.keys() | expected.keys()):
            truth, observed = expected.get(key), actual.get(key)
            if truth != observed:
                mismatches.append((key, truth, observed))
            if truth in ("UNVERIFIED", "NOT_RUN"):
                counts[truth] += 1
            elif truth == "FAIL":
                counts["TP" if observed == "FAIL" else "FN"] += 1
            elif truth == "PASS":
                if observed not in ("FAIL", "PASS"):
                    counts["ABSTAIN_ON_CLEAN"] += 1
                else:
                    counts["FP" if observed == "FAIL" else "TN"] += 1
    return counts, mismatches


if __name__ == "__main__":
    totals, errors = compare()
    print("Public synthetic regression cases only")
    for key in ("TP", "FP", "TN", "FN", "UNVERIFIED", "NOT_RUN", "ABSTAIN_ON_CLEAN"):
        print(f"{key:<18} {totals[key]}")
    for error in errors:
        print("Mismatch", error)
    raise SystemExit(1 if errors else 0)
