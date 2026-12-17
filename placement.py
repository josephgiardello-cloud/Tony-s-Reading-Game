"""Short, optional starting-point checks, not validated assessments."""
from dataclasses import dataclass, field
from random import Random

from curriculum import Question, World


PROBES = {
    "K": (
        ("Letter sounds", "Which letter begins map?"),
        ("Blend and spell", "Blend /k/ /a/ /t/. What word?"),
        ("Hear the middle vowel", "Which word has short a, as in apple?"),
        ("Read short passages", "What did the cat do?"),
    ),
    "1": (
        ("Consonant blends", "Blend /s/ /t/ /o/ /p/."),
        ("Digraph sounds", "Which word begins with /ch/?"),
        ("Common vowel teams", "Sort rain by vowel team. Which group?"),
        ("Two-syllable words", "Which split shows the two parts in sunset?"),
    ),
    "2": (
        ("Digraphs", "Which word begins with /sh/?"),
        ("R-controlled vowels", "Which word has ir?"),
        ("Complex vowel teams", "Sort coin by vowel team. Which group?"),
        ("Two-syllable decoding", "Which split shows the parts in robot?"),
    ),
    "3": (
        ("Syllables and sight words", "How many syllables are in sunset?"),
        ("Word beginnings and endings", "What is the base word in replay?"),
        ("Latin-derived suffixes", "Which ending is the suffix in action?"),
        ("Multisyllabic decoding", "Which split shows sunset?"),
    ),
}


@dataclass
class PlacementCheck:
    world: World
    rng: Random = field(default_factory=Random, repr=False)
    probes: tuple[tuple[int, Question], ...] = field(init=False)
    results: list[bool | None] = field(default_factory=list, init=False)
    choices: tuple[str, ...] = field(default=(), init=False)

    def __post_init__(self) -> None:
        probes = []
        for title, prompt in PROBES[self.world.grade]:
            matches = [(index, question)
                       for index, lesson in enumerate(self.world.lessons)
                       if lesson.title == title
                       for question in lesson.questions if question.prompt == prompt]
            if len(matches) != 1 or matches[0][1].kind != "choice":
                raise ValueError(f"Invalid placement probe: {title}: {prompt}")
            probes.append(matches[0])
        self.probes = tuple(probes)
        self._shuffle_choices()

    @property
    def complete(self) -> bool:
        return len(self.results) == len(self.probes)

    @property
    def question(self) -> Question:
        if self.complete:
            raise ValueError("Placement check is complete.")
        return self.probes[len(self.results)][1]

    def _shuffle_choices(self) -> None:
        choices = list(self.question.choices)
        self.rng.shuffle(choices)
        self.choices = tuple(choices)

    def answer(self, choice: str | None) -> None:
        question = self.question
        if choice is not None and choice not in question.choices:
            raise ValueError("Answer must be one of the choices.")
        self.results.append(None if choice is None else choice == question.answer)
        if not self.complete:
            self._shuffle_choices()

    def suggestion(self) -> int | None:
        if not self.complete:
            raise ValueError("Finish the placement check first.")
        if all(result is None for result in self.results):
            return None
        for (index, _), result in zip(self.probes, self.results):
            if result is not True:
                return index
        return self.probes[-1][0]
