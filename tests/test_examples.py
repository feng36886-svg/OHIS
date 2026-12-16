import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"
PROFILE_PATH = EXAMPLES / "robots" / "toy12" / "toy12.ohis-profile.json"
URDF_PATH = EXAMPLES / "robots" / "toy12" / "toy12.urdf"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class ExampleIntegrityTests(unittest.TestCase):
    def test_examples_use_lf_line_endings(self):
        paths = [URDF_PATH, PROFILE_PATH]
        paths += sorted((EXAMPLES / "motions").glob("*.ohis.json"))
        paths += sorted((EXAMPLES / "reports").glob("*.ohis-report.json"))
        for path in paths:
            self.assertNotIn(
                b"\r\n",
                path.read_bytes(),
                f"{path.name}: normalize to LF before computing or verifying hashes",
            )

    def test_profile_source_hash(self):
        profile = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
        self.assertEqual(profile["source"]["sha256"], sha256(URDF_PATH))

    def test_robot_motion_profile_binding(self):
        expected = sha256(PROFILE_PATH)
        for path in (EXAMPLES / "motions").glob("*.ohis.json"):
            motion = json.loads(path.read_text(encoding="utf-8"))
            if motion["representation"] == "robot":
                self.assertEqual(motion["robot_profile"]["sha256"], expected, path.name)

    def test_report_subject_hashes(self):
        examples_by_id = {}
        for path in list((EXAMPLES / "motions").glob("*.ohis.json")) + [PROFILE_PATH]:
            data = json.loads(path.read_text(encoding="utf-8"))
            examples_by_id[data["id"]] = path
        for path in (EXAMPLES / "reports").glob("*.ohis-report.json"):
            report = json.loads(path.read_text(encoding="utf-8"))
            subject = report["subject"]
            if subject["type"] == "bridge":
                continue
            target = examples_by_id.get(subject["id"])
            self.assertIsNotNone(target, f"{path.name}: no example with id {subject['id']}")
            self.assertEqual(subject["sha256"], sha256(target), path.name)


if __name__ == "__main__":
    unittest.main()
