import json
import tempfile
import unittest
from pathlib import Path

from curriculum import WORLDS
from learning import LearnerProfile
from phonics_engine import (WORD_BANK, blend, check_spelling, generate_word,
                            phonemes, segment_graphemes)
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


class GameTests(unittest.TestCase):
    def test_curriculum_question_integrity(self):
        for world in WORLDS:
            for lesson in world.lessons:
                self.assertEqual(len(lesson.questions), 3)
                for question in lesson.questions:
                    self.assertIn(question.answer, question.choices)
                    self.assertEqual(len(set(question.choices)), len(question.choices))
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


if __name__ == "__main__":
    unittest.main()
