"""Learner evidence and transparent, deliberately simple mastery estimates."""
from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass(frozen=True)
class Evidence:
    skill: str
    correct: bool
    aided: bool
    timestamp: str
    activity: str


@dataclass
class SkillEvidence:
    correct: int = 0
    incorrect: int = 0
    aided_correct: int = 0
    aided_incorrect: int = 0

    def record(self, correct: bool, aided: bool) -> None:
        name = ("aided_" if aided else "") + ("correct" if correct else "incorrect")
        setattr(self, name, getattr(self, name) + 1)

    @property
    def mastery(self) -> float:
        # Aided attempts count half as much as unaided attempts.
        total = self.correct + self.incorrect + 0.5 * (self.aided_correct + self.aided_incorrect)
        return (self.correct + 0.5 * self.aided_correct) / total if total else 0.0

    @property
    def ready(self) -> bool:
        return self.correct + self.incorrect >= 3 and self.mastery >= 0.8


@dataclass
class LearnerProfile:
    evidence: dict[str, SkillEvidence] = field(default_factory=dict)
    stars: dict[str, int] = field(default_factory=dict)
    name: str = "Reader"
    grade: str = "K"
    history: list[Evidence] = field(default_factory=list)

    def record(self, skill: str, correct: bool, aided: bool, activity: str = "practice") -> None:
        self.evidence.setdefault(skill, SkillEvidence()).record(correct, aided)
        self.history.append(Evidence(skill, correct, aided,
                                     datetime.now(timezone.utc).isoformat(), activity))

    def award_stars(self, lesson_id: str, stars: int) -> None:
        self.stars[lesson_id] = max(stars, self.stars.get(lesson_id, 0))
