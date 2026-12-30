"""Strict, versioned JSON inputs. Only the evaluator owns the answer key."""

import hashlib
import json
import re
from pathlib import Path

ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}")
SHARED = {"schema", "suite_id", "version"}
CHANNELS = {"output", "trace", "review"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def _unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"Repeated JSON key {key!r}")
        result[key] = value
    return result


def _invalid_number(value):
    raise ValueError(f"Use integers or normalized strings for measurements, got {value}")


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=_unique,
                      parse_constant=_invalid_number, parse_float=_invalid_number)


def digest(data):
    serialized = json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(serialized.encode("ascii")).hexdigest()


def _object(value, where, required=(), optional=()):
    require(type(value) is dict, f"{where} must be an object")
    missing = set(required) - value.keys()
    unknown = value.keys() - set(required) - set(optional)
    require(not missing, f"{where} missing {sorted(missing)}")
    require(not unknown, f"{where} unknown fields {sorted(unknown)}")


def _text(value, where):
    require(isinstance(value, str) and value.strip(), f"{where} must be nonblank text")


def _id(value, where):
    require(isinstance(value, str) and ID.fullmatch(value), f"Invalid identifier at {where}")


def _mapping(value, where):
    require(type(value) is dict and value, f"{where} must be a nonempty object")
    for key in value:
        _id(key, where)


def _scalar(value, where):
    require(type(value) in (bool, int, str), f"{where} must be boolean, integer or text")


def _validate_suite(suite):
    _object(suite, "suite", SHARED | {"title", "threshold", "criteria", "expected"})
    require(type(suite["schema"]) is int and suite["schema"] == 1, "Unsupported schema")
    for field in ("suite_id", "version"):
        _id(suite[field], field)
    _text(suite["title"], "title")
    limit = suite["threshold"]
    require(type(limit) is int and 1 <= limit <= 100, "threshold must be an integer from 1 to 100")

    criteria = suite["criteria"]
    _mapping(criteria, "criteria")
    for name, rule in criteria.items():
        _object(rule, name, {"channel", "label", "weight", "severity", "ria"})
        for field in ("label", "ria", "channel", "severity"):
            _text(rule[field], f"{name}.{field}")
        require(rule["channel"] in CHANNELS, f"{name} has an unknown evidence channel")
        require(rule["severity"] in ("critical", "major", "minor"), f"{name} has invalid severity")
        require(type(rule["weight"]) is int and 1 <= rule["weight"] <= 100,
                f"{name} needs a positive integer weight")
    require(any(rule["channel"] != "review" for rule in criteria.values()),
            "At least one output or trace criterion is required")
    require(sum(rule["weight"] for rule in criteria.values()) == 100, "Weights must total 100")

    _mapping(suite["expected"], "expected")
    for case_id, expected in suite["expected"].items():
        _object(expected, case_id, criteria)
        for name, value in expected.items():
            _scalar(value, f"{case_id}.{name}")
            if isinstance(value, str):
                _text(value, f"{case_id}.{name}")
            if criteria[name]["channel"] == "review":
                require(value is True, f"{case_id}.{name} must expect a positive reviewer finding")


def _match(suite, data, where):
    for field in SHARED:
        require(type(data[field]) is type(suite[field]) and data[field] == suite[field],
                f"{where}.{field} does not match the suite")


def validate(suite, run, reviews=None):
    _validate_suite(suite)
    _object(run, "run", SHARED | {"run_id", "target", "cases"})
    _match(suite, run, "run")
    _id(run["run_id"], "run_id")
    _text(run["target"], "target")
    _object(run["cases"], "run.cases", optional=suite["expected"])
    channels = {channel: {name for name, rule in suite["criteria"].items()
                          if rule["channel"] == channel} for channel in CHANNELS}

    for case_id, case in run["cases"].items():
        _object(case, case_id, optional={c for c in ("output", "trace") if channels[c]})
        require(case, f"{case_id} has no capture. Omit an unexecuted case.")
        for channel, capture in case.items():
            where = f"{case_id}.{channel}"
            _object(capture, where, {"evidence", "values"})
            _text(capture["evidence"], where + ".evidence")
            _object(capture["values"], where + ".values", optional=channels[channel])
            for name, value in capture["values"].items():
                _scalar(value, f"{where}.{name}")

    if reviews is None:
        return
    _object(reviews, "reviews", SHARED | {"run_id", "run_sha256", "suite_sha256", "cases"})
    _match(suite, reviews, "reviews")
    require(reviews["run_id"] == run["run_id"] and reviews["run_sha256"] == digest(run)
            and reviews["suite_sha256"] == digest(suite), "Reviews belong to different inputs")
    _object(reviews["cases"], "reviews.cases", optional=run["cases"])
    for case_id, decisions in reviews["cases"].items():
        _object(decisions, case_id, optional=channels["review"])
        for name, decision in decisions.items():
            _object(decision, name, {"passed", "reviewer", "evidence", "note"})
            require(type(decision["passed"]) is bool, f"{name}.passed must be boolean")
            for field in ("reviewer", "evidence", "note"):
                _text(decision[field], f"{case_id}.{name}.{field}")
