"""Validate the generated CCSS ELA K-3 standards gap matrix."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from curriculum import WORLDS


ARTIFACT = ROOT / "standards" / "ccss_ela_k3.json"
ALLOWED_GRADES = {"K", "1", "2", "3"}
ALLOWED_STRANDS = {
    "Reading Literature",
    "Reading Informational Text",
    "Reading Foundational Skills",
    "Writing",
    "Speaking and Listening",
    "Language",
}
ALLOWED_STATUSES = {"missing", "unreviewed", "partial", "complete"}
DIMENSIONS = (
    "direct_instruction",
    "guided_practice",
    "independent_demonstration",
    "assessment_evidence",
)


def validate(data=None):
    if data is None:
        data = json.loads(ARTIFACT.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Artifact must be a JSON object")
    if data.get("schema_version") != "1.0":
        raise ValueError("Unsupported standards schema_version")
    if not isinstance(data.get("standards"), list) or not data["standards"]:
        raise ValueError("standards must be a non-empty list")

    worlds = {world.grade: world for world in WORLDS}
    lessons_by_grade = {
        grade: {lesson.title: lesson for lesson in world.lessons}
        for grade, world in worlds.items()
    }
    ids = set()
    grade_counts = {grade: 0 for grade in ALLOWED_GRADES}

    for item in data["standards"]:
        if not isinstance(item, dict):
            raise ValueError("Each standard must be an object")
        required = {"id", "grade", "strand", "description", "coverage"}
        if set(item) != required:
            raise ValueError(f"Invalid standard fields: {item.get('id', '<missing>')}")
        standard_id = item["id"]
        grade = item["grade"]
        if not isinstance(standard_id, str) or not re.fullmatch(
                r"(RL|RI|RF|W|SL|L)\.(K|1|2|3)\.[0-9]+[a-z]*",
                standard_id):
            raise ValueError(f"Invalid standard ID: {standard_id}")
        if standard_id in ids:
            raise ValueError(f"Duplicate standard ID: {standard_id}")
        ids.add(standard_id)
        if grade not in ALLOWED_GRADES:
            raise ValueError(f"Invalid grade for {standard_id}: {grade}")
        if standard_id.split(".")[1] != grade:
            raise ValueError(f"Standard ID grade mismatch: {standard_id}")
        if item["strand"] not in ALLOWED_STRANDS:
            raise ValueError(f"Invalid strand for {standard_id}: {item['strand']}")
        if not isinstance(item["description"], str) or not item["description"].strip():
            raise ValueError(f"Missing description for {standard_id}")

        coverage = item["coverage"]
        coverage_fields = {
            "status", "direct_instruction", "guided_practice",
            "independent_demonstration", "assessment_evidence",
            "evidence", "gap",
        }
        if not isinstance(coverage, dict) or set(coverage) != coverage_fields:
            raise ValueError(f"Invalid coverage fields: {standard_id}")
        if coverage["status"] not in ALLOWED_STATUSES:
            raise ValueError(f"Invalid coverage status: {standard_id}")
        for field in (
                "direct_instruction", "guided_practice",
                "independent_demonstration", "assessment_evidence"):
            if type(coverage[field]) is not bool:
                raise ValueError(f"{field} must be boolean: {standard_id}")
        if not isinstance(coverage["evidence"], list):
            raise ValueError(f"Invalid evidence list: {standard_id}")
        for evidence in coverage["evidence"]:
            if not isinstance(evidence, dict) or set(evidence) != {
                    "source", "evidence_type", "description",
                    "evidence_dimensions", "educator_review"}:
                raise ValueError(f"Invalid evidence entry: {standard_id}")
            if evidence["evidence_type"] not in ("lesson", "observation", "assessment"):
                raise ValueError(f"Invalid evidence type: {standard_id}")
            if evidence["educator_review"] not in ("pending", "approved", "rejected"):
                raise ValueError(f"Invalid educator review: {standard_id}")
            dimensions = evidence["evidence_dimensions"]
            if (not isinstance(dimensions, list) or not dimensions
                    or any(not isinstance(dimension, str) for dimension in dimensions)
                    or len(dimensions) != len(set(dimensions))
                    or any(dimension not in DIMENSIONS for dimension in dimensions)):
                raise ValueError(f"Invalid evidence dimensions: {standard_id}")
        if not isinstance(coverage["gap"], str) or not coverage["gap"].strip():
            raise ValueError(f"Missing gap for {standard_id}")

        approved_dimensions = {
            dimension
            for evidence in coverage["evidence"]
            if evidence["educator_review"] == "approved"
            for dimension in evidence["evidence_dimensions"]
        }
        expected_flags = {
            dimension: dimension in approved_dimensions
            for dimension in DIMENSIONS
        }
        for dimension, expected in expected_flags.items():
            if coverage[dimension] != expected:
                raise ValueError(f"Coverage must match approved evidence: {standard_id} ({dimension})")

        pending_review = any(
            evidence["educator_review"] == "pending"
            for evidence in coverage["evidence"]
        )
        if approved_dimensions:
            expected_status = (
                "complete" if all(expected_flags.values()) else "partial"
            )
        elif pending_review:
            expected_status = "unreviewed"
        else:
            expected_status = "missing"
        if coverage["status"] != expected_status:
            raise ValueError(f"Inconsistent coverage status: {standard_id}")

        for evidence in coverage["evidence"]:
            reference = evidence["source"]
            match = re.fullmatch(r"curriculum/(kindergarten|grade1|grade2|grade3)\.py:(.+)", reference)
            if not match:
                raise ValueError(f"Invalid evidence reference: {reference}")
            lesson_title = match.group(2)
            if lesson_title not in lessons_by_grade[grade]:
                raise ValueError(f"Unknown lesson evidence: {reference}")

        grade_counts[grade] += 1

    expected = {"K": 64, "1": 72, "2": 63, "3": 69}
    if grade_counts != expected:
        raise ValueError(f"Unexpected standards counts: {grade_counts}")

    return len(ids), grade_counts


if __name__ == "__main__":
    try:
        count, counts = validate()
    except (json.JSONDecodeError, KeyError, ValueError, OSError) as exc:
        print(f"Standards validation failed: {exc}")
        raise SystemExit(1)
    print(f"Validated {count} standards: {counts}")
