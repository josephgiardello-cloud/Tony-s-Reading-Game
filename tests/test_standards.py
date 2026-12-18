import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from curriculum import WORLDS
from standards.validate_ccss_ela_k3 import validate


ROOT = Path(__file__).resolve().parents[1]
ARTIFACT = ROOT / "standards" / "ccss_ela_k3.json"
VALIDATOR = ROOT / "standards" / "validate_ccss_ela_k3.py"


class StandardsArtifactTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(ARTIFACT.read_text(encoding="utf-8"))

    def test_artifact_has_expected_scope_and_counts(self):
        self.assertEqual(self.data["schema_version"], "1.0")
        standards = self.data["standards"]
        counts = {grade: sum(item["grade"] == grade for item in standards)
                  for grade in ("K", "1", "2", "3")}
        self.assertEqual(counts, {"K": 64, "1": 72, "2": 63, "3": 69})
        self.assertEqual(len(standards), 268)
        self.assertEqual(len({item["id"] for item in standards}), 268)

    def test_validator_accepts_artifact(self):
        result = subprocess.run(
            [sys.executable, str(VALIDATOR)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Validated 268 standards", result.stdout)

    def test_every_grade_has_all_strands_represented(self):
        required = {
            "Reading Literature",
            "Reading Informational Text",
            "Reading Foundational Skills",
            "Writing",
            "Speaking and Listening",
            "Language",
        }
        for grade in ("K", "1", "2", "3"):
            strands = {item["strand"] for item in self.data["standards"]
                       if item["grade"] == grade}
            self.assertEqual(strands, required)

    def test_evidence_references_real_lesson_titles(self):
        worlds = {world.grade: world for world in WORLDS}
        for item in self.data["standards"]:
            coverage = item["coverage"]
            for evidence in coverage["evidence"]:
                reference = evidence["source"]
                prefix, lesson_title = reference.rsplit(":", 1)
                filename = prefix.rsplit("/", 1)[-1]
                grade = item["grade"]
                expected_filename = {
                    "K": "kindergarten.py",
                    "1": "grade1.py",
                    "2": "grade2.py",
                    "3": "grade3.py",
                }[grade]
                self.assertEqual(filename, expected_filename)
                lessons = worlds[grade].lessons
                lesson = next((lesson for lesson in lessons
                               if lesson.title == lesson_title), None)
                self.assertIsNotNone(lesson)
                self.assertIn(evidence["evidence_type"], ("lesson", "observation", "assessment"))
                self.assertIn(evidence["educator_review"], ("pending", "approved", "rejected"))
                self.assertTrue(evidence["evidence_dimensions"])

    def test_pending_evidence_does_not_claim_coverage(self):
        dimensions = (
            "direct_instruction",
            "guided_practice",
            "independent_demonstration",
            "assessment_evidence",
        )
        for item in self.data["standards"]:
            coverage = item["coverage"]
            if any(evidence["educator_review"] == "pending"
                   for evidence in coverage["evidence"]):
                self.assertEqual(coverage["status"], "unreviewed")
                self.assertTrue(all(not coverage[dimension] for dimension in dimensions))

    def test_validator_rejects_unreviewed_coverage_claim(self):
        data = copy.deepcopy(self.data)
        row = next(item for item in data["standards"] if item["coverage"]["evidence"])
        row["coverage"]["direct_instruction"] = True
        with self.assertRaisesRegex(ValueError, "approved evidence"):
            validate(data)

    def test_educator_approval_only_confirms_listed_dimensions(self):
        data = copy.deepcopy(self.data)
        row = next(item for item in data["standards"] if item["coverage"]["evidence"])
        evidence = row["coverage"]["evidence"][0]
        evidence["educator_review"] = "approved"
        dimensions = set(evidence["evidence_dimensions"])
        for dimension in (
                "direct_instruction", "guided_practice",
                "independent_demonstration", "assessment_evidence"):
            row["coverage"][dimension] = dimension in dimensions
        row["coverage"]["status"] = (
            "complete" if len(dimensions) == 4 else "partial"
        )
        validate(data)


if __name__ == "__main__":
    unittest.main()
