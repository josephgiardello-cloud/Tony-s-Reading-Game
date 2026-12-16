"""Display-independent game rules for Story and Reading Academy."""
from dataclasses import dataclass, field
from random import Random
from curriculum import Lesson, Question, WORLDS
from learning import LearnerProfile
from phonics_engine import (WORD_BANK, check_rhyme, check_segmentation,
                            check_spelling, phonemes, segment_graphemes)


@dataclass
class Activity:
    lesson: Lesson
    lesson_id: str
    mode: str
    profile: LearnerProfile
    index: int = 0
    stage: str = "question"
    aided: bool = False
    attempted: bool = False
    earned: int = 0
    feedback: str = ""
    rng: Random = field(default_factory=Random, repr=False, compare=False)
    display_choices: tuple[str, ...] = field(init=False, default=())

    def __post_init__(self):
        if self.mode not in ("story", "academy"):
            raise ValueError("Unknown game mode")
        if self.mode == "academy":
            self.stage = "teaching"
        self._shuffle_choices()

    def _shuffle_choices(self) -> None:
        choices = list(self.question.choices)
        self.rng.shuffle(choices)
        self.display_choices = tuple(choices)

    @property
    def question(self) -> Question:
        return self.lesson.questions[self.index]

    @property
    def stage_name(self) -> str:
        if self.mode == "story":
            return "Story adventure"
        if self.stage == "teaching":
            return "Teaching"
        return "Guided" if self.index < 2 else "Independent"

    def begin(self) -> None:
        if self.stage != "teaching":
            raise ValueError("Not in teaching stage")
        self.stage = "question"
        self.aided = True  # Guided practice is support even without a hint.

    def hint(self) -> str:
        if self.stage != "question":
            raise ValueError("Hints are available during questions")
        self.aided = True
        return self.question.hint

    def use_tiles(self) -> tuple[str, ...]:
        if self.stage != "question" or self.question.kind != "spelling":
            raise ValueError("Tiles are available for spelling questions")
        # The supplied letters narrow the answer, so tile use is always aided.
        self.aided = True
        return tuple(sorted(self.question.answer.lower()))

    def answer(self, answer: str) -> bool:
        if self.stage != "question":
            raise ValueError("No question is awaiting an answer")
        question = self.question
        if question.kind == "choice":
            if answer not in question.choices:
                raise ValueError("Answer must be one of the choices")
            correct = answer == question.answer
            feedback = (f"Not quite. Hint: {question.hint}" if question.hint
                        else "Not quite. Take another look and try again!")
        elif question.kind == "spelling":
            if not answer.strip() or not answer.strip().isascii() or not answer.strip().isalpha():
                raise ValueError("Type a word using letters before checking.")
            correct, feedback = check_spelling(answer, question.answer)
        elif question.kind == "segmenting":
            correct, feedback = check_segmentation(answer, question.answer)
        elif question.kind == "rhyme":
            correct, feedback = check_rhyme(answer, question.answer)
        else:
            raise ValueError(f"Unknown question kind: {question.kind}")
        # Repeated attempts are supported, but not independent evidence.
        self.profile.record(question.skill, correct, self.aided or self.attempted,
                            f"{self.mode}:{self.stage_name.lower().replace(' ', '_')}:{question.kind}")
        if correct:
            if not self.aided and not self.attempted:
                self.earned += 1
            self.feedback = "Wonderful reading! Tony is cheering for you!"
            if question.kind == "spelling" and any(question.answer in words for words in WORD_BANK.values()):
                parts = " | ".join(segment_graphemes(question.answer))
                self.feedback += f" Spelling parts: {parts}"
            elif question.kind == "segmenting":
                parts = " | ".join(f"/{sound}/" for sound in phonemes(question.answer))
                self.feedback += f" Sound boxes: {parts}"
            elif question.kind == "rhyme":
                self.feedback += f" {feedback}"
            self.stage = "feedback"
        else:
            self.attempted = True
            self.feedback = feedback
        return correct

    def advance(self) -> None:
        if self.stage != "feedback":
            raise ValueError("Answer correctly before continuing")
        if self.index + 1 == len(self.lesson.questions):
            self.stage = "complete"
            if self.mode == "story":
                self.profile.award_stars(self.lesson_id, self.earned)
            return
        self.index += 1
        self._shuffle_choices()
        self.stage = "question"
        self.aided = self.mode == "academy" and self.index < 2
        self.attempted = False
        self.feedback = ""


def make_activity(profile: LearnerProfile, world_index: int, lesson_index: int,
                  mode: str) -> Activity:
    world = WORLDS[world_index]
    return Activity(world.lessons[lesson_index], f"{world.grade}:{lesson_index}", mode, profile)


def main() -> None:
    from game_ui import run
    run()


if __name__ == "__main__":
    main()
