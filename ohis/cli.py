"""Command-line entry point for the OHIS reference validator."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from .validate import (
    ValidationResult,
    validate_motion,
    validate_motion_file,
    validate_profile,
    validate_profile_file,
    validate_report,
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


def _check_examples(examples: Path) -> dict[Path, ValidationResult]:
    checks: dict[Path, ValidationResult] = {}
    index: dict[tuple[str, str, str], Path | None] = {}
    digests: dict[Path, str] = {}

    # Process dependencies first. Only discovered files can satisfy a reference.
    for target, pattern in (
        ("robot-profile", "robots/**/*.ohis-profile.json"),
        ("motion", "motions/**/*.ohis.json"),
        ("conformance-report", "reports/**/*.ohis-report.json"),
    ):
        for path in sorted(examples.glob(pattern)):
            try:
                raw = path.read_bytes()
                data = json.loads(raw.decode("utf-8"))
                if not isinstance(data, dict):
                    raise ValueError("top-level JSON value must be an object")
                if target == "robot-profile":
                    result = validate_profile(data, base_dir=path.parent)
                elif target == "motion":
                    ref = data.get("robot_profile")
                    profile = None
                    if isinstance(ref, dict) and all(isinstance(ref.get(k), str) for k in ("id", "version")):
                        profile = index.get(("robotProfile", ref["id"], ref["version"]))
                    result = validate_motion(data, profile_path=profile)
                else:
                    result = validate_report(data)
                    if result.valid and data["subject"]["type"] != "bridge":
                        subject = data["subject"]
                        source = index.get((subject["type"], subject["id"], subject["version"]))
                        if source is None:
                            result.add_issue("$.subject", "no unique example matches subject type, id and version")
                        elif subject.get("sha256") != digests[source]:
                            result.add_issue("$.subject.sha256", "SHA-256 does not match the example file")
            except (OSError, ValueError, RecursionError) as exc:
                result = ValidationResult(target)
                result.add_issue("$", f"could not validate example: {exc}")
            checks[path] = result
            if not result.valid:
                continue

            key = (data["kind"], data["id"], data.get("version", ""))
            if key in index:
                message = f"duplicate example identity {key!r}"
                first = index[key]
                if first is not None:
                    checks[first].add_issue("$.id", message)
                result.add_issue("$.id", message)
                index[key] = None
            else:
                index[key] = path
                digests[path] = hashlib.sha256(raw).hexdigest()
    return checks


def _validate_examples(as_json: bool) -> int:
    checks = _check_examples(REPO_ROOT / "examples")
    failed = sum(not result.valid for result in checks.values())
    valid = bool(checks) and failed == 0
    if as_json:
        documents = [
            {"path": path.relative_to(REPO_ROOT).as_posix(), **result.as_dict()}
            for path, result in checks.items()
        ]
        print(json.dumps({"valid": valid, "documents": documents, "failed": failed}, indent=2))
    else:
        for path, result in checks.items():
            _print_result(path.relative_to(REPO_ROOT).as_posix(), result, False)
        print(f"Checked {len(checks)} documents; {failed} failed." if checks else "No example documents found.")
    return 0 if valid else 1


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
