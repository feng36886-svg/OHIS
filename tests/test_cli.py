import hashlib
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from ohis import cli

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"
TOY = EXAMPLES / "robots" / "toy12"
HUMAN = EXAMPLES / "motions" / "human_tpose.ohis.json"
REPORT = EXAMPLES / "reports" / "human_tpose_motion-valid.ohis-report.json"


class ExampleCommandTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def put(self, name, data):
        path = self.root / "examples" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        raw = data if isinstance(data, bytes) else json.dumps(data).encode()
        path.write_bytes(raw)
        return hashlib.sha256(raw).hexdigest()

    def check_examples(self, failed):
        output = io.StringIO()
        with patch.object(cli, "REPO_ROOT", self.root), redirect_stdout(output):
            status = cli.main(["validate-examples", "--json"])
        summary = json.loads(output.getvalue())
        self.assertEqual(status, int(failed > 0), summary)
        self.assertEqual(summary["valid"], failed == 0)
        self.assertEqual(summary["failed"], failed, summary)
        self.assertEqual(sum(not doc["valid"] for doc in summary["documents"]), failed)
        for doc in summary["documents"]:
            self.assertEqual(set(doc), {"path", "target", "valid", "issues", "warnings"})
        return {doc["path"]: doc for doc in summary["documents"]}

    def test_resolves_multiple_profiles_by_id_and_version(self):
        profile = json.loads((TOY / "toy12.ohis-profile.json").read_bytes())
        motion = json.loads((EXAMPLES / "motions" / "toy12_demo.ohis.json").read_bytes())
        for n, (name, version) in enumerate((("r", "1.0.0"), ("r", "2.0.0"), ("s", "2.0.0"))):
            folder = f"robots/vendor/{n}"
            self.put(f"{folder}/toy12.urdf", (TOY / "toy12.urdf").read_bytes())
            profile.update(id=name, version=version)
            digest = self.put(f"{folder}/robot.ohis-profile.json", profile)
            motion["id"] = f"motion{n}"
            motion["robot_profile"].update(id=name, version=version, sha256=digest)
            self.put(f"motions/{n}.ohis.json", motion)
        self.assertEqual(len(self.check_examples(0)), 6)
        self.put("robots/vendor/2/copy.ohis-profile.json", profile)
        docs = self.check_examples(3)
        self.assertFalse(docs["examples/motions/2.ohis.json"]["valid"])

    def test_reports_must_identify_the_exact_subject(self):
        self.put("motions/human.ohis.json", HUMAN.read_bytes())
        report = json.loads(REPORT.read_bytes())
        self.put("reports/ok.ohis-report.json", report)
        for key, value in (("id", "other"), ("version", "2.0.0"), ("sha256", "0" * 64)):
            subject = {**report["subject"], key: value}
            self.put(f"reports/{key}.ohis-report.json", {**report, "id": key, "subject": subject})
        wrong_kind = {**report["subject"], "type": "robotProfile"}
        self.put("reports/type.ohis-report.json", {
            **report, "id": "type", "level": "profile-valid", "subject": wrong_kind,
        })
        docs = self.check_examples(4)
        self.assertTrue(docs["examples/reports/ok.ohis-report.json"]["valid"])
        self.put("motions/duplicate.ohis.json", HUMAN.read_bytes())
        docs = self.check_examples(7)
        self.assertIn("duplicate", docs["examples/motions/human.ohis.json"]["issues"][0]["message"])

    def test_bridge_has_no_subject_file_but_report_ids_must_be_unique(self):
        report = json.loads(REPORT.read_bytes())
        report.update(
            id="bridge.check", level="bridge-conformant", scope="toy12_tpose",
            subject={"type": "bridge", "id": "example", "version": "1.0.0"},
            implementation={"name": "example"}, result="fail",
            tests=[{"name": "toy12_tpose", "status": "fail"}],
        )
        self.put("reports/bridge.ohis-report.json", report)
        self.assertEqual(len(self.check_examples(0)), 1)
        self.put("reports/copy.ohis-report.json", report)
        self.check_examples(2)

    def test_malformed_examples_do_not_abort_the_batch(self):
        self.put("robots/bad.ohis-profile.json", b"{")
        self.put("motions/array.ohis.json", [])
        self.put("motions/bad.ohis.json", {"robot_profile": {"id": [], "version": {}}})
        self.put("reports/bad.ohis-report.json", b"\xff")
        self.put("motions/human.ohis.json", HUMAN.read_bytes())
        docs = self.check_examples(4)
        self.assertTrue(docs["examples/motions/human.ohis.json"]["valid"])
