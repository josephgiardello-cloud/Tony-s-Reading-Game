"""Small, explicit phonics model for the words used in the starter curriculum.

English spelling is not fully regular. Pronunciations are deliberately limited
to a reviewed word bank rather than guessing sounds for arbitrary words.
"""
from random import choice

SOUNDS = {
    "a": "short a", "b": "b", "c": "k", "d": "d", "e": "short e",
    "f": "f", "g": "g", "h": "h", "i": "short i", "j": "j",
    "k": "k", "l": "l", "m": "m", "n": "n", "o": "short o",
    "p": "p", "q": "k", "r": "r", "s": "s", "t": "t",
    "u": "short u", "v": "v", "w": "w", "x": "ks", "y": "y",
    "z": "z", "sh": "sh", "ch": "ch", "th": "unvoiced th",
    "wh": "w", "ck": "k", "ng": "ng",
}
DIGRAPHS = frozenset(("sh", "ch", "th", "wh", "ck", "ng"))
SIGHT_WORDS = {
    "K": ("a", "I", "the", "see", "like", "we", "you"),
    "1": ("said", "they", "come", "have", "was", "one"),
    "2": ("because", "could", "would", "again", "their"),
    "3": ("enough", "through", "thought", "always", "sometimes"),
}
WORD_BANK = {
    "cvc": ("cat", "dog", "map", "sun", "bed", "pig", "hen", "top"),
    "ccvc": ("stop", "flag", "frog", "clap", "step", "slip", "plan"),
    "silent_e": ("cake", "cape", "home", "hope", "kite", "pine", "mule"),
    "digraph": ("ship", "shop", "chin", "chat", "thin", "fish", "duck"),
}
LONG_VOWELS = {"a": "long a", "e": "long e", "i": "long i",
               "o": "long o", "u": "long u"}


def segment_graphemes(word: str) -> list[str]:
    """Split spelling into common graphemes, preserving a silent final e."""
    word = word.strip().lower()
    if not word or not word.isascii() or not word.isalpha():
        raise ValueError("A word must contain only English letters.")
    parts = []
    i = 0
    while i < len(word):
        pair = word[i:i + 2]
        if pair in DIGRAPHS:
            parts.append(pair)
            i += 2
        else:
            parts.append(word[i])
            i += 1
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
    return False, f"Not quite. The word is {target}. Look at each letter and try again."


def generate_word(pattern: str) -> str:
    if pattern not in WORD_BANK:
        raise ValueError(f"Unknown word pattern: {pattern}")
    return choice(WORD_BANK[pattern])
