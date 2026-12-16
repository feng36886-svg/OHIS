"""Command-line entry point for the OHIS reference validator."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .validate import (
    ValidationResult,
    load_json,
    validate_motion_file,
    validate_profile_file,
    validate_report_file,
)

REPO_ROOT = Path(__file__).resolve().parent.parent


def _print_result(title: str, result: ValidationResult, as_json: bool) -> None:
    if as_json:
        print(json.dumps(result.as_dict(), ensure_ascii=False, indent=2))
        return
    status = "PASS" if result.valid else "FAIL"
    print(f"[{status}] {title}")
    for issue in result.issues:
        print(f"  issue {issue['path']}: {issue['message']}")
    for warning in result.warnings:
        print(f"  warning {warning['path']}: {warning['message']}")
    if result.valid and not result.warnings:
        print("  no issues")


def _validate_examples(as_json: bool) -> int:
    examples = REPO_ROOT / "examples"
    profile_path = examples / "robots" / "toy12" / "toy12.ohis-profile.json"
    checks: list[tuple[str, ValidationResult]] = []
    checks.append(("robot profile", validate_profile_file(profile_path)))
    for motion_path in sorted((examples / "motions").glob("*.ohis.json")):
        data = load_json(motion_path)
        if data.get("representation") == "robot":
            result = validate_motion_file(motion_path, profile_path=profile_path)
        else:
            result = validate_motion_file(motion_path)
        checks.append((str(motion_path.relative_to(REPO_ROOT)), result))
    for report_path in sorted((examples / "reports").glob("*.ohis-report.json")):
        checks.append((str(report_path.relative_to(REPO_ROOT)), validate_report_file(report_path)))

    failed = 0
    for title, result in checks:
        _print_result(title, result, as_json)
        failed += 0 if result.valid else 1
    if not as_json:
        print(f"Checked {len(checks)} documents; {failed} failed.")
    return 1 if failed else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ohis",
        description="Validate OHIS 0.1.0 robot profiles, motions and conformance reports.",
    )
    parser.add_argument("--version", action="version", version="OHIS reference validator 0.1.0")
    subparsers = parser.add_subparsers(dest="command", required=True)

    profile = subparsers.add_parser("validate-profile", help="validate an OHIS robot profile")
    profile.add_argument("path", type=Path)
    profile.add_argument("--json", action="store_true", dest="as_json")

    motion = subparsers.add_parser("validate-motion", help="validate an OHIS motion")
    motion.add_argument("path", type=Path)
    motion.add_argument("--profile", type=Path, help="robot profile used for robot-motion checks")
    motion.add_argument("--json", action="store_true", dest="as_json")

    report = subparsers.add_parser("validate-report", help="validate an OHIS conformance report")
    report.add_argument("path", type=Path)
    report.add_argument("--json", action="store_true", dest="as_json")

    examples = subparsers.add_parser("validate-examples", help="validate all bundled examples")
    examples.add_argument("--json", action="store_true", dest="as_json")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "validate-examples":
        return _validate_examples(args.as_json)
    if args.command == "validate-profile":
        result = validate_profile_file(args.path)
        _print_result(f"profile {args.path}", result, args.as_json)
        return 0 if result.valid else 1
    if args.command == "validate-motion":
        result = validate_motion_file(args.path, profile_path=args.profile)
        _print_result(f"motion {args.path}", result, args.as_json)
        return 0 if result.valid else 1
    if args.command == "validate-report":
        result = validate_report_file(args.path)
        _print_result(f"report {args.path}", result, args.as_json)
        return 0 if result.valid else 1
    raise AssertionError(f"unhandled command: {args.command}")


if __name__ == "__main__":
    sys.exit(main())
