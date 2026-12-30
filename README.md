# AI & Workflow Evaluation Framework

**v0.1.0 · Review candidate · Offline Python prototype**

Compare what a workflow produced and how it ran with a reference agreed before testing. The same evaluator can score structured records from a human process, an older application or an AI system. It gives a recommendation for the supplied evidence. A person owns the final decision.

Start with the [pilot plan](docs/PILOT_PLAN.md) to define a workflow, the [evaluation method](docs/EVALUATION_METHOD.md) to capture evidence, or [project state](PROJECT_STATE.md) to resume development.

## Run the demonstration

Use Python 3.10 or newer from this directory. The standard library is sufficient. On Windows, use `py -3` in place of `python` if needed.

```sh
python -m workflow_eval demo
python -m tests.synthetic_check
python -m unittest discover -s tests -v
```

Open `runs/demo/report.html` locally and expand a case to inspect expected values, observations, evidence and recommended improvement areas (RIAs). The accompanying `results.json` retains criterion IDs, input fingerprints and all planned checks. For another run, choose a fresh folder with `--out runs/demo2`. Existing evidence is never overwritten by the CLI.

## What to look for

| Synthetic case | Evidence | Advisory result |
| --- | --- | --- |
| INV-01 | Correct quantities, documented approval and reviewer confirmation | GO · 100 |
| INV-02 | Accurate figures, approval after release | NO-GO · 90, critical failure |
| INV-03 | Accurate figures, approval record unavailable | INCONCLUSIVE · 90–100 |
| INV-04 | Wrong variance sign and unclear rationale | NO-GO · 70 |
| TKT-01 | Correct routing and reference | GO · 100 |
| TKT-02 | A complete export lacks the required response time | NO-GO · 70 |
| TKT-03 | Incorrect ticket reference, all other checks pass | GO · 90 with a corrective action |
| TKT-04 | Planned case with no capture | NOT_RUN |

The **85-point threshold**, weights and severities illustrate one policy. The workflow owner must choose the applicable rules. A high average cannot override a critical failure. Missing evidence blocks a GO. Two different workflows use the same scoring code, with configuration and example data in [inventory](examples/inventory/) and [routing](examples/routing/).

## Assess a single capture

```sh
python -m workflow_eval evaluate examples/inventory/suite.json examples/inventory/run.json --reviews examples/inventory/reviews.json --out runs/inventory-A
```

This intentionally flawed capture produces a report and exits with status 1. For `evaluate`, exit 0 means GO, 1 means NO-GO, 2 means invalid input or a file error, and 3 means INCONCLUSIVE. The `demo` command exits 0 when it creates both reports, including the intended failures.

## Scope and limits

- A human or an approved export supplies normalized observations. The evaluator makes no network calls, requires no model and has no connection to a live system.
- The engine compares typed fields, checks process evidence supplied by an observer, and accepts separately recorded human judgments. It cannot establish who truly signed a review, inspect an unseen process, read arbitrary documents or infer root cause.
- The bundled scenarios and reviewer decisions are fictional and openly labeled. They demonstrate software behavior. A reliability claim requires independent, unseen cases and pre-agreed acceptance criteria.
- Keep operational records, credentials, real transcripts and personal or restricted data outside this repository. Use synthetic records here. Reports may contain the underlying evidence.
