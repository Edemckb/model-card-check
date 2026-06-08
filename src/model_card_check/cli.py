from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from .checker import Report, check_model_card


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="model-card-check",
        description="Audit Hugging Face model cards before publication.",
    )
    parser.add_argument("paths", nargs="+", type=Path, help="README.md or model card paths")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Print machine-readable JSON")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as failures")
    return parser


def _print_report(report: Report) -> None:
    status = "PASS" if report.passed else "FAIL"
    print(f"{status} {report.path} ({report.errors} errors, {report.warnings} warnings)")
    for finding in report.findings:
        location = f":{finding.line}" if finding.line else ""
        print(f"  {finding.severity.upper():7} {finding.code}{location} - {finding.message}")


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    reports = [check_model_card(path) for path in args.paths]
    if args.as_json:
        print(json.dumps([report.to_dict() for report in reports], indent=2))
    else:
        for report in reports:
            _print_report(report)
    return int(any(report.errors or (args.strict and report.warnings) for report in reports))

