"""Local JSON save file; a failed write never replaces the previous save."""
import json
import os
import re
from datetime import datetime
from pathlib import Path
import tempfile

from curriculum import WORLDS
from learning import Evidence, FluencyObservation, LearnerProfile, SkillEvidence


def default_path() -> Path:
    base = Path(os.environ.get("LOCALAPPDATA", Path.home() / ".local" / "share"))
    return base / "TonysReadingAdventure" / "progress.json"


def load_profile(path: Path | None = None) -> LearnerProfile:
    path = path or default_path()
    if not path.exists():
        return LearnerProfile()
    try:
        with path.open(encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, dict) or type(data.get("version")) is not int or data["version"] not in (1, 2, 3, 4, 5, 6, 7, 8):
            raise ValueError("Unsupported save format")
        evidence, stars = data["evidence"], data["stars"]
        if not isinstance(evidence, dict) or not isinstance(stars, dict):
            raise ValueError("Invalid progress data")
        fields = ("correct", "incorrect", "aided_correct", "aided_incorrect")
        parsed = {}
        for skill, values in evidence.items():
            if not isinstance(skill, str) or not isinstance(values, dict) or set(values) != set(fields):
                raise ValueError("Invalid evidence")
            if any(type(values[k]) is not int or values[k] < 0 for k in fields):
                raise ValueError("Invalid evidence counts")
            parsed[skill] = SkillEvidence(**values)
        if any(not isinstance(k, str) or type(v) is not int or not 0 <= v <= 5
               for k, v in stars.items()):
            raise ValueError("Invalid stars")
        if data["version"] == 1:
            return LearnerProfile(parsed, stars)
        name, grade, history_data = data["name"], data["grade"], data["history"]
        if not isinstance(name, str) or not name.strip() or len(name) > 24:
            raise ValueError("Invalid learner name")
        if grade not in ("K", "1", "2", "3") or not isinstance(history_data, list):
            raise ValueError("Invalid learner grade or history")
        history = []
        for item in history_data:
            if not isinstance(item, dict) or set(item) != {"skill", "correct", "aided", "timestamp", "activity"}:
                raise ValueError("Invalid evidence event")
            if (not isinstance(item["skill"], str) or not item["skill"] or
                    type(item["correct"]) is not bool or type(item["aided"]) is not bool or
                    not isinstance(item["activity"], str) or not item["activity"] or
                    not isinstance(item["timestamp"], str)):
                raise ValueError("Invalid evidence event fields")
            timestamp = datetime.fromisoformat(item["timestamp"])
            if timestamp.utcoffset() is None:
                raise ValueError("Evidence timestamp must include a timezone")
            history.append(Evidence(**item))
        placement = data["placement"] if data["version"] >= 3 else {}
        worlds = {world.grade: world for world in WORLDS}
        if not isinstance(placement, dict) or any(
                grade not in worlds or type(index) is not int or
                not 0 <= index < len(worlds[grade].lessons)
                for grade, index in placement.items()):
            raise ValueError("Invalid placement suggestion")
        item_maps = []
        for field in ("completed_items", "retry_items"):
            raw = data[field] if data["version"] >= 4 else {}
            if not isinstance(raw, dict):
                raise ValueError(f"Invalid {field}")
            result = {}
            for lesson_id, items in raw.items():
                if (not isinstance(lesson_id, str) or not lesson_id or
                        not isinstance(items, list) or
                        any(not isinstance(item, str) or
                            re.fullmatch(r"[0-9a-f]{64}", item) is None for item in items) or
                        len(items) != len(set(items))):
                    raise ValueError(f"Invalid {field} entries")
                if items:
                    result[lesson_id] = set(items)
            item_maps.append(result)
        completed_items, retry_items = item_maps
        if any(items & completed_items.get(lesson_id, set())
               for lesson_id, items in retry_items.items()):
            raise ValueError("Completed items cannot also require retry")
        active_lessons = data.get("active_lessons", {}) if data["version"] >= 4 else {}
        if not isinstance(active_lessons, dict) or any(
                grade not in worlds or type(index) is not int or
                not 0 <= index < len(worlds[grade].lessons)
                for grade, index in active_lessons.items()):
            raise ValueError("Invalid active lesson")
        fluency_observations = []
        if data["version"] >= 5:
            raw_observations = data.get("fluency_observations", [])
            if not isinstance(raw_observations, list):
                raise ValueError("Invalid fluency observations")
            fields = ("grade", "lesson_title", "passage", "words_read",
                      "correct_words", "rereading", "expression",
                      "self_corrections", "timestamp")
            for item in raw_observations:
                if not isinstance(item, dict) or not set(fields) <= set(item):
                    raise ValueError("Invalid fluency observation")
                if (item["grade"] not in worlds or
                        not isinstance(item["lesson_title"], str) or
                        not isinstance(item["passage"], str) or
                        type(item["words_read"]) is not int or item["words_read"] < 1 or item["words_read"] > 1000 or
                        type(item["correct_words"]) is not int or
                        not 0 <= item["correct_words"] <= item["words_read"] or
                        type(item["rereading"]) is not bool or
                        type(item["expression"]) is not bool or
                        type(item["self_corrections"]) is not int or item["self_corrections"] < 0 or
                        not isinstance(item["timestamp"], str)):
                    raise ValueError("Invalid fluency observation fields")
                timestamp = datetime.fromisoformat(item["timestamp"])
                if timestamp.utcoffset() is None:
                    raise ValueError("Fluency timestamp must include a timezone")
                observation_fields = dict(item)
                for field in ("reading_time_seconds", "substitutions", "omissions", "insertions"):
                    if field not in observation_fields:
                        observation_fields[field] = 0
                    if type(observation_fields[field]) is not int or observation_fields[field] < 0:
                        raise ValueError(f"Invalid fluency {field}")
                if "reading_number" not in observation_fields:
                    observation_fields["reading_number"] = 1
                if (type(observation_fields["reading_number"]) is not int or
                        observation_fields["reading_number"] < 1):
                    raise ValueError("Invalid reading number")
                fluency_observations.append(FluencyObservation(**observation_fields))
        misconceptions = data.get("misconceptions", {}) if data["version"] >= 6 else {}
        if not isinstance(misconceptions, dict) or any(
                not isinstance(label, str) or not label or
                type(count) is not int or count < 1
                for label, count in misconceptions.items()):
            raise ValueError("Invalid misconceptions")
        diagnostic_results = data.get("diagnostic_results", {}) if data["version"] >= 7 else {}
        if not isinstance(diagnostic_results, dict) or any(
                not isinstance(skill, str) or not skill or type(result) is not bool
                for skill, result in diagnostic_results.items()):
            raise ValueError("Invalid diagnostic results")
        return LearnerProfile(parsed, stars, name, grade, history, placement,
                              completed_items, retry_items, active_lessons,
                              fluency_observations, misconceptions, diagnostic_results)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise ValueError(f"Could not load progress from {path}: {exc}") from exc


def save_profile(profile: LearnerProfile, path: Path | None = None) -> None:
    path = path or default_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"version": 8, "evidence": {k: vars(v) for k, v in profile.evidence.items()},
            "stars": profile.stars, "name": profile.name, "grade": profile.grade,
            "history": [vars(item) for item in profile.history],
            "placement": profile.placement,
            "completed_items": {k: sorted(v) for k, v in profile.completed_items.items() if v},
            "retry_items": {k: sorted(v) for k, v in profile.retry_items.items() if v},
            "active_lessons": profile.active_lessons,
            "fluency_observations": [vars(item) for item in profile.fluency_observations],
            "misconceptions": profile.misconceptions,
            "diagnostic_results": profile.diagnostic_results}
    temp_name = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent,
                                         delete=False, suffix=".tmp") as file:
            temp_name = file.name
            json.dump(data, file, indent=2)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temp_name, path)
    finally:
        if temp_name is not None and os.path.exists(temp_name):
            os.unlink(temp_name)
