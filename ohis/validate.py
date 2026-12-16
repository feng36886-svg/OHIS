"""Reference validation utilities for OHIS 0.1.0.

The validator intentionally implements only the requirements of OHIS 0.1.0.
It does not check retargeting quality, dynamic feasibility or safety.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

from jsonschema import Draft202012Validator

from .frames import validate_unit_quaternion

CORE_SLOTS = (
    "hips",
    "spine",
    "head",
    "leftUpperArm",
    "leftLowerArm",
    "leftHand",
    "leftUpperLeg",
    "leftLowerLeg",
    "leftFoot",
    "rightUpperArm",
    "rightLowerArm",
    "rightHand",
    "rightUpperLeg",
    "rightLowerLeg",
    "rightFoot",
)

OPTIONAL_SLOTS = (
    "chest",
    "upperChest",
    "neck",
    "leftShoulder",
    "rightShoulder",
    "leftToes",
    "rightToes",
    "leftEye",
    "rightEye",
    "jaw",
)

ALL_SLOTS = CORE_SLOTS + OPTIONAL_SLOTS

SCHEMA_DIR = Path(__file__).resolve().parent.parent / "schemas"

_URDF_TOLERANCE = 1e-6


@dataclass
class ValidationResult:
    target: str
    issues: list[dict[str, str]] = field(default_factory=list)
    warnings: list[dict[str, str]] = field(default_factory=list)

    @property
    def valid(self) -> bool:
        return not self.issues

    def add_issue(self, path: str, message: str) -> None:
        self.issues.append({"path": path, "message": message})

    def add_warning(self, path: str, message: str) -> None:
        self.warnings.append({"path": path, "message": message})

    def as_dict(self) -> dict[str, Any]:
        return {
            "target": self.target,
            "valid": self.valid,
            "issues": self.issues,
            "warnings": self.warnings,
        }


def load_json(path: str | Path) -> Any:
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def load_schema(name: str) -> dict[str, Any]:
    if name not in {"robot-profile", "motion", "conformance-report"}:
        raise ValueError(f"unknown schema: {name}")
    path = SCHEMA_DIR / f"{name}.schema.json"
    return load_json(path)


def _schema_errors(schema_name: str, data: Any) -> list[dict[str, str]]:
    validator = Draft202012Validator(load_schema(schema_name))
    errors: list[dict[str, str]] = []
    for error in validator.iter_errors(data):
        path = "$"
        try:
            path = error.json_path
        except AttributeError:
            if error.absolute_path:
                path = "$." + ".".join(str(part) for part in error.absolute_path)
        errors.append({"path": path, "message": error.message})
    return errors


def _finite_errors(value: Any, path: str = "$") -> list[dict[str, str]]:
    errors: list[dict[str, str]] = []
    if isinstance(value, bool) or value is None or isinstance(value, str):
        return errors
    if isinstance(value, (int, float)):
        try:
            finite = math.isfinite(value)
        except OverflowError:
            errors.append({"path": path, "message": "number exceeds the finite floating-point range"})
            return errors
        if not finite:
            errors.append({"path": path, "message": "number must be finite"})
        return errors
    if isinstance(value, (list, tuple)):
        for index, item in enumerate(value):
            errors.extend(_finite_errors(item, f"{path}[{index}]"))
        return errors
    if isinstance(value, Mapping):
        for key, item in value.items():
            errors.extend(_finite_errors(item, f"{path}.{key}"))
    return errors


def _quat_norm_error(q: Sequence[float]) -> str | None:
    if len(q) != 4:
        return "quaternion must have four components"
    if not validate_unit_quaternion(q):
        return f"quaternion is not unit length (norm={math.hypot(*q)!r})"
    return None


def _iso_date_error(value: Any) -> str | None:
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        return "date must use YYYY-MM-DD"
    try:
        date.fromisoformat(value)
    except ValueError:
        return "invalid calendar date"
    return None


def _iso_datetime_error(value: Any) -> str | None:
    # fromisoformat accepts dates alone and its time grammar varies by Python version.
    if not isinstance(value, str) or not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}[Tt](?:[01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]"
        r"(?:\.[0-9]+)?(?:[Zz]|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])",
        value,
    ) or _iso_date_error(value[:10]):
        return "expected an RFC 3339 date-time with seconds and a UTC offset or Z"
    return None


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _resolve_local_source(uri: str, base_dir: str | Path | None) -> Path | None:
    # Reject network paths before any filesystem call, including Windows UNC forms.
    if uri.replace("\\", "/").startswith("//") or re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]+:", uri):
        return None
    source = Path(uri)
    if not source.is_absolute():
        source = Path(base_dir or ".") / source
    return source


def _urdf_joints(root: ET.Element, links: set[str]) -> dict[str, dict[str, Any]]:
    joints: dict[str, dict[str, Any]] = {}
    for joint in root.findall("joint"):
        name = joint.get("name")
        if not name or name in joints:
            raise ValueError(f"missing or duplicate URDF joint name {name!r}")
        joint_type = joint.get("type")
        if joint_type not in {"fixed", "revolute", "prismatic"}:
            raise ValueError(f"unsupported URDF joint type {joint_type!r} for {name!r}")
        for tag in ("parent", "child", "axis", "limit"):
            if len(joint.findall(tag)) > 1:
                raise ValueError(f"duplicate {tag} for URDF joint {name!r}")
        parent = joint.find("parent")
        child = joint.find("child")
        if parent is None or parent.get("link") not in links:
            raise ValueError(f"missing or unknown parent link for URDF joint {name!r}")
        if child is None or child.get("link") not in links:
            raise ValueError(f"missing or unknown child link for URDF joint {name!r}")
        joints[name] = {
            "type": joint_type,
            "parent": parent.get("link"),
            "child": child.get("link"),
        }
        if joint_type == "fixed":
            continue

        axis = joint.find("axis")
        xyz = axis.get("xyz", "") if axis is not None else "1 0 0"
        vector = [float(v) for v in xyz.split()]
        if len(vector) != 3 or not 0 < math.hypot(*vector) < math.inf:
            raise ValueError(f"invalid axis for URDF joint {name!r}")
        joints[name]["axis"] = vector
        limit = joint.find("limit")
        if limit is None:
            raise ValueError(f"missing limits for URDF joint {name!r}")
        limits = {
            key: float(limit.attrib[key])
            for key in ("lower", "upper", "velocity", "effort")
            if key in limit.attrib
        }
        if not all(math.isfinite(value) for value in limits.values()):
            raise ValueError(f"non-finite limit for URDF joint {name!r}")
        joints[name]["limits"] = limits
    return joints


def _validate_urdf(profile: Mapping[str, Any], source: bytes, result: ValidationResult) -> None:
    try:
        root = ET.fromstring(source)
        if root.tag != "robot":
            raise ValueError("expected a robot root element")
        names = [link.get("name", "") for link in root.findall("link")]
        links = set(names)
        if "" in links or len(links) != len(names):
            raise ValueError("missing or duplicate URDF link name")
        joints = _urdf_joints(root, links)
    except (ET.ParseError, ValueError, LookupError) as exc:
        result.add_issue("$.source", f"URDF could not be parsed: {exc}")
        return

    root_link = profile.get("root_link")
    if root_link not in links:
        result.add_issue("$.root_link", f"root_link {root_link!r} is not a URDF link")

    profile_joints = {joint["name"]: joint for joint in profile["joints"]}
    urdf_actuated = {name for name, joint in joints.items() if joint["type"] != "fixed"}

    for name, specified in profile_joints.items():
        urdf_joint = joints.get(name)
        if urdf_joint is None:
            result.add_issue("$.joints", f"joint {name!r} is absent from the URDF source")
            continue
        if urdf_joint["type"] != specified.get("type"):
            result.add_issue(
                f"$.joints[{name}].type",
                f"type {specified.get('type')!r} differs from URDF type {urdf_joint['type']!r}",
            )
            continue
        if specified.get("parent_link") != urdf_joint["parent"]:
            result.add_issue(
                f"$.joints[{name}].parent_link",
                f"parent {specified.get('parent_link')!r} differs from URDF parent {urdf_joint['parent']!r}",
            )
        if specified.get("child_link") != urdf_joint["child"]:
            result.add_issue(
                f"$.joints[{name}].child_link",
                f"child {specified.get('child_link')!r} differs from URDF child {urdf_joint['child']!r}",
            )
        profile_axis = specified["axis"]
        urdf_axis = urdf_joint["axis"]
        # Compare directions, preserving the existing angular tolerance.
        profile_norm = math.hypot(*profile_axis)
        urdf_norm = math.hypot(*urdf_axis)
        if profile_norm > 0:
            dot = sum((a / profile_norm) * (b / urdf_norm) for a, b in zip(profile_axis, urdf_axis))
            if not math.isfinite(dot) or abs(dot - 1.0) > 1e-5:
                result.add_issue(f"$.joints[{name}].axis", "axis differs from the URDF joint axis")
        for key, value in specified["limits"].items():
            actual = urdf_joint["limits"].get(key)
            if actual is None or abs(value - actual) > _URDF_TOLERANCE:
                result.add_issue(f"$.joints[{name}].limits.{key}", f"{key} limit missing or differs from URDF")

    missing = sorted(urdf_actuated - set(profile_joints))
    if missing:
        result.add_issue(
            "$.joint_order",
            "URDF contains actuated joints not declared in the profile: " + ", ".join(missing),
        )


def validate_profile(
    data: Mapping[str, Any],
    *,
    base_dir: str | Path | None = None,
    check_source: bool = True,
) -> ValidationResult:
    result = ValidationResult(target="robot-profile")
    schema_errors = _schema_errors("robot-profile", data)
    if schema_errors:
        for error in schema_errors:
            result.add_issue(error["path"], error["message"])
        return result

    result.issues.extend(_finite_errors(data))
    if not result.valid:
        return result
    if "created" in data:
        error = _iso_date_error(data["created"])
        if error:
            result.add_issue("$.created", error)

    dof = data.get("dof")
    joint_order = list(data.get("joint_order", []))
    joints = list(data.get("joints", []))
    joint_names = [str(j.get("name")) for j in joints]

    if dof != len(joint_order):
        result.add_issue("$.dof", "dof must equal the length of joint_order")
    if len(joint_names) != len(set(joint_names)):
        result.add_issue("$.joints", "joint names must be unique")
    if set(joint_names) != set(joint_order):
        result.add_issue("$.joint_order", "joint_order must contain exactly the joint names in joints")

    joint_by_name = {str(j.get("name")): j for j in joints}
    for joint in joints:
        name = str(joint.get("name"))
        limits = joint.get("limits", {})
        try:
            lower = float(limits.get("lower"))
            upper = float(limits.get("upper"))
            if lower > upper:
                result.add_issue(f"$.joints[{name}].limits", "lower must be <= upper")
        except (TypeError, ValueError):
            result.add_issue(f"$.joints[{name}].limits", "limits must be numeric")
        axis = joint.get("axis", [])
        if isinstance(axis, Sequence) and len(axis) == 3:
            norm = math.hypot(*axis)
            if not 1.0 - 1e-6 <= norm <= 1.0 + 1e-6:
                result.add_issue(f"$.joints[{name}].axis", f"axis must be a unit vector (norm={norm!r})")

    slots = data.get("slots", {})
    for slot_name, mapping in slots.items():
        mode = mapping.get("mode")
        referenced = mapping.get("joints", [])
        for name in referenced:
            if name not in joint_by_name:
                result.add_issue(f"$.slots.{slot_name}.joints", f"references unknown joint {name!r}")
        if mode == "direct" and len(referenced) != 1:
            result.add_issue(f"$.slots.{slot_name}.joints", "direct mapping requires exactly one joint")
        if mode == "chain" and len(referenced) < 1:
            result.add_issue(f"$.slots.{slot_name}.joints", "chain mapping requires at least one joint")
        if mode == "root" and slot_name != "hips":
            result.add_issue(f"$.slots.{slot_name}.mode", "only the hips slot may use mode root")
        if mapping.get("weight") is not None:
            weight = mapping["weight"]
            if not 0 <= float(weight) <= 1:
                result.add_issue(f"$.slots.{slot_name}.weight", "weight must be within [0, 1]")

    contact_names = [str(contact.get("name")) for contact in data.get("contacts", [])]
    if len(contact_names) != len(set(contact_names)):
        result.add_issue("$.contacts", "contact names must be unique")

    transform = data.get("source", {}).get("source_to_ohis")
    if isinstance(transform, Mapping):
        error = _quat_norm_error(transform.get("rotation_xyzw", []))
        if error:
            result.add_issue("$.source.source_to_ohis.rotation_xyzw", error)

    if not check_source:
        result.add_warning(
            "$.source",
            "source verification skipped by caller; result is schema/semantic-only and is not profile-valid",
        )
        return result

    source = data.get("source", {})
    uri = str(source.get("uri", ""))
    source_path = _resolve_local_source(uri, base_dir)
    if source_path is None:
        result.add_issue(
            "$.source.uri",
            "remote source not fetched; SHA-256 and source agreement cannot be verified",
        )
        return result
    try:
        if not source_path.is_file():
            result.add_issue("$.source.uri", f"source file not found: {source_path}")
            return result
        # Hash exactly the bytes parsed below. Keep streaming opaque MJCF/USD sources.
        urdf = source_path.read_bytes() if source["format"] == "urdf" else None
        actual_hash = hashlib.sha256(urdf).hexdigest() if urdf is not None else _sha256(source_path)
    except (OSError, ValueError) as exc:
        result.add_issue("$.source.uri", f"could not read source: {exc}")
        return result
    if actual_hash != source["sha256"]:
        result.add_issue(
            "$.source.sha256",
            f"source SHA-256 mismatch: declared {source['sha256']}, actual {actual_hash}",
        )
    elif urdf is not None:
        _validate_urdf(data, urdf, result)
    return result


def _diagnostic_overrides(data: Mapping[str, Any], frame_index: int, joint_name: str) -> bool:
    for diagnostic in data.get("diagnostics", []):
        if not isinstance(diagnostic, Mapping):
            continue
        if diagnostic.get("severity") not in {"warning", "error"}:
            continue
        if diagnostic.get("effect") != "clamped":
            continue
        if diagnostic.get("frame") != frame_index:
            continue
        if diagnostic.get("joint") != joint_name:
            continue
        return True
    return False


def validate_motion(
    data: Mapping[str, Any],
    *,
    base_dir: str | Path | None = None,
    profile: Mapping[str, Any] | None = None,
    profile_path: str | Path | None = None,
) -> ValidationResult:
    result = ValidationResult(target="motion")
    schema_errors = _schema_errors("motion", data)
    if schema_errors:
        for error in schema_errors:
            result.add_issue(error["path"], error["message"])
        return result

    result.issues.extend(_finite_errors(data))
    if not result.valid:
        return result
    if "created" in data:
        error = _iso_datetime_error(data["created"])
        if error:
            result.add_issue("$.created", error)
    if profile is not None and not isinstance(profile, Mapping):
        result.add_issue("$.profile", "profile must be a JSON object")
        return result

    frames = data.get("frames", [])
    times: list[float] = []
    for index, frame in enumerate(frames):
        t = frame.get("t")
        try:
            t_value = float(t)
        except (TypeError, ValueError):
            result.add_issue(f"$.frames[{index}].t", "frame time must be numeric")
            continue
        if not math.isfinite(t_value):
            result.add_issue(f"$.frames[{index}].t", "frame time must be finite")
        times.append(t_value)
    if any(b <= a for a, b in zip(times, times[1:])):
        result.add_issue("$.frames", "frame times must be strictly increasing")

    representation = data.get("representation")
    if representation == "human":
        optional_sets: list[frozenset[str]] = []
        for index, frame in enumerate(frames):
            joints = frame.get("joints", {})
            for name, joint in joints.items():
                error = _quat_norm_error(joint.get("rotation", []))
                if error:
                    result.add_issue(f"$.frames[{index}].joints.{name}.rotation", error)
            optional_sets.append(frozenset(name for name in joints if name in OPTIONAL_SLOTS))
        if optional_sets and any(item != optional_sets[0] for item in optional_sets[1:]):
            result.add_issue("$.frames", "the set of optional slots must be constant across frames")
        return result

    if representation != "robot":
        return result

    referenced = data["robot_profile"]
    if profile_path is not None:
        try:
            # Parse the same bytes used for the binding, even when a caller passes both inputs.
            raw_profile = Path(profile_path).read_bytes()
            file_profile = json.loads(raw_profile.decode("utf-8"))
        except (OSError, ValueError, RecursionError) as exc:
            result.add_issue("$.profile", f"could not load profile: {exc}")
            return result
        if not isinstance(file_profile, Mapping):
            result.add_issue("$.profile", "profile must be a JSON object")
            return result
        if profile is not None and profile != file_profile:
            result.add_issue("$.profile", "supplied profile differs from the profile file")
            return result
        profile = file_profile
        if referenced["sha256"] != hashlib.sha256(raw_profile).hexdigest():
            result.add_issue("$.robot_profile.sha256", "profile SHA-256 does not match the profile file")
    elif profile is not None:
        result.add_warning(
            "$.robot_profile.sha256",
            "profile file not supplied; SHA-256 not verified, so this check cannot establish motion-valid",
        )

    if profile is None:
        result.add_issue(
            "$.robot_profile",
            "robot profile not supplied; joint count, order, binding and limits cannot be verified",
        )
    else:
        # Motion checks need coherent joint definitions, not access to the profile's source URI.
        checked = validate_profile(profile, check_source=False)
        if not checked.valid:
            for issue in checked.issues:
                result.add_issue("$.profile" + issue["path"][1:], issue["message"])
            return result
        if referenced["id"] != profile["id"] or referenced["version"] != profile["version"]:
            result.add_issue("$.robot_profile", "profile id/version does not match the supplied profile")

        joint_order = profile["joint_order"]
        joints = {joint["name"]: joint for joint in profile["joints"]}
        contact_names = {contact["name"] for contact in profile["contacts"]}
        for index, frame in enumerate(frames):
            values = frame.get("joint_values", [])
            if len(values) != len(joint_order):
                result.add_issue(
                    f"$.frames[{index}].joint_values",
                    f"expected {len(joint_order)} joint values, got {len(values)}",
                )
            for name, value in zip(joint_order, values):
                limits = joints[name]["limits"]
                lower, upper = limits["lower"], limits["upper"]
                if value < lower - 1e-9 or value > upper + 1e-9:
                    if not _diagnostic_overrides(data, index, name):
                        result.add_issue(
                            f"$.frames[{index}].joint_values",
                            f"joint {name!r} value {value} is outside [{lower}, {upper}] without a diagnostic",
                        )
            for contact_name in frame.get("contacts", {}):
                if contact_name not in contact_names:
                    result.add_issue(
                        f"$.frames[{index}].contacts",
                        f"contact {contact_name!r} is not declared by the robot profile",
                    )

    for index, frame in enumerate(frames):
        root = frame.get("root", {})
        error = _quat_norm_error(root.get("rotation", []))
        if error:
            result.add_issue(f"$.frames[{index}].root.rotation", error)

    return result


def validate_report(data: Mapping[str, Any]) -> ValidationResult:
    result = ValidationResult(target="conformance-report")
    schema_errors = _schema_errors("conformance-report", data)
    if schema_errors:
        for error in schema_errors:
            result.add_issue(error["path"], error["message"])
        return result
    for error in _finite_errors(data):
        result.add_issue(error["path"], error["message"])
    error = _iso_datetime_error(data.get("timestamp"))
    if error:
        result.add_issue("$.timestamp", error)

    level = data.get("level")
    subject_type = data.get("subject", {}).get("type")
    expected = {
        "profile-valid": "robotProfile",
        "motion-valid": "motion",
        "bridge-conformant": "bridge",
    }.get(str(level))
    if expected != subject_type:
        result.add_issue("$.subject.type", f"subject type {subject_type!r} is inconsistent with level {level!r}")
    statuses = [t.get("status") for t in data.get("tests", [])]
    if data.get("result") == "pass" and "fail" in statuses:
        result.add_issue("$.result", "result is pass but a test has status fail")
    if data.get("result") == "fail" and not any(status == "fail" for status in statuses):
        result.add_issue("$.result", "result is fail but no test has status fail")
    if level == "bridge-conformant":
        if not str(data.get("scope", "")).strip():
            result.add_issue("$.scope", "bridge-conformant reports require a non-empty scope")
        if not any(value.strip() for value in data.get("implementation", {}).values()):
            result.add_issue("$.implementation", "bridge-conformant reports require implementation metadata")
    return result


def validate_profile_file(
    path: str | Path, *, check_source: bool = True
) -> ValidationResult:
    profile_path = Path(path)
    try:
        data = load_json(profile_path)
    except Exception as exc:  # noqa: BLE001
        result = ValidationResult(target="robot-profile")
        result.add_issue("$", f"could not load JSON: {exc}")
        return result
    if not isinstance(data, Mapping):
        result = ValidationResult(target="robot-profile")
        result.add_issue("$", "top-level JSON value must be an object")
        return result
    return validate_profile(data, base_dir=profile_path.parent, check_source=check_source)


def validate_motion_file(
    path: str | Path,
    *,
    profile_path: str | Path | None = None,
) -> ValidationResult:
    motion_path = Path(path)
    try:
        data = load_json(motion_path)
    except Exception as exc:  # noqa: BLE001
        result = ValidationResult(target="motion")
        result.add_issue("$", f"could not load JSON: {exc}")
        return result
    if not isinstance(data, Mapping):
        result = ValidationResult(target="motion")
        result.add_issue("$", "top-level JSON value must be an object")
        return result
    return validate_motion(data, base_dir=motion_path.parent, profile_path=profile_path)


def validate_report_file(path: str | Path) -> ValidationResult:
    report_path = Path(path)
    try:
        data = load_json(report_path)
    except Exception as exc:  # noqa: BLE001
        result = ValidationResult(target="conformance-report")
        result.add_issue("$", f"could not load JSON: {exc}")
        return result
    if not isinstance(data, Mapping):
        result = ValidationResult(target="conformance-report")
        result.add_issue("$", "top-level JSON value must be an object")
        return result
    return validate_report(data)
