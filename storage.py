"""Local JSON save file; a failed write never replaces the previous save."""
import json
import os
from datetime import datetime
from pathlib import Path
import tempfile

from curriculum import WORLDS
from learning import Evidence, LearnerProfile, SkillEvidence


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
        if not isinstance(data, dict) or type(data.get("version")) is not int or data["version"] not in (1, 2, 3):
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
        placement = data["placement"] if data["version"] == 3 else {}
        worlds = {world.grade: world for world in WORLDS}
        if not isinstance(placement, dict) or any(
                grade not in worlds or type(index) is not int or
                not 0 <= index < len(worlds[grade].lessons)
                for grade, index in placement.items()):
            raise ValueError("Invalid placement suggestion")
        return LearnerProfile(parsed, stars, name, grade, history, placement)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise ValueError(f"Could not load progress from {path}: {exc}") from exc


def save_profile(profile: LearnerProfile, path: Path | None = None) -> None:
    path = path or default_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"version": 3, "evidence": {k: vars(v) for k, v in profile.evidence.items()},
            "stars": profile.stars, "name": profile.name, "grade": profile.grade,
            "history": [vars(item) for item in profile.history],
            "placement": profile.placement}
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
