import unittest

from workflow_eval.contracts import digest, read_json
from workflow_eval.engine import evaluate
from tests.synthetic_check import ROOT, compare


class EngineTests(unittest.TestCase):
    def setUp(self):
        inv = ROOT / "inventory"
        self.suite = read_json(inv / "suite.json")
        self.run = read_json(inv / "run.json")
        self.reviews = read_json(inv / "reviews.json")
        route = ROOT / "routing"
        self.routing = read_json(route / "suite.json")
        self.tickets = read_json(route / "run.json")

    def test_all_seeded_labels(self):
        counts, mismatches = compare()
        self.assertEqual(mismatches, [])
        self.assertEqual(dict(counts), {"TP": 5, "TN": 23, "UNVERIFIED": 1, "NOT_RUN": 3})

    def test_cases_match_task_packets(self):
        for suite in (self.suite, self.routing):
            packet = read_json(ROOT / suite["suite_id"] / "inputs.json")
            self.assertEqual(packet["suite_id"], suite["suite_id"])
            self.assertEqual(packet["version"], suite["version"])
            self.assertEqual(packet["cases"].keys(), suite["expected"].keys())

    def test_inventory_reference_recalculated(self):
        for cid, record in read_json(ROOT / "inventory" / "inputs.json")["cases"].items():
            expected = self.suite["expected"][cid]
            total = record["opening"] + record["receipts"] - record["issues"]
            difference = record["counted"] - total
            self.assertEqual(total, expected["closing_units"])
            self.assertEqual(difference, expected["variance"])
            self.assertEqual("INVESTIGATE" if difference else "MATCH", expected["action"])

    def test_routing_reference_recalculated(self):
        for cid, record in read_json(ROOT / "routing" / "inputs.json")["cases"].items():
            expected = self.routing["expected"][cid]
            self.assertEqual(expected["response_hours"], 2 if record["blocked"] else 24)
            self.assertEqual(expected["queue"], "SUPPORT" if record["topic"] == "device" else "ACCOUNTS")
            self.assertEqual(expected["reference"], record["reference"])

    def test_critical_failure_overrides_ninety(self):
        case = evaluate(self.suite, self.run, self.reviews)["cases"][1]
        self.assertEqual((case["score_min"], case["outcome"]), (90, "NO-GO"))
        self.assertIn("approval", case["reason"])

    def test_missing_trace_is_not_a_failure(self):
        case = evaluate(self.suite, self.run, self.reviews)["cases"][2]
        self.assertEqual((case["score_min"], case["score_max"], case["outcome"]),
                         (90, 100, "INCONCLUSIVE"))
        self.assertFalse(any(c["status"] == "FAIL" for c in case["checks"]))

    def test_missing_trace_field_is_not_a_failure(self):
        self.run["cases"]["INV-01"]["trace"]["values"] = {}
        check = next(c for c in evaluate(self.suite, self.run)["cases"][0]["checks"]
                     if c["criterion"] == "approval")
        self.assertEqual(check["status"], "UNVERIFIED")

    def test_missing_review_blocks_go(self):
        case = evaluate(self.suite, self.run)["cases"][0]
        self.assertEqual(case["outcome"], "INCONCLUSIVE")

    def test_capture_gap_is_distinct_from_missing_field(self):
        del self.run["cases"]["INV-01"]["output"]
        case = evaluate(self.suite, self.run)["cases"][0]
        self.assertEqual((case["score_min"], case["score_max"]), (10, 100))
        ticket = evaluate(self.routing, self.tickets)["cases"][1]
        failure = next(c for c in ticket["checks"] if c["status"] == "FAIL")
        self.assertIn("absent", failure["reason"])
        self.assertIn("hours", failure["action"])

    def test_decisive_failure_persists_with_gaps(self):
        case = evaluate(self.suite, self.run)["cases"][3]
        self.assertEqual((case["score_max"], case["outcome"]), (80, "NO-GO"))

    def test_missing_case_in_denominator(self):
        report = evaluate(self.routing, self.tickets)
        self.assertEqual(report["cases"][-1]["outcome"], "NOT_RUN")
        self.assertEqual(report["counts"]["checks"]["NOT_RUN"], 3)
        self.assertEqual(report["counts"]["planned_checks"], 12)
        self.assertEqual(report["recommendation"], "NO-GO")

    def test_no_data_no_pass(self):
        self.tickets["cases"] = {}
        report = evaluate(self.routing, self.tickets)
        self.assertEqual(report["recommendation"], "INCONCLUSIVE")
        self.assertEqual(report["counts"]["executed_cases"], 0)

    def test_complete_clean_and_boundary(self):
        self.tickets["cases"]["TKT-02"]["output"]["values"]["response_hours"] = 2
        self.routing["threshold"] = 90
        self.assertEqual(evaluate(self.routing, self.tickets)["recommendation"], "INCONCLUSIVE")
        self.tickets["cases"]["TKT-04"] = {
            "output": {"evidence": "Row 4", "values": self.routing["expected"]["TKT-04"]}}
        report = evaluate(self.routing, self.tickets)
        self.assertEqual(report["recommendation"], "GO")
        self.assertEqual(report["counts"]["checks"]["FAIL"], 1)
        self.routing["threshold"] = 91
        self.assertEqual(evaluate(self.routing, self.tickets)["recommendation"], "NO-GO")

    def test_bool_is_not_integer(self):
        self.run["cases"]["INV-01"]["trace"]["values"]["approval"] = 1
        self.assertEqual(evaluate(self.suite, self.run)["cases"][0]["outcome"], "NO-GO")

    def test_no_self_review_in_run(self):
        self.run["cases"]["INV-01"]["review"] = {"passed": True}
        with self.assertRaises(ValueError):
            evaluate(self.suite, self.run)

    def test_wrong_channel_cannot_prove_approval(self):
        self.run["cases"]["INV-01"]["output"]["values"]["approval"] = True
        with self.assertRaises(ValueError):
            evaluate(self.suite, self.run)

    def test_unrelated_review_rejected(self):
        self.reviews["cases"]["INV-01"]["approval"] = {}
        with self.assertRaises(ValueError):
            evaluate(self.suite, self.run, self.reviews)

    def test_revised_capture_invalidates_reviews(self):
        self.run["cases"]["INV-01"]["output"]["evidence"] = "Other"
        with self.assertRaisesRegex(ValueError, "different inputs"):
            evaluate(self.suite, self.run, self.reviews)

    def test_revised_rubric_invalidates_reviews(self):
        self.suite["threshold"] = 80
        with self.assertRaisesRegex(ValueError, "different inputs"):
            evaluate(self.suite, self.run, self.reviews)

    def test_malformed_contracts_rejected(self):
        for obj, field, bad in [
            (self.run, "version", "1.2"), (self.run, "schema", True), (self.run, "target", " "),
            (self.suite, "expected", {}), (self.suite, "threshold", -1),
            (self.suite, "threshold", True), (self.suite, "criteria", []),
            (self.suite["criteria"]["action"], "weight", 24),
            (self.suite["criteria"]["action"], "severity", "cosmetic"),
            (self.suite["expected"], "INV-02", {"action": "MATCH"}),
            (self.run["cases"]["INV-02"]["trace"], "evidence", "  "),
            (self.reviews["cases"]["INV-02"]["explanation"], "passed", "yes"),
            (self.reviews["cases"]["INV-02"]["explanation"], "reviewer", ""),
        ]:
            with self.subTest(field=field, bad=bad):
                original = obj[field]
                obj[field] = bad
                with self.assertRaises(ValueError):
                    evaluate(self.suite, self.run, self.reviews if field in ("passed", "reviewer") else None)
                obj[field] = original

    def test_reordered_keys_stable(self):
        original = evaluate(self.suite, self.run, self.reviews)
        before = digest(self.suite)
        self.suite["criteria"] = dict(reversed(self.suite["criteria"].items()))
        self.assertEqual(before, digest(self.suite))
        self.assertEqual(original, evaluate(self.suite, self.run, self.reviews))
