import json
import unittest
from pathlib import Path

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

    def test_recommended_paths_exist(self):
        for relative in (
            "spec/ohis-0.1.0.md",
            "spec/ohis-0.1.0.zh-CN.md",
            "schemas/robot-profile.schema.json",
            "schemas/motion.schema.json",
            "examples/robots/toy12/toy12.ohis-profile.json",
            "conformance/bridge/testset.json",
            "llms.txt",
            "llms-full.txt",
            "faq.json",
            "glossary.json",
            "CITATION.cff",
        ):
            self.assertTrue((ROOT / relative).is_file(), relative)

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
