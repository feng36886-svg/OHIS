import hashlib
import json
import unittest
from pathlib import Path

from ohis.validate import validate_motion_file, validate_report

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"
PROFILE_PATH = EXAMPLES / "robots" / "toy12" / "toy12.ohis-profile.json"
URDF_PATH = EXAMPLES / "robots" / "toy12" / "toy12.urdf"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class ExampleIntegrityTests(unittest.TestCase):
    def test_examples_use_lf_line_endings(self):
        paths = sorted(EXAMPLES.rglob("*.urdf")) + sorted(EXAMPLES.rglob("*.json"))
        for path in paths:
            self.assertNotIn(
                b"\r",
                path.read_bytes(),
                f"{path.name}: normalize to LF before computing or verifying hashes",
            )

    def test_profile_source_hash(self):
        profile = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
        self.assertEqual(profile["source"]["sha256"], sha256(URDF_PATH))

    def test_robot_motion_profile_binding(self):
        profiles = {}
        for path in (EXAMPLES / "robots").rglob("*.ohis-profile.json"):
            profile = json.loads(path.read_text(encoding="utf-8"))
            key = (profile["id"], profile["version"])
            self.assertNotIn(key, profiles)
            profiles[key] = sha256(path)
        for path in (EXAMPLES / "motions").rglob("*.ohis.json"):
            motion = json.loads(path.read_text(encoding="utf-8"))
            if motion["representation"] == "robot":
                ref = motion["robot_profile"]
                key = (ref["id"], ref["version"])
                self.assertIn(key, profiles, path.name)
                self.assertEqual(profiles[key], ref["sha256"], path.name)

    def test_toy_trajectory_sampling_and_left_arm_walkthrough(self):
        # Properties of this standalone teaching sample, not general conformance rules.
        motion = json.loads((EXAMPLES / "motions/toy12_demo.ohis.json").read_bytes())
        profile = json.loads(PROFILE_PATH.read_bytes())
        order = profile["joint_order"]
        self.assertEqual(profile["slots"]["leftUpperArm"]["joints"], ["left_shoulder_lift"])
        self.assertEqual(order[2], "left_shoulder_lift")
        limits = {j["name"]: j["limits"] for j in profile["joints"]}
        for a, b in zip(motion["frames"], motion["frames"][1:]):
            dt = b["t"] - a["t"]
            self.assertAlmostEqual(dt, 1 / motion["fps"])
            for name, x, y in zip(order, a["joint_values"], b["joint_values"], strict=True):
                self.assertLessEqual(abs(y - x) / dt, limits[name]["velocity"], name)

    def test_report_subject_bindings(self):
        targets = {}
        paths = list((EXAMPLES / "robots").rglob("*.ohis-profile.json"))
        paths += list((EXAMPLES / "motions").rglob("*.ohis.json"))
        for path in paths:
            data = json.loads(path.read_text(encoding="utf-8"))
            key = (data["kind"], data["id"], data["version"])
            self.assertNotIn(key, targets, path.name)
            targets[key] = path

        covered = set()
        for path in (EXAMPLES / "reports").rglob("*.ohis-report.json"):
            with self.subTest(report=path.name):
                report = json.loads(path.read_text(encoding="utf-8"))
                result = validate_report(report)
                self.assertTrue(result.valid, result.issues)
                subject = report["subject"]
                if subject["type"] == "bridge":
                    continue
                key = (subject["type"], subject["id"], subject["version"])
                self.assertIn(key, targets)
                self.assertEqual(subject["sha256"], sha256(targets[key]))
                covered.add(targets[key])

        # Appendix B lists reports for these examples.
        for path in (
            PROFILE_PATH,
            EXAMPLES / "motions" / "human_tpose.ohis.json",
            EXAMPLES / "motions" / "toy12_demo.ohis.json",
        ):
            self.assertIn(path, covered)

    def test_bridge_case_inputs(self):
        path = ROOT / "conformance" / "bridge" / "testset.json"
        testset = json.loads(path.read_text(encoding="utf-8"))
        cases = {case["id"]: case for case in testset["cases"]}
        self.assertEqual(len(cases), len(testset["cases"]), "duplicate bridge case ID")
        for case_id, filename, count in (
            ("toy12_tpose", "human_tpose.ohis.json", 1),
            ("toy12_arms", "human_arms.ohis.json", 3),
        ):
            with self.subTest(case=case_id):
                case = cases[case_id]
                self.assertTrue(case["required_checks"])
                self.assertEqual((path.parent / case["profile"]).resolve(), PROFILE_PATH)
                motion_path = (path.parent / case["human_motion"]).resolve()
                self.assertEqual(motion_path, EXAMPLES / "motions" / filename)
                result = validate_motion_file(motion_path)
                self.assertTrue(result.valid, result.issues)
                motion = json.loads(motion_path.read_text(encoding="utf-8"))
                self.assertEqual(motion["representation"], "human")
                self.assertEqual(len(motion["frames"]), count)


if __name__ == "__main__":
    unittest.main()
