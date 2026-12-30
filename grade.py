"""Grade a JSON Lines submission against the invoice reference answers."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parent
STATUSES = {"paid", "credit", "open", "review"}


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"repeated JSON key {key!r}")
        result[key] = value
    return result


def read_answers(lines: Iterable[str], expected: set[str]) -> dict:
    answers = {}
    for index, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line, object_pairs_hook=unique_keys)
        except ValueError as exc:
            raise ValueError(f"line {index}: {exc}") from exc
        if not isinstance(row, dict) or not isinstance(row.get("id"), str):
            raise ValueError(f"line {index}: each answer requires a string id")
        key = row["id"]
        if key not in expected:
            raise ValueError(f"line {index}: unknown id {key!r}")
        if key in answers:
            raise ValueError(f"line {index}: duplicate answer {key!r}")
        answers[key] = row
    return answers


def check(row: dict | None, truth: dict) -> list[str]:
    if row is None:
        return ["missing"]
    if set(row) != {"id", "status", "balance"}:
        return ["schema"]
    status, balance = row["status"], row["balance"]
    if not isinstance(status, str) or status not in STATUSES:
        return ["schema"]
    # JSON booleans must never count as integer currency amounts.
    if balance is not None and type(balance) is not int:
        return ["schema"]
    return [key for key in ("status", "balance") if row[key] != truth[key]]


def grade(lines: Iterable[str], reference: dict) -> dict:
    answers = read_answers(lines, set(reference))
    failures = []
    for key, truth in reference.items():
        issues = check(answers.get(key), truth)
        if issues:
            failures.append({"id": key, "failed": issues, "reason": truth["reason"]})
    return {
        "passed": len(reference) - len(failures),
        "total": len(reference),
        "failures": failures,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("answers", type=Path)
    parser.add_argument("--strict", action="store_true", help="exit 1 on any incorrect answer")
    args = parser.parse_args()
    try:
        truth = json.loads((ROOT / "reference.json").read_text(encoding="utf-8"),
                           object_pairs_hook=unique_keys)
        with args.answers.open(encoding="utf-8") as stream:
            report = grade(stream, truth)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))
    return int(args.strict and bool(report["failures"]))


if __name__ == "__main__":
    raise SystemExit(main())
