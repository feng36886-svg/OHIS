import unittest
from pathlib import Path

from ohis.validate import load_json, validate_motion, validate_profile, validate_report

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.report = {
            "ohis": "0.1.0",
            "kind": "conformanceReport",
            "id": "org.example.bridge.check",
            "subject": {"type": "bridge", "id": "example", "version": "1.0.0"},
            "level": "bridge-conformant",
            "result": "pass",
            "timestamp": "2026-12-16T00:00:00Z",
            "tests": [{"name": "toy12_tpose", "status": "pass"}],
            "scope": "Toy 12 v1.0.1, toy12_tpose only",
            "implementation": {"name": "Example bridge"},
        }

    def test_bridge_requires_both_scope_and_metadata(self):
        self.assertTrue(validate_report(self.report).valid)
        for field, empty in (("scope", " "), ("implementation", {}), ("implementation", {"notes": " "})):
            for variant in (empty, None):
                with self.subTest(field=field, variant=variant):
                    report = self.report.copy()
                    if variant is None:
                        del report[field]
                    else:
                        report[field] = variant
                    result = validate_report(report)
                    self.assertEqual([issue["path"] for issue in result.issues], ["$." + field])

    def test_a_valid_report_can_record_failure(self):
        self.report["tests"][0]["status"] = "fail"
        self.assertFalse(validate_report(self.report).valid)
        self.report["result"] = "fail"
        self.assertTrue(validate_report(self.report).valid)

    def test_dates_require_calendar_day_and_times_require_offset(self):
        profile = load_json(EXAMPLES / "robots/toy12/toy12.ohis-profile.json")
        for day in ("20261216", "2026-02-29", "2026-W01-2"):
            profile["created"] = day
            self.assertFalse(validate_profile(profile, check_source=False).valid)
        motion = load_json(EXAMPLES / "motions/human_tpose.ohis.json")
        for timestamp, valid in (
            ("2026-12-16", False),
            ("2026-12-16T10:00:00", False),
            ("2026-12-16T10:00:00+08:60", False),
            ("2026-02-29T12:00:00Z", False),
            ("2026-12-16T08:00:00.12+08:00", True),
            ("2026-12-16t00:00:00z", True),
        ):
            with self.subTest(timestamp=timestamp):
                self.report["timestamp"] = motion["created"] = timestamp
                self.assertEqual(validate_report(self.report).valid, valid)
                self.assertEqual(validate_motion(motion).valid, valid)
