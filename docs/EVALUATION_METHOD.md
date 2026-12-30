# Evaluation method and data contract

**Candidate v0.1 · Schema 1.** The score describes the captured workflow. A separate experiment measures how often the evaluator detects actual defects. Keep the two results distinct.

## 1. Define the test before seeing the output

The workflow owner specifies the decision, current procedure, mandatory steps, permitted exceptions and expected product. A subject matter expert builds the expected answers. A separate observer or export captures the result. An independent reviewer adjudicates judgment calls. Record assumptions, disagreements and any overlap of roles.

Freeze the input packet, suite version, reference answers, severity, weights and minimum score. Use the same task and applicable source versions for comparable targets. Keep the reference, labels and reviewer notes out of the target's prompts, indexes and accessible files. The examples are public teaching material and unsuitable as a blind test.

## 2. Prepare inputs

Use [the inventory suite](../examples/inventory/suite.json) and its [task packet](../examples/inventory/inputs.json) as a pattern. Use a distinct version whenever a task, rule or reference changes.

| File | Owner | Content and boundary |
| --- | --- | --- |
| `inputs.json` | Test coordinator | Only task and case data for the target. The operator controls delivery. The scorer does not run the target or verify the packet it received. |
| `suite.json` | Evaluator | Versioned criteria and expected values for every planned case. Withhold this file from the target. |
| `run.json` | Observer | One named target revision and run. Include captured output and independently observed process records when available. |
| `reviews.json` | Human reviewer | Optional file for review criteria. Contains the judgment, reviewer identifier, reference and note, bound to the suite and run. |
| `results.json` and `report.html` | Evaluator | Derived assessments. Keep with their source records under the same handling rules. |

The schema check in [contracts.py](../workflow_eval/contracts.py) rejects unknown fields, duplicate JSON keys, invalid weights and identifiers, inconsistent versions and stale review records. Use UTF-8 JSON. Identifiers use up to 80 letters, digits, dashes, dots or underscores, beginning with an ASCII letter or digit. Measurements are integers in declared units. Normalize decimals to fixed units such as cents before scoring. Exact comparisons distinguish booleans, integers and strings.

### Rubric

Set `schema` to 1. Match `suite_id` and string `version` across files. The suite defines a title, an integer threshold from 1 to 100, a map of criteria, and an `expected` map keyed by case ID. Each criterion specifies a channel, label, positive integer weight, severity and RIA text. The weights sum to 100. Each planned case has one expected value for every criterion. Use separate suites for genuinely different applicability rules.

| Channel | What qualifies | What absence means |
| --- | --- | --- |
| `output` | A complete artifact or complete export of the assessed fields | A missing mandatory field in a captured complete output fails. Withhold the entire channel if the capture itself is incomplete. |
| `trace` | An observed execution fact from a log or witnessed step | A missing log or step is unverified. An explicit contradiction fails. A statement in the final product cannot substitute for this record. |
| `review` | A separate person's documented decision on a stated criterion | Missing judgment remains unverified. The reference value is always true. |

Normalized evidence is an input assertion. A human must check its source, the mapping to fields, and the identity and independence of the reviewer. Use a record locator or short synthetic excerpt in `evidence`. The scorer never opens a locator.

### Capture and review

In [run.json](../examples/inventory/run.json), record `run_id`, a target name including its revision, and a subset of planned cases. Provide at least one output or trace capture per executed case. An entirely absent case is treated as NOT_RUN. A case executed with no usable record needs a separate incident note because this version cannot distinguish it from an unexecuted case. Record that limitation with the results.

For each required judgment, copy the layout of [reviews.json](../examples/inventory/reviews.json). Use the following commands to compute the two input fingerprints before review.

```sh
python -m workflow_eval digest examples/inventory/suite.json
python -m workflow_eval digest examples/inventory/run.json
```

Record the first value as `suite_sha256` and the second as `run_sha256`. A changed input requires fresh review. These fingerprints identify parsed JSON regardless of key order or formatting. They do not authenticate the person, prove source accuracy or protect files from editing. Preserve originals separately.

## 3. Apply the decision rule

1. Exact typed matches earn their weight. Confirmed failures earn zero. Critical, major and minor severities are preassigned. Only critical failures always override the score.
2. The lower score is the sum of passed weights. The upper score is 100 minus the sum of failed weights. These bounds describe missing information, not statistical confidence.
3. An unexecuted case is NOT_RUN. Otherwise a critical failure or upper score below the threshold gives NO-GO, even with other gaps. Any remaining unknown evidence gives INCONCLUSIVE. Complete evidence meeting the threshold gives GO.
4. A suite receives NO-GO if any case receives NO-GO. Otherwise missing runs or inconclusive cases give INCONCLUSIVE. All cases must receive GO for a suite GO. Never average away a failed case.
5. Record each deficiency, its supporting evidence and proposed action. Track an owner, correction, rerun ID and final disposition separately. A tolerated defect still receives a recommendation. A missing record calls for evidence collection.

For example, a correct answer worth 90 points with a missing 10-point review record has a 90–100 range and remains inconclusive. An observed late approval designated critical yields NO-GO at 90. These findings require different follow-up actions.

## 4. Evaluate the evaluator

[The synthetic check](../tests/synthetic_check.py) compares every criterion against a hand-written label outside the scoring code. It reports true positives (TP), false positives (FP), true negatives (TN) and false negatives (FN), treating a defect as positive. Unknown evidence and missing runs are separately counted. Any unexpected status fails regression verification. An abstention on a known defect counts as a miss.

For a real validation study, freeze an independently labeled holdout set before tuning. Report detection rate TP/(TP+FN), false-alarm rate FP/(FP+TN), false negatives by severity, unassessed counts, coverage and sample sizes. Undefined ratios stay undefined. Report abstentions on known clean examples separately. Compare repeated target runs and independent reviewers. Keep correlated checks grouped by case when estimating uncertainty. Replaying the same saved input only measures scorer repeatability.
