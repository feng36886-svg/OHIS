"""Regression tests for profile bindings, source agreement and numeric edge cases."""

import hashlib
import json
import math
import unittest
from pathlib import Path
from unittest.mock import patch

from ohis.frames import quat_normalize, validate_unit_quaternion
from ohis.validate import load_json, validate_motion, validate_motion_file, validate_profile

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"
PROFILE = EXAMPLES / "robots" / "toy12" / "toy12.ohis-profile.json"
ROBOT = EXAMPLES / "motions" / "toy12_demo.ohis.json"


class ProfileBindingTests(unittest.TestCase):
    def setUp(self):
        self.profile = load_json(PROFILE)
        self.motion = load_json(ROBOT)

    def test_remote_source_paths_do_not_trigger_filesystem_access(self):
        for uri in ("https://example.invalid/robot", r"\\example.invalid\share\robot", "//host/path"):
            with self.subTest(uri=uri), patch.object(Path, "is_file", side_effect=AssertionError):
                self.profile["source"]["uri"] = uri
                result = validate_profile(self.profile)
                self.assertEqual(result.issues[0]["path"], "$.source.uri")

    def test_cannot_substitute_looser_limits_for_hashed_profile(self):
        self.profile["joints"][0]["limits"]["upper"] = 10.0
        self.motion["frames"][0]["joint_values"][0] = 9.0
        result = validate_motion(self.motion, profile=self.profile, profile_path=PROFILE)
        self.assertTrue(any(issue["path"] == "$.profile" for issue in result.issues))

    def test_profile_bytes_read_once_and_source_never_opened(self):
        raw = PROFILE.read_bytes()
        with patch.object(Path, "read_bytes", autospec=True, return_value=raw) as read:
            with patch("ohis.validate._resolve_local_source") as resolve:
                result = validate_motion_file(ROBOT, profile_path=PROFILE)
        self.assertTrue(result.valid, result.issues)
        read.assert_called_once_with(PROFILE)
        resolve.assert_not_called()

    def test_profile_hash_covers_exact_file_bytes(self):
        raw = PROFILE.read_bytes() + b" "
        with patch.object(Path, "read_bytes", return_value=raw):
            result = validate_motion(self.motion, profile_path=PROFILE)
        self.assertTrue(any(issue["path"] == "$.robot_profile.sha256" for issue in result.issues))

    def test_invalid_profiles_rejected_before_using_joint_data(self):
        for key, value in (("joint_order", None), ("joints", []), ("dof", 1), ("contacts", None)):
            with self.subTest(key=key):
                profile = {**self.profile, key: value}
                raw = json.dumps(profile).encode()
                self.motion["robot_profile"]["sha256"] = hashlib.sha256(raw).hexdigest()
                with patch.object(Path, "read_bytes", return_value=raw):
                    result = validate_motion(self.motion, profile_path=PROFILE)
                self.assertTrue(any(i["path"].startswith("$.profile.") for i in result.issues))
                self.assertFalse(validate_motion(self.motion, profile=profile).valid)

    def test_source_agreement_for_optional_limits(self):
        limits = self.profile["joints"][0]["limits"]
        for key in ("effort", "velocity"):
            with self.subTest(key=key):
                limits[key] += 1
                result = validate_profile(self.profile, base_dir=PROFILE.parent)
                self.assertTrue(any(i["path"].endswith(f".limits.{key}") for i in result.issues))
                del limits[key]
                self.assertTrue(validate_profile(self.profile, base_dir=PROFILE.parent).valid)

    def test_malformed_urdf_rejected_with_matching_hash(self):
        raw = PROFILE.with_name("toy12.urdf").read_bytes()
        for original, replacement in (
            (b'upper="1.0"', b'upper="bad"'),
            (b'lower="-1.0"', b'lower="nan"'),
            (b'velocity="2.0"', b'velocity="inf"'),
            (b'effort="100.0"', b''),
            (b'axis xyz="0 0 1"', b'axis xyz="0 0 nan"'),
            (b'axis xyz="0 0 1"', b'axis xyz="0 0 1 0"'),
            (b'<parent link="base_link"/>', b''),
            (b'<child link="torso_link"/>', b''),
            (b'</robot>', b'<joint name="torso_yaw" type="fixed"/></robot>'),
            (b'</robot>', b'<joint name="extra" type="floating"/></robot>'),
        ):
            with self.subTest(original=original, replacement=replacement):
                self.assertIn(original, raw)
                changed = raw.replace(original, replacement, 1)
                self.profile["source"]["sha256"] = hashlib.sha256(changed).hexdigest()
                with patch.object(Path, "read_bytes", return_value=changed):
                    result = validate_profile(self.profile, base_dir=PROFILE.parent)
                self.assertTrue(any("URDF" in i["message"] for i in result.issues), result.issues)


class NumericTests(unittest.TestCase):
    def test_out_of_range_integers_reported_before_float_conversion(self):
        profile = load_json(PROFILE)
        profile["joints"][0]["axis"][0] = 10**400
        result = validate_profile(profile, check_source=False)
        self.assertEqual(result.issues[0]["path"], "$.joints[0].axis[0]")
        motion = load_json(ROBOT)
        motion["frames"][0]["t"] = 10**400
        result = validate_motion(motion, profile_path=PROFILE)
        self.assertEqual(result.issues[0]["path"], "$.frames[0].t")

    def test_quaternion_tolerance_includes_both_boundaries(self):
        motion = load_json(EXAMPLES / "motions" / "human_tpose.ohis.json")
        for norm, expected in ((0.999999, True), (1.000001, True), (0.9999989, False), (1.0000011, False)):
            with self.subTest(norm=norm):
                q = [0, 0, 0, norm]
                motion["frames"][0]["joints"]["head"]["rotation"] = q
                self.assertEqual(validate_unit_quaternion(q), expected)
                self.assertEqual(validate_motion(motion).valid, expected)

    def test_normalization_handles_extremes_and_rejects_non_finite_components(self):
        for scale in (1e-300, 1e308):
            self.assertEqual(quat_normalize([scale] * 4), (0.5,) * 4)
        for value in (math.nan, math.inf, -math.inf, 10**400):
            q = [0, 0, 0, value]
            self.assertFalse(validate_unit_quaternion(q))
            with self.assertRaises(ValueError):
                quat_normalize(q)
