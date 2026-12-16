import copy
import json
import unittest
from pathlib import Path

from ohis.validate import (
    CORE_SLOTS,
    OPTIONAL_SLOTS,
    load_json,
    validate_motion,
    validate_motion_file,
    validate_profile,
    validate_profile_file,
    validate_report,
)

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"
PROFILE_PATH = EXAMPLES / "robots" / "toy12" / "toy12.ohis-profile.json"
HUMAN_PATH = EXAMPLES / "motions" / "human_tpose.ohis.json"
ROBOT_PATH = EXAMPLES / "motions" / "toy12_demo.ohis.json"
REPORT_PATH = EXAMPLES / "reports" / "toy12_profile-valid.ohis-report.json"


class ValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profile = load_json(PROFILE_PATH)
        cls.human = load_json(HUMAN_PATH)
        cls.robot = load_json(ROBOT_PATH)
        cls.report = load_json(REPORT_PATH)

    def test_examples_are_valid(self):
        self.assertTrue(validate_profile_file(PROFILE_PATH).valid)
        self.assertTrue(validate_motion_file(HUMAN_PATH).valid)
        self.assertTrue(validate_motion_file(ROBOT_PATH, profile_path=PROFILE_PATH).valid)
        self.assertTrue(validate_report(self.report).valid)

    def test_profile_core_slot_required(self):
        profile = copy.deepcopy(self.profile)
        del profile["slots"]["leftFoot"]
        result = validate_profile(profile, base_dir=PROFILE_PATH.parent)
        self.assertFalse(result.valid)

    def test_profile_dof_mismatch(self):
        profile = copy.deepcopy(self.profile)
        profile["dof"] = 99
        result = validate_profile(profile, base_dir=PROFILE_PATH.parent)
        self.assertFalse(result.valid)
        self.assertTrue(any("dof" in i["message"] for i in result.issues))

    def test_profile_unknown_mapping_joint(self):
        profile = copy.deepcopy(self.profile)
        profile["slots"]["spine"]["joints"] = ["not_a_joint"]
        result = validate_profile(profile, base_dir=PROFILE_PATH.parent)
        self.assertFalse(result.valid)

    def test_profile_hash_mismatch(self):
        profile = copy.deepcopy(self.profile)
        profile["source"]["sha256"] = "0" * 64
        result = validate_profile(profile, base_dir=PROFILE_PATH.parent)
        self.assertFalse(result.valid)
        self.assertTrue(any("SHA-256" in i["message"] for i in result.issues))

    def test_profile_axis_must_be_unit(self):
        profile = copy.deepcopy(self.profile)
        profile["joints"][0]["axis"] = [0.0, 0.0, 2.0]
        result = validate_profile(profile, base_dir=PROFILE_PATH.parent)
        self.assertFalse(result.valid)

    def test_human_missing_core_slot(self):
        motion = copy.deepcopy(self.human)
        del motion["frames"][0]["joints"]["hips"]
        result = validate_motion(motion)
        self.assertFalse(result.valid)

    def test_human_non_unit_quaternion(self):
        motion = copy.deepcopy(self.human)
        motion["frames"][0]["joints"]["head"]["rotation"] = [0.0, 0.0, 0.0, 2.0]
        result = validate_motion(motion)
        self.assertFalse(result.valid)
        self.assertTrue(any("unit length" in i["message"] for i in result.issues))

    def test_human_optional_slot_set_must_be_constant(self):
        motion = copy.deepcopy(self.human)
        motion["frames"].append(copy.deepcopy(motion["frames"][0]))
        motion["frames"][1]["t"] = 1.0
        motion["frames"][1]["joints"]["neck"] = {
            "position": [0.0, 0.0, 1.5],
            "rotation": [0.0, 0.0, 0.0, 1.0],
        }
        result = validate_motion(motion)
        self.assertFalse(result.valid)
        self.assertTrue(any("optional slots" in i["message"] for i in result.issues))

    def test_times_must_increase(self):
        motion = copy.deepcopy(self.human)
        motion["frames"].append(copy.deepcopy(motion["frames"][0]))
        motion["frames"][1]["t"] = 0.0
        result = validate_motion(motion)
        self.assertFalse(result.valid)
        self.assertTrue(any("strictly increasing" in i["message"] for i in result.issues))

    def test_robot_joint_count_mismatch(self):
        motion = copy.deepcopy(self.robot)
        motion["frames"][0]["joint_values"].pop()
        result = validate_motion(motion, profile=self.profile)
        self.assertFalse(result.valid)

    def test_robot_motion_without_profile_is_not_valid(self):
        result = validate_motion(copy.deepcopy(self.robot))
        self.assertFalse(result.valid)
        self.assertTrue(any("robot profile not supplied" in i["message"] for i in result.issues))

    def test_non_mapping_profile_does_not_crash(self):
        result = validate_motion(copy.deepcopy(self.robot), profile=[])
        self.assertFalse(result.valid)
        self.assertTrue(any("profile must be" in i["message"] for i in result.issues))

    def test_remote_profile_source_is_not_verified(self):
        profile = copy.deepcopy(self.profile)
        profile["source"]["uri"] = "https://example.com/toy12.urdf"
        result = validate_profile(profile, base_dir=PROFILE_PATH.parent)
        self.assertFalse(result.valid)
        self.assertTrue(any("remote source" in i["message"] for i in result.issues))

    def test_robot_out_of_limits_requires_diagnostic(self):
        motion = copy.deepcopy(self.robot)
        motion["frames"][0]["joint_values"][0] = 9.0
        result = validate_motion(motion, profile=self.profile)
        self.assertFalse(result.valid)
        motion["diagnostics"] = [
            {
                "severity": "warning",
                "code": "LIMIT_CLAMPED",
                "message": "test clamp",
                "effect": "clamped",
                "frame": 0,
                "joint": "torso_yaw",
            }
        ]
        self.assertTrue(validate_motion(motion, profile=self.profile).valid)
        motion["diagnostics"][0]["severity"] = "info"
        self.assertFalse(validate_motion(motion, profile=self.profile).valid)
        motion["diagnostics"][0]["severity"] = "warning"
        motion["diagnostics"][0]["frame"] = 1
        self.assertFalse(validate_motion(motion, profile=self.profile).valid)

    def test_robot_profile_binding_mismatch(self):
        motion = copy.deepcopy(self.robot)
        motion["robot_profile"]["id"] = "org.example.other"
        result = validate_motion(motion, profile=self.profile)
        self.assertFalse(result.valid)

    def test_root_mapping_only_for_hips(self):
        profile = copy.deepcopy(self.profile)
        profile["slots"]["hips"] = {"mode": "root"}
        self.assertTrue(validate_profile(profile, base_dir=PROFILE_PATH.parent).valid)
        profile["slots"]["head"] = {"mode": "root"}
        self.assertFalse(validate_profile(profile, base_dir=PROFILE_PATH.parent).valid)

    def test_robot_contact_names_must_be_declared(self):
        motion = copy.deepcopy(self.robot)
        motion["frames"][0]["contacts"]["left_foot"] = 1.0
        motion["frames"][0]["contacts"]["unknown_contact"] = 0.0
        result = validate_motion(motion, profile=self.profile)
        self.assertFalse(result.valid)
        self.assertTrue(any("contact" in i["message"] for i in result.issues))

    def test_report_level_subject_mismatch(self):
        report = copy.deepcopy(self.report)
        report["subject"]["type"] = "motion"
        result = validate_report(report)
        self.assertFalse(result.valid)

    def test_invalid_report_timestamp(self):
        report = copy.deepcopy(self.report)
        report["timestamp"] = "not-a-date"
        result = validate_report(report)
        self.assertFalse(result.valid)
        self.assertTrue(any("date-time" in i["message"] for i in result.issues))

    def test_trivial_bridge_report_needs_scope_and_implementation(self):
        report = {
            "ohis": "0.1.0",
            "kind": "conformanceReport",
            "id": "org.example.trivial",
            "subject": {"type": "bridge", "id": "example", "version": "1.0.0"},
            "level": "bridge-conformant",
            "result": "pass",
            "timestamp": "2026-12-16T00:00:00Z",
            "tests": [{"name": "foo", "status": "pass"}],
        }
        self.assertFalse(validate_report(report).valid)


if __name__ == "__main__":
    unittest.main()
