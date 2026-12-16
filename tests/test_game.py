import json
import tempfile
import unittest
from pathlib import Path

from curriculum import WORLDS
from learning import LearnerProfile
from phonics_engine import (WORD_BANK, blend, check_spelling, generate_word,
                            phonemes, possible_phonemes, segment_graphemes)
from reading_adventure import make_activity
from storage import load_profile, save_profile


class PhonicsTests(unittest.TestCase):
    def test_segmentation_and_reviewed_sounds(self):
        self.assertEqual(segment_graphemes("ship"), ["sh", "i", "p"])
        self.assertEqual(phonemes("ship"), ["sh", "short i", "p"])
        self.assertEqual(phonemes("cake"), ["k", "long a", "k"])
        self.assertEqual(phonemes("stop"), ["s", "t", "short o", "p"])
        self.assertEqual(blend(["sh", "i", "p"]), "ship")
        for words in WORD_BANK.values():
            for word in words:
                self.assertEqual("".join(segment_graphemes(word)), word)
                self.assertTrue(phonemes(word))

    def test_rejects_unreviewed_pronunciations(self):
        with self.assertRaises(ValueError):
            phonemes("the")
        with self.assertRaises(ValueError):
            segment_graphemes("a-b")
        with self.assertRaises(ValueError):
            generate_word("unknown")

    def test_generators_and_spelling(self):
        for pattern, words in WORD_BANK.items():
            self.assertIn(generate_word(pattern), words)
        self.assertTrue(check_spelling(" CAT ", "cat")[0])
        self.assertFalse(check_spelling("cap", "cat")[0])

    def test_expanded_sounds_are_possibilities_not_guesses(self):
        self.assertEqual(segment_graphemes("night"), ["n", "igh", "t"])
        self.assertEqual(segment_graphemes("though"), ["th", "ough"])
        self.assertEqual(segment_graphemes("rain"), ["r", "ai", "n"])
        self.assertIn("voiced th", possible_phonemes("TH"))
        with self.assertRaises(ValueError):
            possible_phonemes("?")
        with self.assertRaises(ValueError):
            phonemes("rain")

    def test_spelling_feedback_identifies_error_without_revealing_word(self):
        for answer, clue in (("ct", "missing"), ("caat", "extra"), ("cap", "position")):
            correct, feedback = check_spelling(answer, "cat")
            self.assertFalse(correct)
            self.assertIn(clue, feedback)
            self.assertNotIn("cat", feedback)


class GameTests(unittest.TestCase):
    def test_curriculum_question_integrity(self):
        for world in WORLDS:
            for lesson in world.lessons:
                self.assertEqual(len(lesson.questions), 3)
                for question in lesson.questions:
                    if question.kind == "choice":
                        self.assertIn(question.answer, question.choices)
                        self.assertEqual(len(set(question.choices)), len(question.choices))
                    else:
                        self.assertEqual(question.kind, "spelling")
                        self.assertFalse(question.choices)
                    self.assertEqual(question.skill, lesson.skill)

    def test_story_evidence_stars_and_retry(self):
        profile = LearnerProfile()
        a = make_activity(profile, 0, 0, "story")
        wrong = next(c for c in a.question.choices if c != a.question.answer)
        self.assertFalse(a.answer(wrong))
        self.assertTrue(a.answer(a.question.answer))
        a.advance()
        a.hint()
        a.answer(a.question.answer)
        a.advance()
        a.answer(a.question.answer)
        a.advance()
        self.assertEqual(a.stage, "complete")
        self.assertEqual(profile.stars["K:0"], 1)
        evidence = profile.evidence[a.lesson.skill]
        self.assertEqual((evidence.correct, evidence.incorrect,
                          evidence.aided_correct, evidence.aided_incorrect), (1, 1, 2, 0))
        self.assertAlmostEqual(evidence.mastery, 2 / 3)

    def test_academy_guided_independent_and_no_story_stars(self):
        profile = LearnerProfile()
        a = make_activity(profile, 1, 0, "academy")
        self.assertEqual(a.stage_name, "Teaching")
        a.begin()
        self.assertEqual(a.stage_name, "Guided")
        a.answer(a.question.answer)
        a.advance()
        self.assertEqual(a.stage_name, "Independent")
        for _ in range(2):
            a.answer(a.question.answer)
            a.advance()
        evidence = profile.evidence[a.lesson.skill]
        self.assertEqual((evidence.aided_correct, evidence.correct), (1, 2))
        self.assertEqual(profile.stars, {})

    def test_save_round_trip_and_corruption(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            profile = LearnerProfile()
            profile.record("RF.K.3a", True, False)
            profile.award_stars("K:0", 3)
            save_profile(profile, path)
            self.assertEqual(load_profile(path), profile)
            path.write_text(json.dumps({"version": 1, "stars": {"K:0": -1},
                                        "evidence": {}}), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_profile(path)
            self.assertTrue(path.exists())

    def test_typed_spelling_evidence_and_existing_save_migration(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            original = {"version": 1, "evidence": {"RF.K.3a": {
                "correct": 3, "incorrect": 1, "aided_correct": 2, "aided_incorrect": 0}},
                "stars": {"K:0": 2}}
            path.write_text(json.dumps(original), encoding="utf-8")
            profile = load_profile(path)
            self.assertEqual(profile.evidence["RF.K.3a"].correct, 3)
            self.assertEqual(profile.history, [])
            profile.name, profile.grade = "Sam", "1"
            a = make_activity(profile, 1, 3, "story")
            with self.assertRaises(ValueError):
                a.answer("")
            self.assertEqual(profile.history, [])
            self.assertFalse(a.answer("stp"))
            self.assertIn("missing", a.feedback)
            self.assertTrue(a.answer(" STOP "))
            self.assertEqual([e.aided for e in profile.history], [False, True])
            self.assertEqual(profile.history[0].activity, "story:story_adventure:spelling")
            save_profile(profile, path)
            self.assertEqual(load_profile(path), profile)
            self.assertEqual(load_profile(path).stars["K:0"], 2)


if __name__ == "__main__":
    unittest.main()
