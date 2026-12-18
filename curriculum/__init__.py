"""Curated starter lessons and worlds."""
from dataclasses import dataclass
from types import ModuleType
from typing import Callable, Protocol, cast
from . import kindergarten, grade1, grade2, grade3


@dataclass(frozen=True)
class Question:
    skill: str
    prompt: str
    choices: tuple[str, ...]
    answer: str
    hint: str
    tiles: tuple[str, ...] = ()
    passage: str = ""
    kind: str = "choice"
    pattern: str = ""
    generator: str = ""
    minimum_response_sentences: int = 0
    semantic_claims: tuple[tuple[str, str], ...] = ()


@dataclass(frozen=True)
class Lesson:
    title: str
    skill: str
    teaching: str
    questions: tuple[Question, ...]


@dataclass(frozen=True)
class World:
    grade: str
    name: str
    description: str
    lessons: tuple[Lesson, ...]


class _CurriculumModule(Protocol):
    GRADE: str
    NAME: str
    DESCRIPTION: str
    LESSONS: tuple[tuple[str, str, str, tuple[tuple[object, ...], ...]], ...]


def _load(module: ModuleType) -> World:
    curriculum = cast(_CurriculumModule, module)
    question_factory = cast(Callable[..., Question], Question)

    def load_question(skill: str, question: tuple[object, ...]) -> Question:
        if isinstance(question[-1], dict):
            return question_factory(skill, *question[:-1], **cast(
                dict[str, object], question[-1]))
        return question_factory(skill, *question)

    lessons = tuple(Lesson(title, skill, teaching, tuple(
        load_question(skill, question) for question in questions
    )) for title, skill, teaching, questions in curriculum.LESSONS)
    return World(curriculum.GRADE, curriculum.NAME, curriculum.DESCRIPTION, lessons)


WORLDS = tuple(_load(m) for m in (kindergarten, grade1, grade2, grade3))
