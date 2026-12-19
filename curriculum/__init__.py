"""Curated starter lessons and worlds."""
from dataclasses import dataclass
import json
from pathlib import Path
import re
from types import ModuleType
from typing import Callable, Protocol, cast
from . import kindergarten, grade1, grade2, grade3
from .reading_collection import TEXTS
from phonics_engine import WORD_BANK, phonemes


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
    adult_observation: str = ""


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


def _load_supplemental(path: Path) -> dict[str, list[Lesson]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if (not isinstance(data, dict) or set(data) != {"lessons"}
            or not isinstance(data["lessons"], list) or not data["lessons"]):
        raise ValueError(f"{path.name}: expected a lessons list")
    texts = {text.id: text for text in TEXTS}
    reviewed_words = {word for words in WORD_BANK.values() for word in words}
    lessons: dict[str, list[Lesson]] = {}
    for item in data["lessons"]:
        fields = {"grade", "title", "skill", "teaching", "questions"}
        if not isinstance(item, dict) or set(item) not in (fields, fields | {"adult_observation"}):
            raise ValueError(f"{path.name}: invalid lesson fields")
        for field in ("grade", "title", "skill", "teaching"):
            if not isinstance(item[field], str) or not item[field].strip():
                raise ValueError(f"{path.name}: missing {field}")
        observation = item.get("adult_observation", "")
        if not isinstance(observation, str):
            raise ValueError(f"{path.name}: invalid adult observation")
        grade, skill = item["grade"], item["skill"]
        if grade not in ("K", "1", "2", "3") or not re.fullmatch(
                rf"(?:RL|RI|RF|W|SL|L)\.{grade}\.\d+[a-z]*", skill):
            raise ValueError(f"{path.name}: invalid grade or skill: {skill}")
        if not isinstance(item["questions"], list) or len(item["questions"]) < 5:
            raise ValueError(f"{path.name}: {item['title']} needs at least five questions")
        questions = []
        for question in item["questions"]:
            if not isinstance(question, dict):
                raise ValueError(f"{path.name}: invalid question")
            if set(question) == {"text_id", "question_prompt"}:
                text_id, prompt = question["text_id"], question["question_prompt"]
                if (not isinstance(text_id, str) or text_id not in texts
                        or texts[text_id].grade != grade):
                    raise ValueError(f"{path.name}: unknown or wrong-grade text: {text_id}")
                text = texts[text_id]
                matches = [source for source in text.questions if source.prompt == prompt]
                if not isinstance(prompt, str) or len(matches) != 1:
                    raise ValueError(f"{path.name}: unknown or duplicate reading question: {prompt}")
                source = matches[0]
                questions.append(Question(skill, source.prompt, source.choices, source.answer,
                                          source.hint, passage=text.passage))
                continue
            if set(question) == {"word", "hint"}:
                word, hint = question["word"], question["hint"]
                if not isinstance(word, str) or word not in reviewed_words:
                    raise ValueError(f"{path.name}: unreviewed spelling word: {word}")
                if not isinstance(hint, str) or not hint.strip():
                    raise ValueError(f"{path.name}: spelling question needs a hint")
                sounds = " ".join(f"/{sound}/" for sound in phonemes(word))
                questions.append(Question(skill, f"Type the word: {sounds}.", (), word, hint,
                                          kind="spelling"))
                continue
            required = {"prompt", "choices", "answer", "hint"}
            if set(question) not in (required, required | {"text_id"}):
                raise ValueError(f"{path.name}: invalid question fields")
            for field in ("prompt", "answer", "hint"):
                if not isinstance(question[field], str) or not question[field].strip():
                    raise ValueError(f"{path.name}: missing question {field}")
            choices = question["choices"]
            if (not isinstance(choices, list) or len(choices) != 3
                    or any(not isinstance(choice, str) or not choice.strip() for choice in choices)
                    or len(set(choices)) != 3 or question["answer"] not in choices):
                raise ValueError(f"{path.name}: invalid choices or answer")
            passage = ""
            if "text_id" in question:
                text_id = question["text_id"]
                if not isinstance(text_id, str) or text_id not in texts or texts[text_id].grade != grade:
                    raise ValueError(f"{path.name}: unknown or wrong-grade text: {text_id}")
                passage = texts[text_id].passage
            questions.append(Question(skill, question["prompt"], tuple(choices),
                                      question["answer"], question["hint"], passage=passage))
        identities = {(q.kind, q.prompt, q.answer, q.passage) for q in questions}
        if len(identities) != len(questions):
            raise ValueError(f"{path.name}: duplicate question in {item['title']}")
        lessons.setdefault(grade, []).append(Lesson(
            item["title"], skill, item["teaching"], tuple(questions), observation))
    return lessons


_supplemental: dict[str, list[Lesson]] = {}
for _filename in ("supplemental_k1.json", "supplemental_grade23.json"):
    for _grade, _lessons in _load_supplemental(Path(__file__).with_name(_filename)).items():
        _supplemental.setdefault(_grade, []).extend(_lessons)

_worlds = tuple(_load(m) for m in (kindergarten, grade1, grade2, grade3))
WORLDS = tuple(
    World(world.grade, world.name, world.description,
          world.lessons + tuple(_supplemental.get(world.grade, ())))
    for world in _worlds
)
for _world in WORLDS:
    if len({_lesson.title for _lesson in _world.lessons}) != len(_world.lessons):
        raise ValueError(f"Duplicate lesson title in grade {_world.grade}")
