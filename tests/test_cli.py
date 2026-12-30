import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from workflow_eval.__main__ import main
from workflow_eval.contracts import read_json
from tests.synthetic_check import ROOT


class CommandTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.temp = Path(folder.name)
        self.out = self.temp / "result"
        self.runfile = self.temp / "capture.json"
        self.suite = ROOT / "routing" / "suite.json"
        self.run_data = read_json(ROOT / "routing" / "run.json")
        self.args = ["evaluate", str(self.suite), str(self.runfile), "--out", str(self.out)]

    def invoke(self, args):
        with redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
            return main(args)

    def test_repeatability(self):
        second = self.temp / "other"
        for directory in (self.out, second):
            self.assertEqual(self.invoke(["demo", "--out", str(directory)]), 0)
        for name in ("report.html", "results.json"):
            self.assertEqual((self.out / name).read_bytes(), (second / name).read_bytes())

    def test_bad_json(self):
        for text in ('{"a":1,"a":2}', '{"x":NaN}', '{"x":1e9}', '[]', 'null', '{'):
            with self.subTest(text=text):
                self.runfile.write_text(text)
                self.assertEqual(self.invoke(self.args), 2)
                self.assertFalse(self.out.exists())

    def test_no_overwrite(self):
        self.out.mkdir()
        (self.out / "results.json").write_text("preserve")
        self.assertEqual(self.invoke(["demo", "--out", str(self.out)]), 2)
        self.assertEqual((self.out / "results.json").read_text(), "preserve")

    def test_html_escaping_and_no_go_exit(self):
        self.run_data["target"] = "<script>alert(1)</script>"
        self.runfile.write_text(json.dumps(self.run_data))
        self.assertEqual(self.invoke(self.args), 1)
        html = (self.out / "report.html").read_text(encoding="utf-8")
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)
        self.assertIn("Field absent", html)
        self.assertIn("NOT RUN", html)

    def test_go_exit(self):
        self.run_data["cases"] = {
            key: {"output": {"evidence": "simulated", "values": expected}}
            for key, expected in read_json(self.suite)["expected"].items()}
        self.runfile.write_text(json.dumps(self.run_data))
        self.assertEqual(self.invoke(self.args), 0)

    def test_unknown_exit(self):
        self.run_data["cases"] = {}
        self.runfile.write_text(json.dumps(self.run_data))
        self.assertEqual(self.invoke(self.args), 3)

    def test_review_file_loaded(self):
        base = ROOT / "inventory"
        args = ["evaluate", str(base / "suite.json"), str(base / "run.json"),
                "--reviews", str(base / "reviews.json"), "--out", str(self.out)]
        self.assertEqual(self.invoke(args), 1)
        report = read_json(self.out / "results.json")["assessments"][0]
        self.assertEqual(report["counts"]["assessed_checks"], 19)
