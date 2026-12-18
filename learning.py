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


@dataclass(frozen=True)
class FluencyObservation:
    grade: str
    lesson_title: str
    passage: str
    words_read: int
    correct_words: int
    rereading: bool
    expression: bool
    self_corrections: int
    timestamp: str

    @property
    def accuracy(self) -> float:
        return self.correct_words / self.words_read if self.words_read else 0.0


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


def recommended_skill(skills: tuple[str, ...],
                      evidence: dict[str, SkillEvidence]) -> str:
    """Choose a weak practiced skill, then unseen skills, without locking lessons."""
    ordered = tuple(dict.fromkeys(skills))
    if not ordered:
        raise ValueError("At least one skill is required.")

    unready = []
    practiced_unready = []
    for index, skill in enumerate(ordered):
        skill_evidence = evidence.get(skill)
        if skill_evidence is None or not skill_evidence.ready:
            unready.append((index, skill))
            if skill_evidence is not None and (
                    skill_evidence.correct + skill_evidence.incorrect +
                    skill_evidence.aided_correct + skill_evidence.aided_incorrect):
                practiced_unready.append((index, skill, skill_evidence.mastery))
    if practiced_unready:
        return min(practiced_unready, key=lambda item: (item[2], item[0]))[1]
    if unready:
        return unready[0][1]
    return min(
        enumerate(ordered),
        key=lambda item: (evidence[item[1]].mastery, item[0]),
    )[1]


@dataclass
class LearnerProfile:
    evidence: dict[str, SkillEvidence] = field(default_factory=dict)
    stars: dict[str, int] = field(default_factory=dict)
    name: str = "Reader"
    grade: str = "K"
    history: list[Evidence] = field(default_factory=list)
    placement: dict[str, int] = field(default_factory=dict)
    completed_items: dict[str, set[str]] = field(default_factory=dict)
    retry_items: dict[str, set[str]] = field(default_factory=dict)
    active_lessons: dict[str, int] = field(default_factory=dict)
    fluency_observations: list[FluencyObservation] = field(default_factory=list)

    def record(self, skill: str, correct: bool, aided: bool, activity: str = "practice") -> None:
        self.evidence.setdefault(skill, SkillEvidence()).record(correct, aided)
        self.history.append(Evidence(skill, correct, aided,
                                     datetime.now(timezone.utc).isoformat(), activity))

    def award_stars(self, lesson_id: str, stars: int) -> None:
        self.stars[lesson_id] = max(stars, self.stars.get(lesson_id, 0))

    def complete_item(self, lesson_id: str, item_id: str) -> None:
        self.completed_items.setdefault(lesson_id, set()).add(item_id)
        pending = self.retry_items.get(lesson_id)
        if pending is not None:
            pending.discard(item_id)
            if not pending:
                del self.retry_items[lesson_id]

    def retry_item(self, lesson_id: str, item_id: str) -> None:
        if item_id not in self.completed_items.get(lesson_id, set()):
            self.retry_items.setdefault(lesson_id, set()).add(item_id)

    def record_fluency(self, observation: FluencyObservation) -> None:
        self.fluency_observations.append(observation)
