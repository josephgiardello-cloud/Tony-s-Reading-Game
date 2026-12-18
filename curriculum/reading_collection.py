"""Structured, original starter reading texts for K-3 comprehension."""
import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ReadingQuestion:
    prompt: str
    choices: tuple[str, ...]
    answer: str
    hint: str
    skill: str


@dataclass(frozen=True)
class ReadingText:
    id: str
    grade: str
    title: str
    kind: str
    genre: str
    subject: str
    paragraphs: tuple[str, ...]
    features: tuple[str, ...]
    paired_with: str
    caption: str
    questions: tuple[ReadingQuestion, ...]

    @property
    def passage(self) -> str:
        return "\n\n".join(self.paragraphs)


def _load_collection():
    path = Path(__file__).with_name("reading_collection.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    texts = []
    for item in data["texts"]:
        questions = tuple(
            ReadingQuestion(
                prompt=question["prompt"],
                choices=tuple(question["choices"]),
                answer=question["answer"],
                hint=question["hint"],
                skill=question["skill"],
            )
            for question in item["questions"]
        )
        texts.append(ReadingText(
            id=item["id"],
            grade=item["grade"],
            title=item["title"],
            kind=item["kind"],
            genre=item["genre"],
            subject=item["subject"],
            paragraphs=tuple(item["paragraphs"]),
            features=tuple(item["features"]),
            paired_with=item["paired_with"],
            caption=item.get("caption", ""),
            questions=questions,
        ))
    return tuple(texts)


TEXTS = _load_collection()


def texts_for_grade(grade):
    return tuple(text for text in TEXTS if text.grade == grade)


def comprehension_question_tuples(text_id):
    text = next((text for text in TEXTS if text.id == text_id), None)
    if text is None:
        raise ValueError(f"Unknown reading text: {text_id}")
    return tuple(
        (question.prompt, question.choices, question.answer, question.hint,
         (), text.passage)
        for question in text.questions
    )


def text_for_passage(passage):
    return next((text for text in TEXTS if text.passage == passage), None)


def paired_text_for_passage(passage):
    text = text_for_passage(passage)
    if text is None or not text.paired_with:
        return None
    pair = next((candidate for candidate in TEXTS
                 if candidate.id == text.paired_with), None)
    return (text, pair) if pair is not None else None
