"""Curated starter lessons and worlds."""
from dataclasses import dataclass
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


def _load(module):
    def load_question(skill, question):
        if isinstance(question[-1], dict):
            return Question(skill, *question[:-1], **question[-1])
        return Question(skill, *question)

    lessons = tuple(Lesson(title, skill, teaching, tuple(
        load_question(skill, question) for question in questions
    )) for title, skill, teaching, questions in module.LESSONS)
    return World(module.GRADE, module.NAME, module.DESCRIPTION, lessons)


WORLDS = tuple(_load(m) for m in (kindergarten, grade1, grade2, grade3))
