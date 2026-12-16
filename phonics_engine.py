"""Small, explicit phonics model for the words used in the starter curriculum.

English spelling is not fully regular. Pronunciations are deliberately limited
to a reviewed word bank rather than guessing sounds for arbitrary words.
"""
from random import Random, choice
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
# Each entry is individually reviewed. Uppercase codes mark reviewed sound
# variants; other codes are keys in SOUNDS. No pronunciation is inferred.
_REVIEWED = {
    "cvc": {
        "cat": "c a t", "sat": "s a t", "dog": "d o g", "map": "m a p", "sun": "s u n",
        "bed": "b e d", "pig": "p i g", "hen": "h e n", "top": "t o p",
        "hat": "h a t", "pan": "p a n", "red": "r e d", "net": "n e t",
        "sit": "s i t", "pin": "p i n", "hot": "h o t", "pot": "p o t",
        "cup": "c u p", "bug": "b u g", "mud": "m u d", "fin": "f i n",
        "jam": "j a m", "van": "v a n", "log": "l o g", "kid": "k i d",
        "box": "b o x",
        "run": "r u n", "fun": "f u n", "big": "b i g", "hop": "h o p",
        "pen": "p e n", "cap": "c a p",
    },
    "ccvc": {
        "stop": "s t o p", "flag": "f l a g", "frog": "f r o g",
        "clap": "c l a p", "step": "s t e p", "slip": "s l i p",
        "plan": "p l a n", "flat": "f l a t", "snap": "s n a p",
        "grab": "g r a b", "drip": "d r i p", "trip": "t r i p",
        "swim": "s w i m", "spot": "s p o t", "plug": "p l u g",
        "brag": "b r a g", "crab": "c r a b", "sled": "s l e d",
        "drum": "d r u m", "grin": "g r i n", "plum": "p l u m",
        "twin": "t w i n",
    },
    "cvcc": {
        "hand": "h a n d", "sand": "s a n d", "land": "l a n d",
        "tent": "t e n t", "nest": "n e s t", "best": "b e s t",
        "milk": "m i l k", "desk": "d e s k", "jump": "j u m p",
        "lamp": "l a m p", "camp": "c a m p", "belt": "b e l t",
        "must": "m u s t", "pond": "p o n d", "fast": "f a s t",
        "wind": "w i n d",
    },
    "short_word": {
        "at": "a t", "up": "u p",
    },
    "ccvcc": {
        "plant": "p l a n t", "crisp": "c r i s p",
    },
    "letter_patterns": {
        "cent": "s e n t", "gem": "j e m", "quit": "qu i t",
        "yet": "y e t", "fly": "f l I",
    },
    "inflectional": {
        "cats": "c a t s", "jumping": "j u m p i ng",
        "helped": "h e l p t", "played": "p l A d",
        "helping": "h e l p i ng",
    },
    "multisyllabic": {
        "sunset": "s u n s e t", "napkin": "n a p k i n",
        "raincoat": "r A n c O t", "sunshine": "s u n sh I n",
        "bedtime": "b e d t I m",
    },
    "silent_e": {
        "cake": "c A k", "cape": "c A p", "home": "h O m", "hope": "h O p",
        "kite": "k I t", "pine": "p I n", "mule": "m U l",
        "gate": "g A t", "name": "n A m", "lake": "l A k",
        "bike": "b I k", "hide": "h I d", "rope": "r O p",
        "nose": "n O z", "cube": "c U b",
        "bake": "b A k", "cute": "c U t", "time": "t I m",
        "ride": "r I d", "rose": "r O z",
    },
    "digraph": {
        "ship": "sh i p", "shop": "sh o p", "chin": "ch i n",
        "chat": "ch a t", "thin": "th i n", "fish": "f i sh",
        "duck": "d u ck", "shed": "sh e d", "shut": "sh u t",
        "chop": "ch o p", "chip": "ch i p", "bath": "b a th",
        "moth": "m o th", "rock": "r o ck", "ring": "r i ng",
        "much": "m u ch", "math": "m a th", "sing": "s i ng",
        "wing": "w i ng", "chick": "ch i ck", "cash": "c a sh",
        "rich": "r i ch", "chest": "ch e s t",
    },
    "vowel_team": {
        "rain": "r A n", "train": "t r A n", "snail": "s n A l",
        "mail": "m A l", "day": "d A", "play": "p l A",
        "seed": "s E d", "feet": "f E t", "green": "g r E n",
        "team": "t E m", "leaf": "l E f", "boat": "b O t",
        "road": "r O d", "goat": "g O t", "snow": "s n O",
        "light": "l I t", "night": "n I t", "bright": "b r I t",
        "tight": "t I t",
        "paint": "p A n t", "chain": "ch A n", "stay": "s t A",
        "sleep": "s l E p", "beach": "b E ch", "coast": "c O s t",
        "grow": "g r O", "cow": "c OW", "cloud": "c l ou d",
        "house": "h ou s", "coin": "c oi n", "boy": "b oy",
        "boil": "b oi l",
    },
    "r_controlled": {
        "car": "c ar", "park": "p ar k", "farm": "f ar m",
        "bird": "b ir d", "shirt": "sh ir t", "corn": "c or n",
        "fork": "f or k", "storm": "s t or m", "her": "h er",
        "fern": "f er n", "turn": "t ur n", "hurt": "h ur t",
    },
}
WORD_BANK = {pattern: tuple(words) for pattern, words in _REVIEWED.items()}
_SOUND_CODES = {**SOUNDS, "A": "long a", "E": "long e", "I": "long i",
                "O": "long o", "U": "long u", "OW": "ow"}
_SPELLING_PRINCIPLES = {
    "cvc": "Say each sound in order and listen for the middle vowel.",
    "ccvc": "Keep each consonant sound in the beginning blend.",
    "cvcc": "Keep each consonant sound in the ending blend.",
    "short_word": "Listen for a sound for each letter.",
    "ccvcc": "Keep each consonant sound in both blends.",
    "letter_patterns": "Check the letter's sound in this word; some letters have more than one sound.",
    "inflectional": "Keep the base word, then add the ending.",
    "multisyllabic": "Break the word into syllables and spell each part.",
    "silent_e": "The final e helps the earlier vowel say its long sound.",
    "digraph": "Keep the two-letter digraph together for one sound.",
    "vowel_team": "Keep the vowel team together; its sound depends on the word.",
    "r_controlled": "Keep the vowel and r together for their r-controlled sound.",
}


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
    for words in _REVIEWED.values():
        if normalized in words:
            return [_SOUND_CODES[code] for code in words[normalized].split()]
    raise ValueError(f"No reviewed pronunciation for {word!r}.")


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
        return False, _add_spelling_parts("Try putting a letter in each box.", target)
    reviewed = {word for words in WORD_BANK.values() for word in words}
    if answer in reviewed and target in reviewed:
        actual, expected = phonemes(answer), phonemes(target)
        if len(actual) == len(expected):
            differences = [(i, got, wanted) for i, (got, wanted) in
                           enumerate(zip(actual, expected), 1) if got != wanted]
            if len(differences) == 1:
                position, got, wanted = differences[0]
                return False, _add_spelling_parts(
                    f"Sound {position}: you used {got}; try {wanted}.", target)
    for operation, start, end, _, _ in SequenceMatcher(None, target, answer, autojunk=False).get_opcodes():
        if operation == "replace":
            return False, _add_spelling_parts(f"Check the letter at position {start + 1}.", target)
        if operation == "delete":
            return False, _add_spelling_parts(
                f"A letter is missing near position {start + 1}.", target)
        if operation == "insert":
            return False, _add_spelling_parts(
                f"There is an extra letter near position {start + 1}.", target)
    raise ValueError("Could not compare spellings")


def check_segmentation(answer: str, target: str) -> tuple[bool, str]:
    expected = phonemes(target)
    received = [part.strip().lower() for part in answer.split("|") if part.strip()]
    if received == expected:
        return True, "You found each sound."
    if len(received) != len(expected):
        return False, f"This word has {len(expected)} sounds. Use one sound in each box."
    position = next(i for i, (got, wanted) in enumerate(zip(received, expected), 1)
                    if got != wanted)
    return False, f"Box {position}: listen for /{expected[position - 1]}/."


def rhyming_words(target: str) -> tuple[str, ...]:
    expected = phonemes(target)
    if len(expected) < 2:
        return ()
    ending = tuple(expected[-2:])
    return tuple(sorted(
        word for words in WORD_BANK.values() for word in words
        if word != target and tuple(phonemes(word)[-2:]) == ending
    ))


def check_rhyme(answer: str, target: str) -> tuple[bool, str]:
    answer, target = answer.strip().lower(), target.strip().lower()
    if not answer:
        return False, "Say or type another word that rhymes."
    expected_words = rhyming_words(target)
    try:
        phonemes(answer)
    except ValueError:
        return False, "That word is not in the reviewed set yet. Try another word."
    if answer in expected_words:
        return True, f"{answer} rhymes with {target}."
    return False, "Try another reviewed word with the same vowel and ending sounds."


def _add_spelling_parts(message: str, target: str) -> str:
    pattern = next((name for name, words in _REVIEWED.items() if target in words), None)
    if pattern is None:
        return message
    parts = " | ".join(segment_graphemes(target))
    principle = _SPELLING_PRINCIPLES.get(pattern)
    feedback = f"{message} Correct spelling parts: {parts}."
    return f"{feedback} Phonics reminder: {principle}" if principle else feedback


def generate_word(pattern: str, rng: Random | None = None) -> str:
    if pattern not in WORD_BANK:
        raise ValueError(f"Unknown word pattern: {pattern}")
    return rng.choice(WORD_BANK[pattern]) if rng is not None else choice(WORD_BANK[pattern])
