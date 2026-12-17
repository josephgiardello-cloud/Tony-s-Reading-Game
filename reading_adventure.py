"""Display-independent game rules for Story and Reading Academy."""
from dataclasses import dataclass, field, replace
from random import Random
from curriculum import Lesson, Question, WORLDS
from learning import LearnerProfile
from phonics_engine import (WORD_BANK, check_rhyme, check_segmentation,
                            check_spelling, generate_word, phonemes,
                            segment_graphemes)

QUESTIONS_PER_ACTIVITY = 5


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
    questions: tuple[Question, ...] = field(init=False, default=())
    display_choices: tuple[str, ...] = field(init=False, default=())
    extra_question: Question | None = field(init=False, default=None)
    extra_pending: bool = field(init=False, default=False)
    extra_used: bool = field(init=False, default=False)

    def __post_init__(self):
        if self.mode not in ("story", "academy"):
            raise ValueError("Unknown game mode")
        if self.mode == "academy":
            self.stage = "teaching"
        self.questions = self._select_questions()
        self._shuffle_choices()

    def _select_questions(self) -> tuple[Question, ...]:
        pool = self.lesson.questions
        if len(pool) < QUESTIONS_PER_ACTIVITY:
            raise ValueError("A lesson must provide at least five question candidates.")
        generated = [question for question in pool if question.generator]
        if len(generated) > QUESTIONS_PER_ACTIVITY:
            raise ValueError("A lesson cannot require more generated items than questions per run.")
        if generated:
            remaining = [question for question in pool if not question.generator]
            selected = generated + self.rng.sample(
                remaining, QUESTIONS_PER_ACTIVITY - len(generated))
        else:
            selected = self.rng.sample(pool, QUESTIONS_PER_ACTIVITY)
        return tuple(self._generate_question(question) for question in
                     self.rng.sample(selected, len(selected)))

    def _generate_question(self, question: Question, exclude: str = "") -> Question:
        if not question.generator:
            return question
        if question.kind != "generated":
            raise ValueError("Generated question templates must use the generated kind.")

        if exclude:
            targets = [word for word in WORD_BANK[question.pattern] if word != exclude]
            if not targets:
                raise ValueError(f"No alternate reviewed words for {question.pattern}.")
            target = self.rng.choice(targets)
        else:
            target = generate_word(question.pattern, self.rng)
        if question.generator == "initial_sound":
            sound = phonemes(target)[0]
            distractors = [word for word in WORD_BANK[question.pattern]
                           if word != target and phonemes(word)[0] != sound]
            prompt = question.prompt.format(sound=sound)
        elif question.generator == "initial_blend":
            first, second = phonemes(target)[:2]
            distractors = [
                word for word in WORD_BANK[question.pattern]
                if word != target and tuple(phonemes(word)[:2]) != (first, second)
            ]
            prompt = question.prompt.format(first=first, second=second)
        elif question.generator == "vowel_team":
            distractors = list(WORD_BANK["cvc"])
            prompt = question.prompt
        elif question.generator == "multisyllabic":
            distractors = list(WORD_BANK["cvc"])
            prompt = question.prompt
        elif question.generator == "spelling":
            sounds = " ".join(f"/{sound}/" for sound in phonemes(target))
            prompt = question.prompt.format(sounds=sounds)
            if question.pattern == "vowel_team":
                teams = {"ai", "ay", "ee", "ea", "oa", "ow", "ou", "oi", "oy", "igh"}
                team = next((part for part in segment_graphemes(target) if part in teams), None)
                if team is None:
                    raise ValueError(f"No vowel team found in reviewed word {target!r}.")
                prompt += f" Use {team}."
                if target == "night":
                    prompt += " Not day."
                elif target == "right":
                    prompt += " Not left."
            return replace(question, kind="spelling",
                           prompt=prompt,
                           choices=(), answer=target)
        elif question.generator == "segmenting":
            sounds = phonemes(target)
            sound_inventory = {
                sound for words in WORD_BANK.values() for word in words
                for sound in phonemes(word)
            }
            distractors = sorted(sound_inventory - set(sounds))
            if len(distractors) < 2:
                raise ValueError("Not enough reviewed sound tiles for segmentation.")
            tiles = list(sounds) + self.rng.sample(distractors, 2)
            self.rng.shuffle(tiles)
            return replace(question, kind="segmenting",
                           prompt=question.prompt.format(word=target),
                           choices=(), answer=target, tiles=tuple(tiles))
        else:
            raise ValueError(f"Unknown question generator: {question.generator}")
        if len(distractors) < 2:
            raise ValueError(f"Not enough reviewed distractors for {question.generator}.")
        choices = (target, *self.rng.sample(distractors, 2))
        return replace(question, kind="choice", prompt=prompt, choices=choices,
                       answer=target)

    def _shuffle_choices(self) -> None:
        choices = list(self.question.choices)
        self.rng.shuffle(choices)
        self.display_choices = tuple(choices)

    @property
    def question(self) -> Question:
        return self.extra_question if self.extra_question is not None else self.questions[self.index]

    @property
    def question_count(self) -> int:
        return len(self.questions)

    @property
    def unscored_review(self) -> bool:
        return self.extra_question is not None and not self.extra_question.generator

    @property
    def stage_name(self) -> str:
        if self.extra_question is not None:
            return "Extra practice"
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

    def skip(self) -> None:
        if self.stage != "question":
            raise ValueError("Only an unanswered question can be skipped")
        self._request_extra_practice()
        self.feedback = "Skipped. No additional attempt or star was recorded."
        self.stage = "feedback"

    def _request_extra_practice(self) -> None:
        question = self.question
        if (self.extra_question is None and not self.extra_used and
                (question.generator or
                 (question.kind == "choice" and len(question.choices) > 2))):
            self.extra_pending = True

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
        if not self.unscored_review:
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
            self._request_extra_practice()
            self.feedback = feedback
        return correct

    def advance(self) -> None:
        if self.stage != "feedback":
            raise ValueError("Answer correctly or skip before continuing")
        if self.extra_pending:
            original = self.question
            if original.generator:
                template = next(question for question in self.lesson.questions
                                if question.generator == original.generator
                                and question.pattern == original.pattern)
                self.extra_question = self._generate_question(template, exclude=original.answer)
            else:
                distractors = [choice for choice in original.choices if choice != original.answer]
                if original.answer not in original.choices or not distractors:
                    raise ValueError("A review question needs a correct answer and a distractor.")
                self.extra_question = replace(
                    original, choices=(original.answer, self.rng.choice(distractors)))
            self.extra_pending = False
            self.extra_used = True
            self.aided = True
            self.attempted = False
            self.feedback = ""
            self.stage = "question"
            self._shuffle_choices()
            return
        self.extra_question = None
        if self.index + 1 == self.question_count:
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
                  mode: str, rng: Random | None = None) -> Activity:
    world = WORLDS[world_index]
    if rng is None:
        return Activity(world.lessons[lesson_index],
                        f"{world.grade}:{lesson_index}", mode, profile)
    return Activity(world.lessons[lesson_index],
                    f"{world.grade}:{lesson_index}", mode, profile, rng=rng)


def main() -> None:
    from game_ui import run
    run()


if __name__ == "__main__":
    main()
