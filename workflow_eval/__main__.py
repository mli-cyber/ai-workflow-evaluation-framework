"""Command line interface. Run from the repository root with python -m workflow_eval."""

import argparse
import json
import sys
from pathlib import Path

from .contracts import digest, read_json
from .engine import evaluate
from .report import render


def assess(suite_path, run_path, reviews_path=None):
    return evaluate(read_json(suite_path), read_json(run_path),
                    read_json(reviews_path) if reviews_path else None)


def _write(reports, directory, demo):
    document = render(reports, demo=demo)
    data = json.dumps({"demo": demo, "assessments": reports}, indent=2, sort_keys=True)
    directory.mkdir(parents=True, exist_ok=False)
    (directory / "results.json").write_text(data + "\n", encoding="utf-8")
    (directory / "report.html").write_text(document, encoding="utf-8")
    for report in reports:
        counts = report["counts"]
        print(f"{report['title']} | {report['recommendation']} | "
              f"{counts['assessed_checks']}/{counts['planned_checks']} checks assessed")
    print(directory / "report.html")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Assess recorded workflow evidence offline.")
    commands = parser.add_subparsers(dest="command", required=True)
    demo = commands.add_parser("demo", help="Score both synthetic examples.")
    demo.add_argument("--out", type=Path, default=Path("runs/demo"), help="New report directory")
    job = commands.add_parser("evaluate", help="Score a frozen suite and captured run.")
    job.add_argument("suite", type=Path)
    job.add_argument("run", type=Path)
    job.add_argument("--reviews", type=Path, help="Separate reviewer decisions")
    job.add_argument("--out", type=Path, required=True, help="New report directory")
    fingerprint = commands.add_parser("digest", help="Identify a JSON input for a review record.")
    fingerprint.add_argument("file", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "digest":
            print(digest(read_json(args.file)))
            return 0
        if args.command == "demo":
            root = Path(__file__).resolve().parents[1] / "examples"
            inv, route = root / "inventory", root / "routing"
            reports = [assess(inv / "suite.json", inv / "run.json", inv / "reviews.json"),
                       assess(route / "suite.json", route / "run.json")]
            _write(reports, args.out, demo=True)
            return 0
        report = assess(args.suite, args.run, args.reviews)
        _write([report], args.out, demo=False)
        return {"GO": 0, "NO-GO": 1, "INCONCLUSIVE": 3}[report["recommendation"]]
    except FileExistsError:
        print("Output path exists. Choose a new --out directory to preserve prior evidence.", file=sys.stderr)
    except (OSError, ValueError, RecursionError) as exc:
        print(f"Evaluation stopped. {exc}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
