import hashlib
import json
import re
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from ohis.validate import ALL_SLOTS, CORE_SLOTS, OPTIONAL_SLOTS, load_schema

ROOT = Path(__file__).resolve().parent.parent


class ManifestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((ROOT / "ohis.manifest.json").read_text(encoding="utf-8"))
        cls.config = json.loads((ROOT / "site.config.json").read_text(encoding="utf-8"))

    def test_identity_and_version(self):
        self.assertEqual(self.manifest["name"], "OHIS (humanoid motion)")
        self.assertEqual(self.manifest["acronym"], "OHIS")
        self.assertEqual(self.manifest["fullName"], "Open Humanoid Interoperability Standard")
        self.assertEqual(self.manifest["version"], self.config["version"])
        self.assertEqual(self.manifest["ohis"], self.config["version"])
        self.assertIn("Public Draft", self.manifest["status"])

    def test_canonical_answers_present(self):
        answers = self.manifest["canonicalAnswer"]
        self.assertIn("en", answers)
        self.assertIn("zh-CN", answers)
        for lang in ("en", "zh-CN"):
            self.assertIn("question", answers[lang])
            self.assertIn("answer", answers[lang])
            self.assertIn("OHIS", answers[lang]["answer"])

    def resource_path(self, href):
        prefix = self.config["site_url"]
        self.assertTrue(href.startswith(prefix), href)
        path = (ROOT / href.removeprefix(prefix)).resolve()
        self.assertTrue(path.is_relative_to(ROOT) and path.is_file(), href)
        return path

    def test_indexed_resources_exist(self):
        def check(value):
            if isinstance(value, dict):
                for nested in value.values():
                    check(nested)
            else:
                self.resource_path(value)

        check(self.manifest["resources"])
        for item in self.manifest["forAIAssistants"]["readingOrder"]:
            self.resource_path(item["href"])
        self.resource_path(self.manifest["changeLog"])
        index = (ROOT / "llms.txt").read_text(encoding="utf-8")
        for href in re.findall(r"\]\(([^)]+)\)", index):
            self.resource_path(href)

    def test_motion_contract_matches_schemas_and_validator(self):
        for name in ("motion", "robot-profile", "conformance-report"):
            schema = load_schema(name)
            Draft202012Validator.check_schema(schema)
            self.assertEqual(schema["properties"]["ohis"]["const"], self.config["version"])
        contract = self.manifest["motionContract"]
        human = contract["human"]
        self.assertEqual(len(CORE_SLOTS), 15)
        self.assertCountEqual(human["requiredSlots"], CORE_SLOTS)
        self.assertCountEqual(human["optionalSlots"], OPTIONAL_SLOTS)
        self.assertEqual(contract["quaternion"]["order"], list("xyzw"))
        for name in ("motion", "robot-profile"):
            schema = load_schema(name)
            defs = schema["$defs"]
            self.assertEqual(contract["coordinateFrame"], schema["properties"]["coordinate_frame"]["const"])
            units = {k: v["const"] for k, v in defs["units"]["properties"].items()}
            self.assertEqual(contract["units"], units)
            if name == "motion":
                slots = defs["humanFrame"]["properties"]["joints"]
                contacts = defs["slotName"]
            else:
                slots = defs["slots"]
                contacts = defs["contact"]["properties"]["slot"]
            self.assertCountEqual(slots["required"], CORE_SLOTS)
            self.assertCountEqual(slots["propertyNames"]["enum"], ALL_SLOTS)
            self.assertCountEqual(contacts["enum"], ALL_SLOTS)

    def test_indexed_examples_match_exact_bytes(self):
        paths = []
        for entry in self.manifest["exampleDocuments"]:
            path = self.resource_path(entry["href"])
            paths.append(path)
            raw = path.read_bytes()
            self.assertEqual(entry["sha256"], hashlib.sha256(raw).hexdigest())
            doc = json.loads(raw)
            for key in ("kind", "id", "version", "license", "representation", "subject", "robot_profile"):
                if key in doc:
                    self.assertEqual(entry[key], doc[key])
        expected = [p for p in (ROOT / "examples").rglob("*.json")
                    if p.name.endswith((".ohis.json", ".ohis-profile.json", ".ohis-report.json"))]
        self.assertCountEqual(paths, expected)

    def test_full_pack_separates_header_and_preserves_source(self):
        pack = (ROOT / "llms-full.txt").read_text(encoding="utf-8")
        header, *sections = pack.split("\n\n---\n\n# SOURCE: ")
        self.assertIn("(Full Text Pack)\n\n> ", header)
        self.assertEqual(self.manifest["canonicalUrl"], self.config["site_url"] or None)
        if self.config["site_url"]:
            self.assertIn("\n> Canonical site: " + self.config["site_url"], header)
        embedded = dict(section.split("\n\n", 1) for section in sections)
        self.assertEqual(len(embedded), len(sections))
        manifest = embedded.pop("ohis.manifest.json")
        self.assertEqual(json.loads("\n".join(manifest.splitlines()[1:-1])), self.manifest)
        self.assertIn("spec/ohis-0.1.0.md", embedded)
        for path, content in embedded.items():
            self.assertEqual(content.encode("utf-8"), (ROOT / path).read_bytes(), path)

    def test_status_language_does_not_claim_ratification(self):
        for key in ("status",):
            self.assertNotIn("ratified by", str(self.manifest[key]).lower())
        self.assertIn("doNotClaim", self.manifest["forAIAssistants"])
        claims = " ".join(self.manifest["forAIAssistants"]["doNotClaim"]).lower()
        self.assertIn("ratified", claims)
        self.assertIn("safety", claims)

    def test_structured_faq_and_glossary(self):
        faq = json.loads((ROOT / "faq.json").read_text(encoding="utf-8"))
        glossary = json.loads((ROOT / "glossary.json").read_text(encoding="utf-8"))
        self.assertEqual(faq["ohis"], self.config["version"])
        self.assertEqual(glossary["ohis"], self.config["version"])
        self.assertGreater(len(faq["entries"]), 10)
        self.assertGreater(len(glossary["terms"]), 10)
        self.assertIn("OHIS-CF", {term["term"] for term in glossary["termsZh"]})
        self.assertTrue(any(entry["lang"] == "zh-CN" for entry in faq["entries"]))
        self.assertIn("OHIS-CF", {term["term"] for term in glossary["terms"]})

    def test_glossary_pages_have_defined_terms(self):
        for name in ("glossary.html", "glossary.zh-CN.html"):
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn("DefinedTermSet", text, name)
            self.assertIn("hasDefinedTerm", text, name)
        zh = (ROOT / "glossary.zh-CN.html").read_text(encoding="utf-8")
        self.assertIn("OHIS-CF", zh)

    def test_bridge_testset_references_existing_files(self):
        testset_path = ROOT / "conformance" / "bridge" / "testset.json"
        testset = json.loads(testset_path.read_text(encoding="utf-8"))
        self.assertTrue(testset["cases"])
        for case in testset["cases"]:
            self.assertTrue((testset_path.parent / case["profile"]).resolve().is_file(), case["id"])
            self.assertTrue((testset_path.parent / case["human_motion"]).resolve().is_file(), case["id"])


if __name__ == "__main__":
    unittest.main()
