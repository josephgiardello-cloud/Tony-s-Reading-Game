"""Learner evidence and transparent, deliberately simple mastery estimates."""
from dataclasses import dataclass, field
from datetime import datetime, timezone


PREREQUISITE_SKILLS = {
    "RF.1.3b": ("RF.K.3a", "RF.K.2d"),
    "RF.1.3c": ("RF.1.3b",),
    "RF.2.3": ("RF.1.3b", "RF.1.3a"),
    "RF.3.3": ("RF.2.3", "RF.1.3e"),
    "RI.2.2": ("RI.1.2",),
    "RI.3.2": ("RI.2.2",),
    "RL.2.2": ("RL.1.2",),
    "RL.3.2": ("RL.2.2",),
}

MISCONCEPTION_REMEDIATION = {
    "main_idea": ("RI.1.2", "RI.2.2", "RI.3.2"),
    "sequence": ("RL.1.2", "RL.2.2", "RL.3.2"),
    "vocabulary": ("RI.2.4", "RI.3.4"),
    "text_evidence": ("RF.3.4a", "RL.3.1"),
    "theme_or_lesson": ("RL.2.2", "RL.3.2"),
}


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
    reading_time_seconds: int = 0
    substitutions: int = 0
    omissions: int = 0
    insertions: int = 0
    reading_number: int = 1

    @property
    def accuracy(self) -> float:
        return self.correct_words / self.words_read if self.words_read else 0.0

    @property
    def words_per_minute(self) -> float:
        if not self.reading_time_seconds:
            return 0.0
        return self.correct_words * 60 / self.reading_time_seconds


def fluency_trend(observations: list["FluencyObservation"],
                  passage: str) -> dict[str, float | int]:
    repeated = sorted(
        (item for item in observations if item.passage == passage),
        key=lambda item: (item.reading_number, item.timestamp),
    )
    if not repeated:
        return {"reads": 0, "accuracy_change": 0.0,
                "wpm_change": 0.0, "error_change": 0}
    first, latest = repeated[0], repeated[-1]
    first_errors = first.substitutions + first.omissions + first.insertions
    latest_errors = latest.substitutions + latest.omissions + latest.insertions
    return {
        "reads": len(repeated),
        "accuracy_change": latest.accuracy - first.accuracy,
        "wpm_change": latest.words_per_minute - first.words_per_minute,
        "error_change": latest_errors - first_errors,
    }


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


def remediation_skills(profile: "LearnerProfile | None" = None,
                      skill: str = "") -> tuple[str, ...]:
    """Choose targeted remediation from documented prerequisite or misconception links."""
    if profile is not None:
        labels = sorted(profile.misconceptions,
                        key=lambda label: (-profile.misconceptions[label], label))
        if labels:
            return tuple(dict.fromkeys(
                target
                for label in labels
                for target in MISCONCEPTION_REMEDIATION.get(label, ())
            ))
    prerequisites = PREREQUISITE_SKILLS.get(skill)
    return tuple(prerequisites) if prerequisites else ()


def cross_context_mastery(profile: "LearnerProfile",
                          skill: str) -> bool:
    """Require evidence in at least two distinct activities for transfer."""
    evidence = [
        item for item in profile.history
        if item.skill == skill or item.skill.startswith(skill + ".")
    ]
    unaided = [item for item in evidence if not item.aided]
    if len(unaided) < 3:
        return False
    return (
        len({item.activity for item in unaided}) >= 2
        and sum(item.correct for item in unaided) / len(unaided) >= 0.8
    )


def prerequisite_ready(profile: "LearnerProfile", skill: str) -> bool:
    """Return whether all documented prerequisites have practice readiness."""
    return all(
        profile.evidence.get(prerequisite, SkillEvidence()).ready
        for prerequisite in PREREQUISITE_SKILLS.get(skill, ())
    )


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
    misconceptions: dict[str, int] = field(default_factory=dict)
    diagnostic_results: dict[str, bool] = field(default_factory=dict)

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

    def record_misconception(self, label: str) -> None:
        if not label.strip():
            raise ValueError("Misconception label is required.")
        self.misconceptions[label] = self.misconceptions.get(label, 0) + 1
