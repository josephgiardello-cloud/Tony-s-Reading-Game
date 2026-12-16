"""Small, explicit phonics model for the words used in the starter curriculum.

English spelling is not fully regular. Pronunciations are deliberately limited
to a reviewed word bank rather than guessing sounds for arbitrary words.
"""
from random import choice
from difflib import SequenceMatcher

GRAPHEME_PHONEMES = {
    "a": ("short a", "long a"), "b": ("b",), "c": ("k", "s"),
    "d": ("d",), "e": ("short e", "long e"), "f": ("f",),
    "g": ("g", "j"), "h": ("h",), "i": ("short i", "long i"),
    "j": ("j",), "k": ("k",), "l": ("l",), "m": ("m",),
    "n": ("n",), "o": ("short o", "long o"), "p": ("p",),
    "q": ("k",), "r": ("r",), "s": ("s", "z"), "t": ("t",),
    "u": ("short u", "long u", "oo"), "v": ("v",), "w": ("w",),
    "x": ("ks",), "y": ("y", "long i", "long e"), "z": ("z",),
    "sh": ("sh",), "ch": ("ch", "k"), "th": ("unvoiced th", "voiced th"),
    "wh": ("w", "hw"), "ck": ("k",), "ng": ("ng",), "ph": ("f",),
    "qu": ("kw",), "ai": ("long a",), "ay": ("long a",),
    "ee": ("long e",), "ea": ("long e", "short e"), "oa": ("long o",),
    "ow": ("long o", "ow"), "oo": ("long oo", "short oo"),
    "ou": ("ow", "long o", "short u"), "oi": ("oy",), "oy": ("oy",),
    "ar": ("ar",), "or": ("or",), "er": ("er",), "ir": ("er",),
    "ur": ("er",), "igh": ("long i",),
    "ough": ("long o", "uf", "aw", "oo", "ow"),
}
SOUNDS = {grapheme: sounds[0] for grapheme, sounds in GRAPHEME_PHONEMES.items()}
SIGHT_WORDS = {
    "K": ("a", "I", "the", "see", "like", "we", "you", "to", "and", "is", "it", "in", "me"),
    "1": ("said", "they", "come", "have", "was", "one", "he", "she", "my", "for", "are", "with", "this", "from"),
    "2": ("because", "could", "would", "again", "their", "should", "there", "what", "when", "where", "who", "why", "which", "about", "many"),
    "3": ("enough", "through", "thought", "always", "sometimes", "though", "finally", "together", "important", "different", "question", "answer"),
}
WORD_BANK = {
    "cvc": ("cat", "dog", "map", "sun", "bed", "pig", "hen", "top"),
    "ccvc": ("stop", "flag", "frog", "clap", "step", "slip", "plan"),
    "silent_e": ("cake", "cape", "home", "hope", "kite", "pine", "mule"),
    "digraph": ("ship", "shop", "chin", "chat", "thin", "fish", "duck"),
}
LONG_VOWELS = {"a": "long a", "e": "long e", "i": "long i",
               "o": "long o", "u": "long u"}


def possible_phonemes(grapheme: str) -> tuple[str, ...]:
    """Return possible sounds, not a pronunciation for a particular word."""
    try:
        return GRAPHEME_PHONEMES[grapheme.strip().lower()]
    except KeyError as exc:
        raise ValueError(f"Unknown grapheme: {grapheme!r}") from exc


def segment_graphemes(word: str) -> list[str]:
    """Heuristically segment spelling; context can require a different split."""
    word = word.strip().lower()
    if not word or not word.isascii() or not word.isalpha():
        raise ValueError("A word must contain only English letters.")
    parts = []
    i = 0
    while i < len(word):
        token = next(word[i:i + length] for length in (4, 3, 2, 1)
                     if len(word[i:i + length]) == length
                     and word[i:i + length] in GRAPHEME_PHONEMES)
        parts.append(token)
        i += len(token)
    return parts


def phonemes(word: str) -> list[str]:
    """Return sound labels for the supported, explicitly curated words."""
    normalized = word.strip().lower()
    if normalized not in {w for words in WORD_BANK.values() for w in words}:
        raise ValueError(f"No reviewed pronunciation for {word!r}.")
    graphemes = segment_graphemes(normalized)
    if normalized in WORD_BANK["silent_e"]:
        # Magic-e is represented by the vowel's sound; e has no sound box.
        return [LONG_VOWELS[g] if i == len(graphemes) - 3 else SOUNDS[g]
                for i, g in enumerate(graphemes[:-1])]
    return [SOUNDS[g] for g in graphemes]


def blend(graphemes: list[str]) -> str:
    """Blend spelling tiles into a word, after checking the word is supported."""
    word = "".join(graphemes).lower()
    phonemes(word)
    return word


def check_spelling(answer: str, target: str) -> tuple[bool, str]:
    answer, target = answer.strip().lower(), target.strip().lower()
    if answer == target:
        return True, "You spelled it!"
    if not answer:
        return False, "Try putting a letter in each box."
    for operation, start, end, _, _ in SequenceMatcher(None, target, answer, autojunk=False).get_opcodes():
        if operation == "replace":
            return False, f"Check the letter at position {start + 1}."
        if operation == "delete":
            return False, f"A letter is missing near position {start + 1}."
        if operation == "insert":
            return False, f"There is an extra letter near position {start + 1}."
    raise ValueError("Could not compare spellings")


def generate_word(pattern: str) -> str:
    if pattern not in WORD_BANK:
        raise ValueError(f"Unknown word pattern: {pattern}")
    return choice(WORD_BANK[pattern])
