# Project state and handoff

**2026-12-30 · v0.1.0 · Review candidate**

**Review branch** `review/evaluation-framework-v0.1`

**Owner direction** Start an independent workflow evaluation framework. The proposed design, example thresholds and test scenarios await review. The sponsor has not selected a pilot, accepted the scoring policy or authorized deployment.

## Task register

| Task | State | Evidence or next dependency |
| --- | --- | --- |
| EV-01 · Define the evaluation method | In review | [Method](docs/EVALUATION_METHOD.md) and [pilot plan](docs/PILOT_PLAN.md) |
| EV-02 · Build an offline scoring prototype | In review | [Engine](workflow_eval/engine.py), [input validation](workflow_eval/contracts.py) and [CLI](workflow_eval/__main__.py) |
| EV-03 · Check synthetic scenarios | Observed locally | [Regression labels](tests/synthetic_check.py), [engine tests](tests/test_engine.py) and [command tests](tests/test_cli.py) |
| EV-04 · Agree on one pilot | Next decision | Workflow owner supplies the task boundary, available evidence, rubric, critical gates and reviewer |
| EV-05 · Independently validate reliability | Pending | Approved environment, data path, unseen labeled cases and predeclared acceptance limits |

## What was observed

Python 3.12 ran 28 automated tests successfully. The two synthetic configurations contain eight planned cases, seven simulated captures and 32 planned checks. The evaluator matched the five seeded failures and 23 clean labels, left one check unverified, and kept three checks attached to an unexecuted case. Repeated runs of the same example inputs produced identical HTML and JSON in the test environment.

These examples are visible to developers. No independent pilot, external system, model, historical dataset or production connection has been tested. Operator-entered facts, reviewer independence and faithful capture remain assumptions to verify. The example scores are advisory.

## Resume

Read this file, [the README](README.md) and [pilot plan](docs/PILOT_PLAN.md). Verify the active branch and review status, then resolve EV-04 with the owner. Keep client-specific material in the appropriate authorized environment. Do not convert the synthetic findings into real platform ratings.
