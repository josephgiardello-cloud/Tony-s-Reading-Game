"""Local JSON save file; a failed write never replaces the previous save."""
import json
import os
from pathlib import Path
import tempfile

from learning import LearnerProfile, SkillEvidence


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
        if not isinstance(data, dict) or data.get("version") != 1:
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
        if any(not isinstance(k, str) or type(v) is not int or not 0 <= v <= 3
               for k, v in stars.items()):
            raise ValueError("Invalid stars")
        return LearnerProfile(parsed, stars)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise ValueError(f"Could not load progress from {path}: {exc}") from exc


def save_profile(profile: LearnerProfile, path: Path | None = None) -> None:
    path = path or default_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"version": 1, "evidence": {k: vars(v) for k, v in profile.evidence.items()},
            "stars": profile.stars}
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
