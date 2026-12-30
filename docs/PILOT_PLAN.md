# First pilot · Proposed scope and interview guide

**Decision for the sponsor.** Choose one bounded workflow whose inputs, expected product, mandatory steps and exceptions an independent reviewer can explain. Agree on what a wrong recommendation would cost. Start with synthetic cases in an approved test environment.

## Questions for the workflow owner

| Decision | What to record during intake |
| --- | --- |
| Boundary | What starts and ends this task? Which steps, target versions and decisions are in scope? |
| Success | Which procedure, date, approved exceptions and calculation rules govern? What other answers are acceptable? |
| Evidence | Can an observer obtain the full product, relevant logs, intermediate decisions and approval sequence? What remains unknowable? |
| Defects | Which errors require an automatic stop? Which warrant an improvement recommendation? What should the process do with incomplete input? |
| Independence | Who supplies the reference? Who reviews ambiguous cases? Who adjudicates disagreements and signs the decision? |
| Acceptance | What missed-defect and false-alarm limits are acceptable? How much evidence is needed? Which outcomes are unacceptable regardless of score? |

## Test environment checklist

- Confirm the designated environment owner, test boundary, acceptable sources, retention, output destination and permitted audience. Confirm whether the environment hosts the evaluation, is the target, or both.
- Verify an authorized way to execute Python 3.10+ or arrange an approved manual assessment. Confirm whether local HTML reports can be opened. A manual walkthrough cannot establish software execution on that environment.
- Verify that the operator may access the target and export normalized records. Keep answer keys and reviewer notes inaccessible to the target. Record target release, model or settings, time cutoff, retry policy, access scope and data snapshot.
- Use read-only test records and simulated effects. If the target could change a live record or send a message, isolate that path before testing. Define the stop procedure and incident owner.
- Prepare one clean example, known failures including critical errors, omitted fields, valid alternatives, blocked cases and missing traces. Allocate a separate unseen set before adjusting the rubric.

## Suggested effort allocation

Treat the following as a planning estimate for a 40-hour pilot. It assumes timely inputs and an existing approved environment. No production deployment or live connector is included.

| Work | Hours | Exit evidence |
| --- | ---: | --- |
| Scope and access | 4 | Named owner, workflow, decision and authorized data path |
| Rubric and acceptance | 6 | Agreed rule inventory, critical gates, threshold and review procedure |
| Reference material | 6 | Labeled calibration and held-out cases, including hard negatives |
| Configuration | 10 | Versioned suite, field mapping and independently checked capture |
| Execution and retest | 8 | Frozen run evidence, missed defects, false alarms, skipped cases and repeatability |
| Assessment | 6 | Deficiencies, improvements, owners, uncertainties and final recommendation |
| **Total** | **40** | **One bounded pilot** |

## How to decide

**Proceed to the pilot** once the owner approves the scope, method, access and data handling. **Defer a reliability claim** until unseen cases meet the agreed acceptance criteria with adequate coverage. If access is delayed, deliver the synthetic demonstration, explicitly document untested capabilities and preserve the actual pilot as pending.

For comparison across systems, replay the same approved cases separately, with a fresh run ID per target and repetition. Keep configuration, authority and available information comparable. Separate human review burden, preparation effort and elapsed runtime. Repeat with a materially different workflow and measure configuration effort, code changes and regressions before claiming broader reuse.

## Finding record

| Case / criterion | Expected and observed | Evidence | Severity or gap | Suggested action | Owner / due | Retest and disposition |
| --- | --- | --- | --- | --- | --- | --- |
| INV-02 / approval | Required before release. Observed 12 minutes later. | Synthetic log 02 | Critical | Prevent release until approved and retest with approval withheld. | To assign | Pending |

**Final decision record.** Include scope, run and suite revisions, coverage, critical misses, false alarms, unresolved evidence, known limitations, proposed actions, named decision owner and date. A GO for the tested scope cannot authorize other uses.
