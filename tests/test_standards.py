import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

from curriculum import WORLDS, grade1, grade2, grade3, kindergarten
from curriculum.reading_collection import TEXTS
from standards.validate_ccss_ela_k3 import (
    _supplemental_lessons,
    _validate_supplemental_skills,
    validate,
)


ROOT = Path(__file__).resolve().parents[1]
ARTIFACT = ROOT / "standards" / "ccss_ela_k3.json"
VALIDATOR = ROOT / "standards" / "validate_ccss_ela_k3.py"
LEGACY_MODULES = {
    "K": ("kindergarten.py", kindergarten),
    "1": ("grade1.py", grade1),
    "2": ("grade2.py", grade2),
    "3": ("grade3.py", grade3),
}
SUPPLEMENTAL_GRADES = {
    "supplemental_k1.json": {"K", "1"},
    "supplemental_grade23.json": {"2", "3"},
}


class StandardsArtifactTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(ARTIFACT.read_text(encoding="utf-8"))

    def test_artifact_has_expected_scope_and_counts(self):
        self.assertEqual(self.data["schema_version"], "1.0")
        standards = self.data["standards"]
        counts = {grade: sum(item["grade"] == grade for item in standards)
                  for grade in ("K", "1", "2", "3")}
        self.assertEqual(counts, {"K": 64, "1": 72, "2": 63, "3": 70})
        self.assertEqual(len(standards), 269)
        self.assertEqual(len({item["id"] for item in standards}), 269)

    def test_validator_accepts_artifact(self):
        result = subprocess.run(
            [sys.executable, str(VALIDATOR)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Validated 269 standards", result.stdout)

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
        supplemental = {
            (filename, lesson["title"], lesson["grade"])
            for filename, lesson in _supplemental_lessons()
        }
        for item in self.data["standards"]:
            coverage = item["coverage"]
            for evidence in coverage["evidence"]:
                reference = evidence["source"]
                prefix, lesson_title = reference.rsplit(":", 1)
                filename = prefix.rsplit("/", 1)[-1]
                grade = item["grade"]
                if filename.endswith(".py"):
                    expected_filename, module = LEGACY_MODULES[grade]
                    self.assertEqual(filename, expected_filename)
                    self.assertIn(lesson_title, {lesson[0] for lesson in module.LESSONS})
                else:
                    self.assertIn(
                        (filename, lesson_title, grade),
                        supplemental,
                    )
                self.assertIn(evidence["evidence_type"], ("lesson", "observation", "assessment"))
                self.assertIn(
                    evidence["educator_review"],
                    ("pending", "approved", "rejected"),
                )
                self.assertTrue(evidence["evidence_dimensions"])

    def test_coverage_flags_match_approved_evidence(self):
        dimensions = (
            "direct_instruction",
            "guided_practice",
            "independent_demonstration",
            "assessment_evidence",
        )
        for item in self.data["standards"]:
            coverage = item["coverage"]
            approved = {
                dimension
                for evidence in coverage["evidence"]
                if evidence["educator_review"] == "approved"
                for dimension in evidence["evidence_dimensions"]
            }
            for dimension in dimensions:
                self.assertEqual(coverage[dimension], dimension in approved)
            if approved:
                expected_status = (
                    "complete" if len(approved) == len(dimensions) else "partial"
                )
            elif any(e["educator_review"] == "pending"
                     for e in coverage["evidence"]):
                expected_status = "unreviewed"
            else:
                expected_status = "missing"
            self.assertEqual(coverage["status"], expected_status)

    def test_corrected_standard_inventory_and_descriptions(self):
        standards = {item["id"]: item for item in self.data["standards"]}
        self.assertNotIn("W.2.4", standards)
        self.assertIn("RF.3.3d", standards)
        self.assertIn("L.2.4e", standards)

        expected_fragments = {
            "L.2.4b": "known prefix",
            "L.2.4c": "known root",
            "L.2.4d": "compound",
            "L.2.4e": "glossaries",
            "L.2.2d": "Generalize learned spelling patterns",
            "L.2.2e": "Consult reference materials",
            "L.3.2c": "commas and quotation marks",
            "L.K.5b": "opposites",
            "SL.2.1c": "clarification and further explanation",
            "SL.3.1a": "Prepare for discussions",
            "SL.3.1b": "Follow agreed-upon rules",
            "SL.3.1c": "check understanding",
            "SL.3.1d": "Explain own ideas",
        }
        for standard_id, fragment in expected_fragments.items():
            with self.subTest(standard_id=standard_id):
                self.assertIn(fragment.casefold(),
                              standards[standard_id]["description"].casefold())
        self.assertIn("category", standards["L.1.5b"]["description"].casefold())
        self.assertNotIn("category", standards["L.K.5b"]["description"].casefold())

        prefix_evidence = standards["L.2.4b"]["coverage"]["evidence"]
        self.assertTrue(any(
            evidence["source"] == "curriculum/grade2.py:Prefixes and suffixes"
            for evidence in prefix_evidence
        ))
        self.assertFalse(standards["L.2.4c"]["coverage"]["evidence"])

        irregular_words = standards["RF.3.3d"]["coverage"]["evidence"]
        self.assertTrue(any(
            evidence["source"] == "curriculum/grade3.py:High-frequency and irregular words"
            for evidence in irregular_words
        ))

        discussion_source = (
            "curriculum/supplemental_grade23.json:Ask and Explain in Discussion"
        )
        for standard_id, fragment in (
                ("SL.3.1c", "four scored choices ask how to clarify"),
                ("SL.3.1d", "four scored choices select explanations")):
            row = standards[standard_id]
            matching = [
                evidence for evidence in row["coverage"]["evidence"]
                if evidence["source"] == discussion_source
                and evidence["evidence_type"] == "assessment"
            ]
            self.assertTrue(matching)
            self.assertIn(fragment, matching[0]["description"].casefold())

    def test_every_supplemental_lesson_has_explicit_candidate_evidence(self):
        for filename, lesson in _supplemental_lessons():
            source = f"curriculum/{filename}:{lesson['title']}"
            row = next(item for item in self.data["standards"]
                       if item["id"] == lesson["skill"])
            matching = [
                evidence for evidence in row["coverage"]["evidence"]
                if evidence["source"] == source
            ]
            with self.subTest(source=source):
                self.assertTrue(matching)
                self.assertTrue(any(
                    evidence["evidence_type"] == "assessment"
                    and "Scored app items:" in evidence["description"]
                    for evidence in matching
                ))
                if lesson.get("adult_observation"):
                    self.assertTrue(any(
                        evidence["evidence_type"] == "observation"
                        and "unrecorded adult-practice" in evidence["description"]
                        and "stores no observation result" in evidence["description"]
                        and evidence["evidence_dimensions"] == ["guided_practice"]
                        for evidence in matching
                    ))
                if lesson["title"] == "Find Story Details":
                    grade_two_lesson = next(
                        lesson
                        for world in WORLDS if world.grade == "2"
                        for lesson in world.lessons
                        if lesson.title == "Find Story Details"
                    )
                    self.assertEqual(len(lesson["questions"]), 11)
                    self.assertEqual(len(grade_two_lesson.questions), 11)
                    self.assertTrue(all(
                        question.kind == "choice"
                        for question in grade_two_lesson.questions
                    ))
                    assessment = next(
                        evidence for evidence in matching
                        if evidence["evidence_type"] == "assessment"
                    )
                    self.assertIn("11 scored choices", assessment["description"])

    def test_rl_2_2_uses_literary_text_evidence(self):
        row = next(item for item in self.data["standards"]
                   if item["id"] == "RL.2.2")
        evidence = row["coverage"]["evidence"]
        self.assertTrue(evidence)
        self.assertEqual(
            evidence[0]["source"],
            "curriculum/grade2.py:Read a small story",
        )
        self.assertIn("What lesson does the ending support?", evidence[0]["description"])
        kite = next(text for text in TEXTS if text.id == "G2-kite")
        self.assertEqual(kite.kind, "literary")
        self.assertTrue(any(
            question.skill == "RL.2.2"
            and question.prompt == "What lesson does the ending support?"
            for question in kite.questions
        ))

    def test_supplemental_lesson_skills_are_same_grade_standard_ids(self):
        standard_grades = {
            item["id"]: item["grade"] for item in self.data["standards"]
        }
        supplemental = _supplemental_lessons()
        self.assertTrue(supplemental)
        for filename, lesson in supplemental:
            grade = lesson["grade"]
            self.assertIn(grade, SUPPLEMENTAL_GRADES[filename])
            self.assertEqual(standard_grades.get(lesson["skill"]), grade)
        _validate_supplemental_skills(standard_grades, supplemental)

    def test_supplemental_skill_validation_rejects_missing_standard(self):
        supplemental = _supplemental_lessons()
        filename, lesson = supplemental[0]
        invalid_lesson = dict(lesson, skill=f"RF.{lesson['grade']}.999")
        standard_grades = {
            item["id"]: item["grade"] for item in self.data["standards"]
        }
        with self.assertRaisesRegex(ValueError, "Invalid supplemental skill reference"):
            _validate_supplemental_skills(
                standard_grades,
                [(filename, invalid_lesson)],
            )

    def test_validator_accepts_supplemental_evidence_for_matching_file_and_grade(self):
        filename, lesson = next(
            (filename, lesson)
            for filename, lesson in _supplemental_lessons()
            if lesson["title"] == "Tell About a Topic"
        )
        data = copy.deepcopy(self.data)
        row = next(item for item in data["standards"]
                   if item["id"] == lesson["skill"])
        row["coverage"]["evidence"].append({
            "source": f"curriculum/{filename}:{lesson['title']}",
            "evidence_type": "lesson",
            "description": "Supplemental lesson evidence pending review.",
            "evidence_dimensions": ["assessment_evidence"],
            "educator_review": "pending",
        })
        self._sync_coverage_from_approvals(row)
        validate(data)

    def test_validator_rejects_supplemental_evidence_from_wrong_grade(self):
        filename, lesson = next(
            (filename, lesson)
            for filename, lesson in _supplemental_lessons()
            if lesson["grade"] == "K"
        )
        data = copy.deepcopy(self.data)
        row = next(item for item in data["standards"]
                   if item["id"] == "RF.1.3a")
        row["coverage"]["evidence"].append({
            "source": f"curriculum/{filename}:{lesson['title']}",
            "evidence_type": "lesson",
            "description": "Wrong-grade supplemental reference.",
            "evidence_dimensions": ["assessment_evidence"],
            "educator_review": "pending",
        })
        self._sync_coverage_from_approvals(row)
        with self.assertRaisesRegex(ValueError, "Unknown lesson evidence"):
            validate(data)

    def test_validator_rejects_supplemental_evidence_from_wrong_file(self):
        filename, lesson = next(
            (filename, lesson)
            for filename, lesson in _supplemental_lessons()
            if lesson["grade"] == "K"
        )
        other_file = (
            "supplemental_grade23.json"
            if filename == "supplemental_k1.json"
            else "supplemental_k1.json"
        )
        data = copy.deepcopy(self.data)
        row = next(item for item in data["standards"]
                   if item["id"] == lesson["skill"])
        row["coverage"]["evidence"].append({
            "source": f"curriculum/{other_file}:{lesson['title']}",
            "evidence_type": "lesson",
            "description": "Wrong-file supplemental reference.",
            "evidence_dimensions": ["assessment_evidence"],
            "educator_review": "pending",
        })
        self._sync_coverage_from_approvals(row)
        with self.assertRaisesRegex(ValueError, "Unknown lesson evidence"):
            validate(data)

    def test_validator_rejects_coverage_flag_not_backed_by_approval(self):
        data = copy.deepcopy(self.data)
        row = next(item for item in data["standards"]
                   if item["coverage"]["evidence"])
        dimensions = (
            "direct_instruction",
            "guided_practice",
            "independent_demonstration",
            "assessment_evidence",
        )
        approved = {
            dimension
            for evidence in row["coverage"]["evidence"]
            if evidence["educator_review"] == "approved"
            for dimension in evidence["evidence_dimensions"]
        }
        dimension = next((name for name in dimensions if name not in approved),
                         dimensions[0])
        row["coverage"][dimension] = dimension not in approved
        with self.assertRaisesRegex(ValueError, "Coverage must match approved evidence"):
            validate(data)

    def test_validator_rejects_empty_or_nonstring_evidence_source_and_description(self):
        cases = (
            ("source", ""),
            ("source", None),
            ("description", ""),
            ("description", None),
        )
        for field, invalid_value in cases:
            with self.subTest(field=field, value=invalid_value):
                data = copy.deepcopy(self.data)
                row = next(item for item in data["standards"]
                           if item["coverage"]["evidence"])
                row["coverage"]["evidence"][0][field] = invalid_value
                with self.assertRaisesRegex(
                        ValueError, f"Evidence {field} must be a non-empty string"):
                    validate(data)

    def test_educator_approval_only_confirms_listed_dimensions(self):
        data = copy.deepcopy(self.data)
        row = next(item for item in data["standards"] if item["coverage"]["evidence"])
        evidence = next(
            (item for item in row["coverage"]["evidence"]
             if item["educator_review"] != "approved"),
            row["coverage"]["evidence"][0],
        )
        evidence["educator_review"] = "approved"
        approved = {
            dimension
            for item in row["coverage"]["evidence"]
            if item["educator_review"] == "approved"
            for dimension in item["evidence_dimensions"]
        }
        dimensions = (
                "direct_instruction", "guided_practice",
                "independent_demonstration", "assessment_evidence")
        for dimension in dimensions:
            row["coverage"][dimension] = dimension in approved
        row["coverage"]["status"] = (
            "complete" if len(approved) == len(dimensions) else "partial"
        )
        validate(data)

    def test_approval_does_not_claim_unassessed_production_or_oral_dimensions(self):
        for standard_id in ("W.K.2", "SL.3.1c", "RF.K.2e", "RF.1.2b"):
            with self.subTest(standard_id=standard_id):
                data = copy.deepcopy(self.data)
                row = next(item for item in data["standards"]
                           if item["id"] == standard_id)
                self.assertTrue(row["coverage"]["evidence"])
                for evidence in row["coverage"]["evidence"]:
                    evidence["educator_review"] = "approved"
                self._sync_coverage_from_approvals(row)
                validate(data)
                self.assertTrue(row["coverage"]["direct_instruction"])
                self.assertTrue(row["coverage"]["guided_practice"])
                self.assertFalse(row["coverage"]["independent_demonstration"])
                self.assertFalse(row["coverage"]["assessment_evidence"])

    @staticmethod
    def _sync_coverage_from_approvals(row):
        dimensions = (
            "direct_instruction",
            "guided_practice",
            "independent_demonstration",
            "assessment_evidence",
        )
        approved = {
            dimension
            for evidence in row["coverage"]["evidence"]
            if evidence["educator_review"] == "approved"
            for dimension in evidence["evidence_dimensions"]
        }
        for dimension in dimensions:
            row["coverage"][dimension] = dimension in approved
        if approved:
            row["coverage"]["status"] = (
                "complete" if len(approved) == len(dimensions) else "partial"
            )
        elif any(e["educator_review"] == "pending"
                 for e in row["coverage"]["evidence"]):
            row["coverage"]["status"] = "unreviewed"
        else:
            row["coverage"]["status"] = "missing"


if __name__ == "__main__":
    unittest.main()
