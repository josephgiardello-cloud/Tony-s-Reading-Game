"""Display-independent game rules for Story and Reading Academy."""
from dataclasses import dataclass, field, replace
from functools import lru_cache
from hashlib import sha256
import json
import re
from random import Random
from typing import Protocol
from curriculum import Lesson, Question, World, WORLDS
from learning import LearnerProfile, remediation_skills
from phonics_engine import (WORD_BANK, check_rhyme, check_segmentation,
                            check_spelling, generate_word, phonemes,
                            segment_graphemes)
from semantic_scoring import NliScores

QUESTIONS_PER_ACTIVITY = 5
IGNORED_RUBRIC_WORDS = {"a", "an", "the"}
NLI_ENTAILMENT_THRESHOLD = 0.80
NLI_CONTRADICTION_THRESHOLD = 0.95


class ResponseScorer(Protocol):
    def score_pairs(self, pairs: list[tuple[str, str]]) -> list[NliScores]:
        ...


def _rubric_words(text: str) -> list[str]:
    return [
        word for word in re.findall(r"[^\W_]+", text.casefold())
        if word not in IGNORED_RUBRIC_WORDS
    ]


def _accepted_rubric_words(word: str) -> set[str]:
    accepted = {word}
    if word.endswith("ies"):
        accepted.add(word[:-3] + "y")
    elif word.endswith("s") and not word.endswith(("ss", "us", "is")):
        accepted.add(word[:-1])
    elif (len(word) > 1 and word.endswith("y") and
          word[-2] not in "aeiou"):
        accepted.add(word[:-1] + "ies")
    elif not word.endswith("s"):
        accepted.add(word + "s")
    return accepted


def _response_has_phrase(
        response_sentences: list[list[str]], phrase: str) -> bool:
    phrase_terms = _rubric_words(phrase)
    if not phrase_terms:
        return False
    for response_terms in response_sentences:
        if len(phrase_terms) > len(response_terms):
            continue
        for start in range(len(response_terms) - len(phrase_terms) + 1):
            window = response_terms[start:start + len(phrase_terms)]
            if all(actual in _accepted_rubric_words(expected)
                   for actual, expected in zip(window, phrase_terms)):
                return True
    return False


def _response_sentence_count(response: str) -> int:
    return sum(
        bool(_rubric_words(sentence))
        for sentence in re.split(r"[.!?]+", response)
    )


def _constructed_response_results(
        response: str, rubric: str) -> tuple[tuple[str, ...], tuple[str, ...]]:
    criteria = _parse_constructed_response_rubric(rubric)
    response_sentences = [
        words for sentence in re.split(r"[.!?;]+", response)
        if (words := _rubric_words(sentence))
    ]
    matched = tuple(
        label for label, phrases, exclusions in criteria
        if (not any(_response_has_phrase(response_sentences, phrase)
                    for phrase in exclusions)
            and any(_response_has_phrase(response_sentences, phrase)
                    for phrase in phrases))
    )
    missing = tuple(label for label, _, _ in criteria if label not in matched)
    return matched, missing


def _parse_constructed_response_rubric(
        rubric: str) -> list[tuple[str, tuple[str, ...], tuple[str, ...]]]:
    criteria: list[tuple[str, tuple[str, ...], tuple[str, ...]]] = []
    labels: set[str] = set()
    for group in rubric.split(";"):
        label, separator, options = group.partition("=")
        label = label.strip()
        positive_options, has_exclusions, exclusion_options = options.partition("!")
        phrases = tuple(
            option.strip().casefold() for option in positive_options.split("|")
        )
        exclusions = (
            tuple(option.strip().casefold() for option in exclusion_options.split("|"))
            if has_exclusions else ()
        )
        if (not separator or not label or label in labels or
                any(not phrase for phrase in phrases) or
                any(not phrase for phrase in exclusions) or
                "!" in exclusion_options):
            raise ValueError("Invalid constructed-response rubric criteria.")
        labels.add(label)
        criteria.append((label, phrases, exclusions))
    return criteria


def _semantic_constructed_response_results(
        response: str, rubric: str, passage: str,
        semantic_claims: tuple[tuple[str, str], ...],
        scorer: ResponseScorer) -> tuple[tuple[str, ...], tuple[str, ...], bool]:
    criteria = _parse_constructed_response_rubric(rubric)
    claim_by_label = dict(semantic_claims)
    if set(claim_by_label) != {label for label, _, _ in criteria}:
        raise ValueError("Semantic claims must match constructed-response criteria.")

    response_sentences = [
        sentence.strip() for sentence in re.split(r"[.!?;]+", response)
        if _rubric_words(sentence)
    ]
    claim_pairs = [
        (sentence, claim_by_label[label])
        for label, _, _ in criteria
        for sentence in response_sentences
    ]
    passage_pairs = [(passage, sentence) for sentence in response_sentences]
    scores = scorer.score_pairs(claim_pairs + passage_pairs)
    claim_scores = scores[:len(claim_pairs)]
    passage_scores = scores[len(claim_pairs):]
    lexical_matched, _ = _constructed_response_results(response, rubric)
    lexical_matched_set = set(lexical_matched)
    response_word_sentences = [_rubric_words(sentence)
                               for sentence in response_sentences]
    matched_labels: list[str] = []
    claim_score_index = 0
    for label, _, exclusions in criteria:
        criterion_scores = claim_scores[
            claim_score_index:claim_score_index + len(response_sentences)]
        claim_score_index += len(response_sentences)
        contradicted = any(
            _response_has_phrase(response_word_sentences, phrase)
            for phrase in exclusions
        )
        if (not contradicted and
                (label in lexical_matched_set or any(
                    score.entailment >= NLI_ENTAILMENT_THRESHOLD
                    for score in criterion_scores
                ))):
            matched_labels.append(label)
    matched = tuple(matched_labels)
    missing = tuple(label for label, _, _ in criteria if label not in matched)
    source_conflict = any(
        score.contradiction >= NLI_CONTRADICTION_THRESHOLD
        for score in passage_scores
    )
    return matched, missing, source_conflict


def _constructed_response_matches(response: str, rubric: str) -> bool:
    _, missing = _constructed_response_results(response, rubric)
    return not missing


def question_id(question: Question, target: str = "") -> str:
    if question.generator:
        fields: tuple[object, ...] = (
            "generated", question.generator, question.pattern, target or question.answer)
    else:
        fields = (question.kind, question.prompt, question.answer, question.passage)
        if (question.kind == "constructed" and
                (question.minimum_response_sentences or question.semantic_claims)):
            fields += (
                question.minimum_response_sentences,
                question.semantic_claims,
            )
    return sha256(json.dumps(fields, ensure_ascii=True).encode("utf-8")).hexdigest()


@lru_cache(maxsize=None)
def lesson_items(lesson: Lesson) -> tuple[tuple[Question, str, str], ...]:
    items = tuple(
        (question, target, question_id(question, target))
        for question in lesson.questions
        for target in (WORD_BANK[question.pattern] if question.generator else ("",))
    )
    if len({item[2] for item in items}) != len(items):
        raise ValueError(f"Duplicate practice item identity in {lesson.title!r}.")
    return items


def lesson_progress(profile: LearnerProfile, lesson_id: str, lesson: Lesson) -> tuple[int, int]:
    items = lesson_items(lesson)
    completed = profile.completed_items.get(lesson_id, set())
    return sum(item_id in completed for _, _, item_id in items), len(items)


def recommended_lesson(profile: LearnerProfile, world: World) -> int | None:
    for target in remediation_skills(profile):
        for index, lesson in enumerate(world.lessons):
            if lesson.skill == target or lesson.skill.startswith(target + "."):
                completed, total = lesson_progress(
                    profile, f"{world.grade}:{index}", lesson)
                if completed < total:
                    return index
    for suggestion in (profile.placement.get(world.grade),
                       profile.active_lessons.get(world.grade)):
        if suggestion is not None:
            lesson = world.lessons[suggestion]
            completed, total = lesson_progress(profile, f"{world.grade}:{suggestion}", lesson)
            if completed < total:
                return suggestion
    for index, lesson in enumerate(world.lessons):
        completed, total = lesson_progress(profile, f"{world.grade}:{index}", lesson)
        if completed < total:
            return index
    return None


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
    semantic_scorer: ResponseScorer | None = field(
        default=None, repr=False, compare=False)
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
        items = lesson_items(self.lesson)
        if not items:
            raise ValueError("A lesson must provide at least one practice item.")
        completed = self.profile.completed_items.get(self.lesson_id, set())
        pending = [item for item in items if item[2] not in completed]
        if not pending:
            pending = list(items)  # Explicitly replaying a completed lesson is review.
        limit = min(QUESTIONS_PER_ACTIVITY, len(pending))
        retries = self.profile.retry_items.get(self.lesson_id, set())
        priority = [item for item in pending if item[2] in retries]
        selected = self.rng.sample(priority, min(limit, len(priority)))
        available = [item for item in pending if item not in selected]

        # Keep a mix of fixed items and generated activities while available.
        templates = [q for q in self.lesson.questions if q.generator]
        for template in templates:
            if len(selected) == limit:
                break
            if any(item[0] == template for item in selected):
                continue
            options = [item for item in available if item[0] == template]
            if options:
                item = self.rng.choice(options)
                selected.append(item)
                available.remove(item)
        fixed = [item for item in available if not item[0].generator]
        chosen = self.rng.sample(fixed, min(limit - len(selected), len(fixed)))
        selected.extend(chosen)
        available = [item for item in available if item not in chosen]
        selected.extend(self.rng.sample(available, min(limit - len(selected), len(available))))
        self.rng.shuffle(selected)
        return tuple(self._generate_question(question, target=target)
                     for question, target, _ in selected)

    def _generate_question(self, question: Question, exclude: str = "", target: str = "") -> Question:
        if not question.generator:
            return question
        if question.kind != "generated":
            raise ValueError("Generated question templates must use the generated kind.")

        if target:
            if target not in WORD_BANK[question.pattern]:
                raise ValueError(f"Unreviewed target for {question.pattern}: {target!r}")
        elif exclude:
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
        if self.extra_question is None:
            self.profile.retry_item(self.lesson_id, question_id(self.question))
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
        scoring_notice = ""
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
        elif question.kind == "constructed":
            source_conflict = False
            if self.semantic_scorer and question.semantic_claims:
                try:
                    matched, missing, source_conflict = (
                        _semantic_constructed_response_results(
                            answer, question.answer, question.passage,
                            question.semantic_claims, self.semantic_scorer))
                except FileNotFoundError:
                    matched, missing = _constructed_response_results(
                        answer, question.answer)
                    scoring_notice = (
                        "Semantic model unavailable; using phrase checks. "
                        "Run 'python -m tools.download_semantic_model' to install it."
                    )
            else:
                matched, missing = _constructed_response_results(
                    answer, question.answer)
            sentence_count = _response_sentence_count(answer)
            required_sentences = question.minimum_response_sentences
            correct = (not missing and not source_conflict and
                       sentence_count >= required_sentences)
            if source_conflict:
                feedback = "One detail conflicts with the text. Recheck your evidence."
            elif sentence_count < required_sentences:
                sentence_feedback = (
                    f"Use at least {required_sentences} sentences."
                )
                if missing:
                    feedback = f"{sentence_feedback} Add {', '.join(missing)}."
                else:
                    feedback = f"You included the key ideas. {sentence_feedback}"
            elif correct:
                feedback = "You included the key ideas from the text."
            elif matched:
                total = len(matched) + len(missing)
                feedback = (
                    f"Good start: you included {len(matched)} of {total} ideas. "
                    f"Add {', '.join(missing)}."
                )
            else:
                feedback = f"Try again and include {', '.join(missing)}."
        else:
            raise ValueError(f"Unknown question kind: {question.kind}")
        # Repeated attempts are supported, but not independent evidence.
        if not self.unscored_review:
            self.profile.record(question.skill, correct, self.aided or self.attempted,
                                f"{self.mode}:{self.stage_name.lower().replace(' ', '_')}:{question.kind}")
        if self.extra_question is None:
            item_id = question_id(question)
            if correct and not self.attempted:
                self.profile.complete_item(self.lesson_id, item_id)
            elif not correct:
                self.profile.retry_item(self.lesson_id, item_id)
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
            if not question.skill.startswith(("W.", "SL.")):
                prompt = question.prompt.lower()
                if "main idea" in prompt or "mostly about" in prompt or "main topic" in prompt:
                    label = "main_idea"
                elif "first" in prompt or "next" in prompt or "after" in prompt or "sequence" in prompt:
                    label = "sequence"
                elif "mean" in prompt or "vocabulary" in prompt:
                    label = "vocabulary"
                elif "detail" in prompt or "evidence" in prompt:
                    label = "text_evidence"
                elif "theme" in prompt or "lesson" in prompt:
                    label = "theme_or_lesson"
                else:
                    label = "literal_detail"
                self.profile.record_misconception(label)
        if scoring_notice:
            self.feedback += " " + scoring_notice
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
                  mode: str, rng: Random | None = None,
                  semantic_scorer: ResponseScorer | None = None) -> Activity:
    world = WORLDS[world_index]
    if rng is None:
        return Activity(world.lessons[lesson_index],
                        f"{world.grade}:{lesson_index}", mode, profile,
                        semantic_scorer=semantic_scorer)
    return Activity(world.lessons[lesson_index],
                    f"{world.grade}:{lesson_index}", mode, profile, rng=rng,
                    semantic_scorer=semantic_scorer)


def main() -> None:
    from game_ui import run
    run()


if __name__ == "__main__":
    main()
