"""Self-contained HTML. Input values are always escaped and rendered as text."""

import json
from html import escape
from pathlib import Path


def _label(value):
    return escape(str(value))


def _badge(value):
    tone = {"PASS": "good", "GO": "good", "FAIL": "bad", "NO-GO": "bad",
            "UNVERIFIED": "warn", "INCONCLUSIVE": "warn", "NOT_RUN": "neutral"}[value]
    return f'<span class="badge {tone}">{value.replace("_", " ")}</span>'


def _value(value):
    return _label(json.dumps(value, ensure_ascii=False))


def _row(check):
    actual = _value(check["actual"])
    if check["actual"] is None:
        actual = "Field absent" if check["status"] == "FAIL" else "Unknown"
    evidence = _label(check["evidence"] or "No evidence supplied")
    if "reviewer" in check:
        evidence += f' · {_label(check["reviewer"])} · {_label(check["note"])}'
    return f"""<li><div>{_badge(check['status'])} <strong>{_label(check['label'])}</strong>
      <span class="meta">{check['channel']} · {check['weight']} pts · {check['severity']}</span></div>
      <p>Expected <code>{_value(check['expected'])}</code> &nbsp; Observed <code>{actual}</code></p>
      <p class="source">{evidence}</p></li>"""


def _case(case):
    checks = case["checks"]
    failed = [c for c in checks if c["status"] == "FAIL"]
    score = str(case["score_min"])
    if case["outcome"] == "NOT_RUN":
        score = "—"
    elif case["score_min"] != case["score_max"]:
        score += f"–{case['score_max']}"
    actions = []
    if case["outcome"] == "NOT_RUN":
        actions.append("<p>Run the missing case before drawing conclusions about coverage.</p>")
    else:
        for check in sorted(checks, key=lambda c: c["severity"] != "critical"):
            if check["action"]:
                tag = "Evidence needed"
                if check["status"] == "FAIL":
                    tag = check["severity"].capitalize() + " · " + _label(check["criterion"])
                actions.append(f'<p><b>{tag}</b> &nbsp;{_label(check["action"])}</p>')
    # Describe incomplete evidence even when a confirmed failure already settles the decision.
    evidence = "".join(_row(check) for check in checks)
    return f"""<article>
      <div class="case"><code>{_label(case['case_id'])}</code>{_badge(case['outcome'])}
      <span class="reason">{_label(case['reason'])}</span><strong class="score">{score}</strong></div>
      <div class="actions">{''.join(actions)}</div>
      <details><summary>Inspect {len(checks)} checks · {len(failed)} failed</summary>
      <ol>{evidence}</ol></details></article>"""


def _section(report, index):
    counts = report["counts"]
    cases = "".join(_case(item) for item in report["cases"])
    return f"""<section>
      <header><div class="kicker">WORKFLOW {index:02} &nbsp; / &nbsp; {_label(report['suite_id'])} v{_label(report['version'])}</div>
      <h2>{_label(report['title'])} {_badge(report['recommendation'])}</h2>
      <p>{_label(report['target'])} · {_label(report['run_id'])} · {counts['executed_cases']} of {counts['planned_cases']} cases run
      · {counts['assessed_checks']} of {counts['planned_checks']} checks assessed · Threshold {report['threshold']}/100</p></header>
      {cases}</section>"""


def render(reports, *, demo):
    css = Path(__file__).with_name("report.css").read_text(encoding="utf-8")
    def total(key):
        return sum(report["counts"][key] for report in reports)

    checks = [check for report in reports for case in report["cases"] for check in case["checks"]]
    failures = [check for check in checks if check["status"] == "FAIL"]
    critical = sum(check["severity"] == "critical" for check in failures)
    stats = [(f"{total('executed_cases')} / {total('planned_cases')}", "Cases run"),
             (f"{total('assessed_checks')} / {total('planned_checks')}", "Checks assessed"),
             (len(failures), "Failed checks"), (critical, "Critical failures")]
    tiles = "".join(f'<div><strong>{number}</strong>{label}</div>' for number, label in stats)
    sections = "".join(_section(item, index) for index, item in enumerate(reports, 1))
    scope = "SYNTHETIC DEMO" if demo else "RECORDED EVIDENCE"
    intro = ("These fictional cases test the scoring rules. The findings describe simulated workflows only."
             if demo else "This assessment covers the supplied records. Independent review is required before use.")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Workflow assessment · {scope}</title><style>{css}</style></head>
<body><main>
<div class="hero"><div class="kicker">AI &amp; WORKFLOW EVALUATION &nbsp; / &nbsp; {scope}</div>
<h1>Workflow assessment</h1><p>{intro}</p><div class="stats">{tiles}</div></div>
<aside><b>Reading the findings</b> &nbsp; A critical failure overrides the score. A range shows
what missing evidence could change. Each finding includes a recommended action.
A GO is advisory and grants no release authority.</aside>
{sections}
<footer>Offline assessment &nbsp; / &nbsp; v{_label(reports[0]['engine_version'])} &nbsp; · &nbsp;
See results.json for input fingerprints and per-check evidence.</footer>
</main></body></html>"""
