"""Evaluate each planned case, keeping proven defects distinct from evidence gaps."""

from collections import Counter

from . import __version__
from .contracts import digest, validate


def _check(name, rule, expected, capture, decisions):
    channel = rule["channel"]
    check = dict(rule, criterion=name, expected=expected, actual=None, evidence=None)
    if capture is None:
        return dict(check, status="NOT_RUN", action="Run this planned case and retain its evidence.")
    if channel == "review":
        if name not in decisions:
            return dict(check, status="UNVERIFIED", action="Obtain an independent review with a rationale.")
        decision = decisions[name]
        check.update(actual=decision["passed"], reviewer=decision["reviewer"],
                     note=decision["note"], evidence=decision["evidence"])
    else:
        record = capture.get(channel)
        if record is None:
            return dict(check, status="UNVERIFIED", action=f"Obtain the missing {channel} record.")
        check["evidence"] = record["evidence"]
        if name not in record["values"]:
            if channel == "trace":
                return dict(check, status="UNVERIFIED", action="Obtain evidence of the process step.")
            return dict(check, status="FAIL", reason="Required field absent from captured output.",
                        action=rule["ria"])
        check["actual"] = record["values"][name]
    actual = check["actual"]
    if type(actual) is type(expected) and actual == expected:
        return dict(check, status="PASS", action=None)
    return dict(check, status="FAIL", reason="Observed value differs from the reference.",
                action=rule["ria"])


def _case(case_id, suite, run, observations):
    capture = run["cases"].get(case_id)
    checks = [_check(name, rule, suite["expected"][case_id][name], capture, observations)
              for name, rule in sorted(suite["criteria"].items())]
    confirmed = sum(c["weight"] for c in checks if c["status"] == "PASS")
    lost = sum(c["weight"] for c in checks if c["status"] == "FAIL")
    critical = [c["criterion"] for c in checks if c["status"] == "FAIL" and c["severity"] == "critical"]
    upper = 100 - lost
    if capture is None:
        outcome, reason = "NOT_RUN", "No execution record supplied."
    elif critical:
        outcome, reason = "NO-GO", "Critical failure in " + ", ".join(critical) + "."
    elif upper < suite["threshold"]:
        outcome, reason = "NO-GO", "Even the highest possible score falls below the threshold."
    elif confirmed < upper:
        outcome, reason = "INCONCLUSIVE", "Some required evidence is unavailable."
    else:
        outcome, reason = "GO", "Threshold met with complete evidence and no critical failures."
    return {"case_id": case_id, "outcome": outcome, "reason": reason,
            "score_min": confirmed, "score_max": upper, "checks": checks}


def evaluate(suite, run, reviews=None):
    """Return a deterministic recommendation. All planned cases remain in scope."""
    validate(suite, run, reviews)
    decisions = reviews["cases"] if reviews is not None else {}
    cases = [_case(case_id, suite, run, decisions.get(case_id, {}))
             for case_id in sorted(suite["expected"])]
    outcomes = Counter(c["outcome"] for c in cases)
    statuses = Counter(c["status"] for case in cases for c in case["checks"])
    recommendation = "GO"
    if outcomes["NO-GO"]:
        recommendation = "NO-GO"
    elif outcomes["INCONCLUSIVE"] or outcomes["NOT_RUN"]:
        recommendation = "INCONCLUSIVE"
    return {
        "engine_version": __version__, "schema": suite["schema"], "suite_id": suite["suite_id"],
        "title": suite["title"], "version": suite["version"], "threshold": suite["threshold"],
        "run_id": run["run_id"], "target": run["target"], "recommendation": recommendation,
        "input_sha256": {"suite": digest(suite), "run": digest(run),
                         "reviews": digest(reviews) if reviews is not None else None},
        "counts": {"planned_cases": len(cases), "executed_cases": len(run["cases"]),
                   "planned_checks": sum(statuses.values()),
                   "assessed_checks": statuses["PASS"] + statuses["FAIL"],
                   "outcomes": dict(outcomes), "checks": dict(statuses)},
        "cases": cases,
    }
