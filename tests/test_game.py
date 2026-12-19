import copy
import json
import re
import tempfile
import unittest
from collections import Counter
from dataclasses import replace
from random import Random
from pathlib import Path

from curriculum import WORLDS, _load_supplemental, kindergarten, grade1, grade2, grade3
from datetime import datetime, timezone
from learning import (FluencyObservation, LearnerProfile, fluency_trend,
                      recommended_skill, remediation_skills,
                      cross_context_mastery, prerequisite_ready)
from placement import PlacementCheck
from phonics_engine import (SIGHT_WORDS, WORD_BANK, blend, check_rhyme, check_segmentation,
                            check_spelling, generate_word, phonemes,
                            possible_phonemes, rhyming_words, segment_graphemes)
from reading_adventure import (Activity, _constructed_response_matches,
                               _constructed_response_results,
                               _semantic_constructed_response_results,
                               lesson_items, lesson_progress, make_activity,
                               question_id, recommended_lesson)
from semantic_scoring import LocalNliScorer, NliScores
from storage import load_profile, save_profile
from curriculum.reading_collection import (
    TEXTS, paired_text_for_passage, text_for_passage, texts_for_grade,
)


class StructuredLessonTests(unittest.TestCase):
    def setUp(self):
        self.data = {"lessons": [{
            "grade": "K",
            "title": "Sample",
            "skill": "RL.K.1",
            "teaching": "Find a detail.",
            "adult_observation": "Ask the child to retell the story.",
            "questions": [
                {"prompt": f"Question {i}?", "choices": ["yes", "no", "maybe"],
                 "answer": "yes", "hint": "Look again."}
                for i in range(5)
            ],
        }]}

    def load(self, data):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "lessons.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            return _load_supplemental(path)

    def test_collection_and_reviewed_word_are_loaded(self):
        lesson = self.data["lessons"][0]
        lesson["questions"][0]["text_id"] = "K-1-rainy-picnic"
        lesson["questions"].append({
            "text_id": "K-1-rainy-picnic", "question_prompt": "What did Mia pack?"})
        lesson["questions"].append({"word": "cat", "hint": "Listen to each sound."})
        loaded = self.load(self.data)["K"][0]
        self.assertIn("Mia packed", loaded.questions[0].passage)
        self.assertEqual(loaded.questions[-2].prompt, "What did Mia pack?")
        self.assertEqual(loaded.questions[-2].answer, "a red ball")
        self.assertEqual(loaded.questions[-1].kind, "spelling")
        self.assertEqual(loaded.questions[-1].answer, "cat")
        self.assertIn(" ".join(f"/{sound}/" for sound in phonemes("cat")),
                      loaded.questions[-1].prompt)
        self.assertIn("retell", loaded.adult_observation)

    def test_adult_observation_is_optional(self):
        del self.data["lessons"][0]["adult_observation"]
        self.assertEqual(self.load(self.data)["K"][0].adult_observation, "")

    def test_supplemental_lessons_include_requested_grade_bands_and_activities(self):
        for world in WORLDS:
            additions = [lesson for lesson in world.lessons if lesson.adult_observation]
            with self.subTest(grade=world.grade):
                self.assertTrue(any(lesson.skill.startswith("W.") for lesson in additions))
                self.assertTrue(any(lesson.skill.startswith("SL.") for lesson in additions))
                self.assertTrue(any(lesson.skill.startswith(("RL.", "RI."))
                                    for lesson in additions))
        additions = [lesson for world in WORLDS for lesson in world.lessons
                     if lesson.adult_observation]
        self.assertTrue(any(text_for_passage(question.passage) is not None
                            for lesson in additions for question in lesson.questions
                            if question.passage))
        self.assertTrue(any(question.kind == "spelling"
                            for lesson in additions for question in lesson.questions))

    def test_rejects_bad_fields_answers_and_references(self):
        cases = []
        missing = copy.deepcopy(self.data)
        del missing["lessons"][0]["teaching"]
        cases.append(missing)
        bad_answer = copy.deepcopy(self.data)
        bad_answer["lessons"][0]["questions"][0]["answer"] = "unknown"
        cases.append(bad_answer)
        bad_text = copy.deepcopy(self.data)
        bad_text["lessons"][0]["questions"][0]["text_id"] = "G1-1-moon-owls"
        cases.append(bad_text)
        bad_word = copy.deepcopy(self.data)
        bad_word["lessons"][0]["questions"].append(
            {"word": "notareviewedword", "hint": "Listen."})
        cases.append(bad_word)
        bad_question = copy.deepcopy(self.data)
        bad_question["lessons"][0]["questions"].append(
            {"text_id": "K-1-rainy-picnic", "question_prompt": "Missing question?"})
        cases.append(bad_question)
        for data in cases:
            with self.subTest(data=data), self.assertRaises(ValueError):
                self.load(data)


class PhonicsTests(unittest.TestCase):
    class FakeNliScorer:
        def __init__(self, scores):
            self.scores = scores

        def score_pairs(self, pairs):
            return [
                self.scores.get(pair, NliScores(0.0, 0.0, 1.0))
                for pair in pairs
            ]

    def test_constructed_response_matches_required_phrases_and_plural_forms(self):
        self.assertTrue(_constructed_response_matches(
            "Dams slow water. A pond gives animals shelter!",
            "cause=dams slow water|dam slows water;effect=ponds give animals shelter"))
        self.assertTrue(_constructed_response_matches(
            "LIN's bridge sagged; she added TRIANGLES.",
            "problem=middle sagged|bridge sagged;change=she added triangles|added triangles"))
        self.assertTrue(_constructed_response_matches(
            "The cities grew.", "places=city"))
        self.assertFalse(_constructed_response_matches(
            "The citys grew.", "places=city"))

    def test_constructed_response_accepts_curated_paraphrases(self):
        lesson = next(
            lesson for world in WORLDS if world.grade == "3"
            for lesson in world.lessons
            if lesson.title == "Constructed reading responses"
        )
        bridge_question = next(
            question for question in lesson.questions
            if question.prompt == "Summarize Lin's problem and solution."
        )
        self.assertTrue(_constructed_response_matches(
            "The paper bridge dipped under a toy. She strengthened it with "
            "triangles, so the toy stayed on the bridge.",
            bridge_question.answer))
        beaver_question = next(
            question for question in lesson.questions
            if question.prompt == "Explain why the beaver dam changes the habitat."
        )
        self.assertTrue(_constructed_response_matches(
            "Dams hold back stream water and form ponds. Ponds provide animals "
            "with food and shelter.",
            beaver_question.answer))

    def test_semantic_entailment_accepts_an_unlisted_paraphrase(self):
        lesson = next(
            lesson for world in WORLDS if world.grade == "3"
            for lesson in world.lessons
            if lesson.title == "Constructed reading responses"
        )
        question = next(
            question for question in lesson.questions
            if question.prompt == "Identify evidence that the river project worked."
        )
        response = "The river project made fresh pools where fish can live."
        response_sentence = response.rstrip(".")
        fish_pool_claim = dict(question.semantic_claims)["new fish pools"]
        scorer = self.FakeNliScorer({
            (response_sentence, fish_pool_claim): NliScores(0.01, 0.98, 0.01),
        })

        matched, missing, source_conflict = _semantic_constructed_response_results(
            response, question.answer, question.passage,
            question.semantic_claims, scorer)

        self.assertEqual(matched, ("new fish pools",))
        self.assertEqual(
            missing, ("slower erosion",))
        self.assertFalse(source_conflict)

    def test_missing_local_model_reports_explicit_setup_command(self):
        with tempfile.TemporaryDirectory() as model_directory:
            scorer = LocalNliScorer(Path(model_directory))
            with self.assertRaisesRegex(
                    FileNotFoundError, "python -m tools.download_semantic_model"):
                scorer.score_pairs([("A premise.", "A hypothesis.")])

    def test_activity_discloses_phrase_fallback_when_model_is_missing(self):
        world_index = next(index for index, world in enumerate(WORLDS)
                           if world.grade == "3")
        world = WORLDS[world_index]
        lesson_index = next(index for index, lesson in enumerate(world.lessons)
                            if lesson.title == "Constructed reading responses")
        question = next(
            question for question in world.lessons[lesson_index].questions
            if question.prompt == "Summarize Lin's problem and solution."
        )
        with tempfile.TemporaryDirectory() as model_directory:
            activity = make_activity(
                LearnerProfile(), world_index, lesson_index, "story",
                semantic_scorer=LocalNliScorer(Path(model_directory)))
            activity.questions = (question,)
            response = (
                "The middle sagged under the toy. She added folded triangles. "
                "The bridge held the toy."
            )

            self.assertTrue(activity.answer(response))
            self.assertIn("using phrase checks", activity.feedback)

    def test_semantic_contradiction_with_passage_blocks_response(self):
        lesson = next(
            lesson for world in WORLDS if world.grade == "3"
            for lesson in world.lessons
            if lesson.title == "Constructed reading responses"
        )
        question = next(
            question for question in lesson.questions
            if question.prompt == "Summarize Lin's problem and solution."
        )
        response = "The bridge stayed straight under the toy."
        response_sentence = response.rstrip(".")
        scorer = self.FakeNliScorer({
            (question.passage, response_sentence): NliScores(0.98, 0.01, 0.01),
        })

        matched, missing, source_conflict = _semantic_constructed_response_results(
            response, question.answer, question.passage,
            question.semantic_claims, scorer)

        self.assertFalse(matched)
        self.assertEqual(len(missing), 3)
        self.assertTrue(source_conflict)

    def test_constructed_response_requires_each_phrase_group(self):
        self.assertFalse(_constructed_response_matches(
            "The online bridge used triangles.",
            "problem=middle sagged|bridge sagged;change=she added triangles|added triangles"))
        self.assertFalse(_constructed_response_matches(
            "The bridge did not sag, triangles did not help, and the toy fell.",
            "problem=middle sagged|bridge sagged;change=she added triangles|added triangles;result=bridge held the toy|held the toy"))
        self.assertFalse(_constructed_response_matches(
            "Dams slow water.", "cause=dams slow water;effect=ponds give animals shelter"))
        self.assertFalse(_constructed_response_matches(
            "The middle. Sagged under a toy.",
            "problem=middle sagged"))
        with self.assertRaisesRegex(ValueError, "rubric criteria"):
            _constructed_response_matches("Any response", "key phrase|")

    def test_explicit_contradiction_disqualifies_a_matched_criterion(self):
        lesson = next(
            lesson for world in WORLDS if world.grade == "3"
            for lesson in world.lessons
            if lesson.title == "Constructed reading responses"
        )
        question = next(
            question for question in lesson.questions
            if question.prompt == "Summarize Lin's problem and solution."
        )
        matched, missing = _constructed_response_results(
            "The bridge sagged. She added triangles. The bridge held the toy, "
            "but it fell off the bridge.",
            question.answer)
        self.assertEqual(matched, ("the problem", "the change"))
        self.assertEqual(missing, ("the result",))

    def test_curated_contradictions_disqualify_only_the_conflicting_criterion(self):
        lesson = next(
            lesson for world in WORLDS if world.grade == "3"
            for lesson in world.lessons
            if lesson.title == "Constructed reading responses"
        )
        conflicts = {
            "Summarize Lin's problem and solution.": (
                "The bridge did not sag.", "the problem"),
            "Explain why the beaver dam changes the habitat.": (
                "Dams do not slow water.", "what the water does"),
            "Identify evidence that the river project worked.": (
                "Erosion increased.", "slower erosion"),
            "Explain how plate movement may cause an earthquake.": (
                "The plates did not move.", "plate movement"),
            "Summarize the photograph text.": (
                "Researchers do not compare sources.", "source comparison"),
            "Give one text detail that supports the central idea about beavers.": (
                "Animals do not use ponds.", "the animal benefit"),
            "Retell the river project in two sentences.": (
                "Erosion increased.", "slower erosion"),
        }
        for question in lesson.questions:
            criteria = tuple(
                group.partition("=")[0].strip()
                for group in question.answer.split(";")
            )
            self.assertEqual(
                tuple(label for label, _ in question.semantic_claims), criteria)
            if question.prompt == "Explain the theme of Lin's story.":
                response = (
                    "Practice helps. Lin tested a bridge. The revised bridge "
                    "held the toy, but the toy fell off the bridge."
                )
                conflicting_label = "the result"
            else:
                conflicting_claim, conflicting_label = conflicts[question.prompt]
                response = question.passage + " " + conflicting_claim
            with self.subTest(prompt=question.prompt):
                matched, missing = _constructed_response_results(
                    response, question.answer)
                self.assertIn(conflicting_label, missing)
                self.assertTrue(all(
                    label in matched
                    for label in (
                        group.partition("=")[0].strip()
                        for group in question.answer.split(";")
                        if group.partition("=")[0].strip() != conflicting_label
                    )
                ))

    def test_partial_constructed_response_identifies_missing_criteria(self):
        matched, missing = _constructed_response_results(
            "The middle sagged.",
            "the problem=middle sagged|bridge sagged;"
            "the change=added triangles;the result=bridge held the toy")
        self.assertEqual(matched, ("the problem",))
        self.assertEqual(missing, ("the change", "the result"))

    def test_constructed_rubrics_match_their_source_passages(self):
        lesson = next(
            lesson for world in WORLDS if world.grade == "3"
            for lesson in world.lessons
            if lesson.title == "Constructed reading responses"
        )
        for question in lesson.questions:
            if question.prompt == "Explain the theme of Lin's story.":
                self.assertTrue(_constructed_response_matches(
                    "Practice and revision help. Lin tested a bridge, then "
                    "revised it. The revised bridge held the toy.",
                    question.answer))
            else:
                with self.subTest(prompt=question.prompt):
                    self.assertTrue(_constructed_response_matches(
                        question.passage, question.answer))

    def test_constructed_feedback_identifies_missing_idea_groups(self):
        world_index = next(index for index, world in enumerate(WORLDS)
                               if world.grade == "3")
        world = WORLDS[world_index]
        lesson_index = next(index for index, lesson in enumerate(world.lessons)
                                if lesson.title == "Constructed reading responses")
        question = next(
            question for question in world.lessons[lesson_index].questions
            if question.prompt == "Summarize Lin's problem and solution."
        )
        activity = make_activity(
            LearnerProfile(), world_index, lesson_index, "story", rng=Random(4))
        activity.questions = (question,)
        activity.index = 0
        self.assertFalse(activity.answer("The middle sagged."))
        self.assertIn("1 of 3 ideas", activity.feedback)
        self.assertIn("the change", activity.feedback)
        self.assertIn("the result", activity.feedback)

    def test_constructed_response_enforces_required_sentence_count(self):
        world_index = next(index for index, world in enumerate(WORLDS)
                           if world.grade == "3")
        world = WORLDS[world_index]
        lesson_index = next(index for index, lesson in enumerate(world.lessons)
                            if lesson.title == "Constructed reading responses")
        lesson = world.lessons[lesson_index]
        question = next(
            question for question in lesson.questions
            if question.prompt == "Retell the river project in two sentences."
        )
        self.assertEqual(question.minimum_response_sentences, 2)

        one_sentence = (
            "Moving water carried soil away, engineers restored bends, "
            "engineers added stones, erosion slowed, and fish pools formed."
        )
        activity = make_activity(
            LearnerProfile(), world_index, lesson_index, "story", rng=Random(4))
        activity.questions = (question,)
        self.assertFalse(activity.answer(one_sentence))
        self.assertIn("at least 2 sentences", activity.feedback)

        two_sentences = (
            "Moving water carried soil away, and engineers restored bends. "
            "Engineers added stones, erosion slowed, and fish pools formed."
        )
        activity = make_activity(
            LearnerProfile(), world_index, lesson_index, "story", rng=Random(4))
        activity.questions = (question,)
        self.assertTrue(activity.answer(two_sentences))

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
            phonemes("bread")

    def test_expanded_reviewed_pronunciations(self):
        examples = {
            "cat": ["k", "short a", "t"],
            "sat": ["s", "short a", "t"],
            "frog": ["f", "r", "short o", "g"],
            "lamp": ["l", "short a", "m", "p"],
            "nose": ["n", "long o", "z"],
            "ring": ["r", "short i", "ng"],
            "rain": ["r", "long a", "n"],
            "seed": ["s", "long e", "d"],
            "boat": ["b", "long o", "t"],
            "snow": ["s", "n", "long o"],
            "cent": ["s", "short e", "n", "t"],
            "cow": ["k", "ow"],
            "coin": ["k", "oy", "n"],
        }
        for word, sounds in examples.items():
            with self.subTest(word=word):
                self.assertEqual(phonemes(word), sounds)
        for pattern in ("cvc", "ccvc", "cvcc", "silent_e", "digraph", "vowel_team"):
            self.assertGreaterEqual(len(WORD_BANK[pattern]), 10)
        self.assertGreaterEqual(len(WORD_BANK["r_controlled"]), 10)
        for word in WORD_BANK["r_controlled"]:
            self.assertTrue(phonemes(word))
            self.assertEqual("".join(segment_graphemes(word)), word)

    def test_expanded_words_have_reviewed_sounds(self):
        examples = {
            "fox": ["f", "short o", "k", "s"],
            "box": ["b", "short o", "k", "s"],
            "snip": ["s", "n", "short i", "p"],
            "basket": ["b", "short a", "s", "k", "short i", "t"],
            "tail": ["t", "long a", "l"],
        }
        for word, sounds in examples.items():
            with self.subTest(word=word):
                self.assertEqual(phonemes(word), sounds)

    def test_spelling_feedback_identifies_error_without_revealing_word(self):
        for answer, clue in (("ct", "missing"), ("caat", "extra"), ("caz", "position")):
            correct, feedback = check_spelling(answer, "cat")
            self.assertFalse(correct)
            self.assertIn(clue, feedback)
            self.assertNotIn("cat", feedback)
            self.assertIn("Correct spelling parts: c | a | t.", feedback)
        self.assertIn("Sound 3", check_spelling("cap", "cat")[1])

    def test_spelling_feedback_includes_pattern_reminder(self):
        correct, feedback = check_spelling("helping", "jumping")
        self.assertFalse(correct)
        self.assertIn("Correct spelling parts: j | u | m | p | i | ng.", feedback)
        self.assertIn("Phonics reminder: Keep the base word, then add the ending.", feedback)

    def test_sound_feedback_only_uses_reviewed_words(self):
        correct, message = check_spelling("pan", "pin")
        self.assertFalse(correct)
        self.assertIn("Sound 2", message)
        self.assertIn("short a", message)
        self.assertIn("short i", message)
        self.assertNotIn("Sound", check_spelling("pon", "pin")[1])
        self.assertNotIn("Sound", check_spelling("pan", "sand")[1])

    def test_sound_segmentation_checks_order_and_box_count(self):
        self.assertTrue(check_segmentation("K | short a | T", "cat")[0])
        correct, message = check_segmentation("k | t | short a", "cat")
        self.assertFalse(correct)
        self.assertIn("Box 2", message)
        self.assertIn("short a", message)
        correct, message = check_segmentation("k | short a", "cat")
        self.assertFalse(correct)
        self.assertIn("3 sounds", message)

    def test_rhyme_production_uses_only_reviewed_words(self):
        self.assertTrue(check_rhyme("pen", "hen")[0])
        self.assertIn("not in the reviewed set", check_rhyme("bread", "hen")[1])
        self.assertFalse(check_rhyme("hen", "hen")[0])
        self.assertTrue(rhyming_words("map"))


class GameTests(unittest.TestCase):
    def test_writing_choice_miss_does_not_create_reading_misconception(self):
        lesson = next(lesson for world in WORLDS if world.grade == "1"
                      for lesson in world.lessons
                      if lesson.title == "Plan and Write Events in Order")
        question = next(question for question in lesson.questions
                        if "first" in question.prompt.lower())
        profile = LearnerProfile()
        activity = Activity(lesson, "1:writing", "story", profile)
        activity.questions = (question,)
        wrong = next(choice for choice in question.choices if choice != question.answer)
        self.assertFalse(activity.answer(wrong))
        self.assertEqual(profile.evidence[lesson.skill].incorrect, 1)
        self.assertEqual(profile.misconceptions, {})
        self.assertIn(question_id(question), profile.retry_items["1:writing"])

    def test_choice_hints_do_not_repeat_unstated_answers(self):
        for world in WORLDS:
            for lesson in world.lessons:
                for question in lesson.questions:
                    answer = question.answer
                    if question.kind != "choice" or not answer.isalpha() or len(answer) < 4:
                        continue
                    pattern = r"(?<!\w)" + re.escape(answer) + r"(?!\w)"
                    if re.search(pattern, question.prompt, re.IGNORECASE):
                        continue
                    with self.subTest(grade=world.grade, prompt=question.prompt):
                        self.assertIsNone(re.search(pattern, question.hint, re.IGNORECASE))

    def test_practice_identity_ignores_hint_and_choice_order(self):
        lesson = WORLDS[0].lessons[0]
        question = lesson.questions[0]
        self.assertEqual(question_id(question), question_id(
            replace(question, hint="A different hint", choices=tuple(reversed(question.choices)))))
        self.assertNotEqual(question_id(question), question_id(replace(question, answer="different")))
        template = next(q for q in lesson.questions if q.generator)
        activity = Activity(lesson, "K:0", "story", LearnerProfile(), rng=Random(1))
        generated = activity._generate_question(template, target="cat")
        self.assertEqual(question_id(template, "cat"), question_id(generated))
        self.assertNotEqual(question_id(template, "cat"), question_id(template, "sun"))
        constructed = next(
            question for world in WORLDS if world.grade == "3"
            for lesson in world.lessons for question in lesson.questions
            if question.kind == "constructed"
        )
        self.assertNotEqual(
            question_id(constructed),
            question_id(replace(
                constructed,
                semantic_claims=constructed.semantic_claims + (("extra", "claim"),),
            )),
        )

    def test_first_try_progress_retries_and_survives_reload(self):
        lesson = WORLDS[1].lessons[4]
        profile = LearnerProfile()
        activity = Activity(lesson, "1:4", "story", profile, rng=Random(1))
        question = activity.question
        missed = question_id(question)
        wrong = next(choice for choice in question.choices if choice != question.answer)
        self.assertFalse(activity.answer(wrong))
        self.assertTrue(activity.answer(question.answer))
        self.assertNotIn(missed, profile.completed_items.get("1:4", set()))
        self.assertEqual(profile.retry_items["1:4"], {missed})
        activity.advance()
        self.assertTrue(activity.unscored_review)
        activity.skip()
        activity.advance()
        while activity.stage == "question":
            activity.hint()
            self.assertTrue(activity.answer(activity.question.answer))
            activity.advance()
        already_done = set(profile.completed_items["1:4"])
        self.assertEqual(len(already_done), 4)

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            save_profile(profile, path)
            restored = load_profile(path)
        retry = Activity(lesson, "1:4", "academy", restored, rng=Random(2))
        self.assertIn(missed, {question_id(q) for q in retry.questions})
        self.assertFalse(already_done & {question_id(q) for q in retry.questions})
        retry.begin()
        retry.index = next(i for i, q in enumerate(retry.questions) if question_id(q) == missed)
        retry.hint()
        self.assertTrue(retry.answer(retry.question.answer))
        self.assertIn(missed, restored.completed_items["1:4"])
        self.assertNotIn("1:4", restored.retry_items)

    def test_skipped_question_returns_until_first_try_success(self):
        profile = LearnerProfile()
        lesson = WORLDS[1].lessons[4]
        activity = Activity(lesson, "1:4", "story", profile, rng=Random(3))
        skipped = question_id(activity.question)
        activity.skip()
        self.assertIn(skipped, profile.retry_items["1:4"])
        self.assertEqual(profile.history, [])
        again = Activity(lesson, "1:4", "story", profile, rng=Random(4))
        self.assertIn(skipped, {question_id(q) for q in again.questions})

    def test_all_generated_variants_finish_without_repeating_completed_items(self):
        lesson = next(lesson for lesson in WORLDS[2].lessons
                      if lesson.title == "Complex vowel teams")
        profile = LearnerProfile()
        lesson_id = "2:10"
        total = len(lesson_items(lesson))
        seen = set()
        for seed in range(total):
            activity = Activity(lesson, lesson_id, "story", profile, rng=Random(seed))
            current = {question_id(question) for question in activity.questions}
            self.assertEqual(len(current), activity.question_count)
            self.assertFalse(current & seen)
            seen.update(current)
            while activity.stage == "question":
                question = activity.question
                answer = (" | ".join(phonemes(question.answer))
                          if question.kind == "segmenting" else question.answer)
                self.assertTrue(activity.answer(answer))
                activity.advance()
            if lesson_progress(profile, lesson_id, lesson) == (total, total):
                break
        self.assertEqual(lesson_progress(profile, lesson_id, lesson), (total, total))
        self.assertEqual(len(seen), total)
        review = Activity(lesson, lesson_id, "story", profile, rng=Random(1))
        self.assertTrue({question_id(q) for q in review.questions} <= seen)
        wrong = next(c for c in review.question.choices if c != review.question.answer) \
            if review.question.kind == "choice" else "wrong"
        self.assertFalse(review.answer(wrong))
        self.assertEqual(lesson_progress(profile, lesson_id, lesson), (total, total))
        self.assertNotIn(lesson_id, profile.retry_items)

    def test_recommendations_skip_completed_lessons_and_finish_grade(self):
        world = WORLDS[0]
        profile = LearnerProfile()
        for index, lesson in enumerate(world.lessons):
            self.assertEqual(recommended_lesson(profile, world), index)
            lesson_id = f"{world.grade}:{index}"
            profile.completed_items[lesson_id] = {item_id for _, _, item_id in lesson_items(lesson)}
        profile.placement[world.grade] = 0
        self.assertIsNone(recommended_lesson(profile, world))

    def test_recommendation_continues_last_unfinished_selected_lesson(self):
        world = WORLDS[1]
        profile = LearnerProfile(active_lessons={"1": 7})
        self.assertEqual(recommended_lesson(profile, world), 7)
        profile.placement["1"] = 12
        self.assertEqual(recommended_lesson(profile, world), 12)
        del profile.placement["1"]
        profile.completed_items["1:7"] = {
            item_id for _, _, item_id in lesson_items(world.lessons[7])}
        self.assertEqual(recommended_lesson(profile, world), 0)

    def test_choice_answer_positions_are_balanced_across_curriculum(self):
        profile = LearnerProfile()
        rng = Random(20261216)
        positions_by_grade = {}
        choices_by_grade = Counter()
        for world in WORLDS:
            positions = positions_by_grade.setdefault(world.grade, Counter())
            for lesson_index, lesson in enumerate(world.lessons):
                activity = Activity(lesson, f"{world.grade}:{lesson_index}",
                                    "story", profile, rng=rng)
                for question in activity.questions:
                    if question.kind == "choice":
                        self.assertEqual(set(activity.display_choices),
                                         set(question.choices))
                        positions[activity.display_choices.index(question.answer)] += 1
                        choices_by_grade[world.grade] += 1
                    answer = question.answer
                    if question.kind == "segmenting":
                        answer = " | ".join(phonemes(answer))
                    elif question.kind == "rhyme":
                        answer = rhyming_words(answer)[0]
                    elif question.kind == "constructed":
                        answer = question.passage
                        if question.prompt == "Explain the theme of Lin's story.":
                            answer = ("Practice and revision help. Lin tested a "
                                      "bridge, then revised it. The revised bridge "
                                      "held the toy.")
                    self.assertTrue(activity.answer(answer))
                    activity.advance()

        for world in WORLDS:
            positions = positions_by_grade[world.grade]
            total = sum(positions.values())
            expected = total / 3
            tolerance = max(8, total * 0.2)
            self.assertEqual(total, choices_by_grade[world.grade])
            self.assertTrue(all(abs(positions[index] - expected) <= tolerance
                                for index in range(3)), positions)

    def test_wrong_choice_shows_targeted_hint_before_retry(self):
        profile = LearnerProfile()
        activity = make_activity(profile, 0, 0, "story", rng=Random(0))
        question = activity.question
        wrong = next(choice for choice in question.choices if choice != question.answer)
        displayed_choices = activity.display_choices

        self.assertFalse(activity.answer(wrong))
        self.assertIn(f"Hint: {question.hint}", activity.feedback)
        self.assertEqual(activity.display_choices, displayed_choices)
        self.assertTrue(activity.answer(question.answer))
        self.assertEqual([attempt.aided for attempt in profile.history], [False, True])

    def test_recommendation_uses_practiced_mastery_then_unseen_skills(self):
        profile = LearnerProfile()
        for _ in range(3):
            profile.record("weak", False, False)
            profile.record("ready", True, False)
        self.assertEqual(
            recommended_skill(("ready", "weak", "unseen"), profile.evidence),
            "weak")

        for _ in range(12):
            profile.record("weak", True, False)
        self.assertTrue(profile.evidence["weak"].ready)
        self.assertEqual(
            recommended_skill(("ready", "weak", "unseen"), profile.evidence),
            "unseen")

        for _ in range(3):
            profile.record("unseen", True, False)
        self.assertEqual(
            recommended_skill(("ready", "weak", "unseen"), profile.evidence),
            "weak")

    def test_placement_check_uses_first_unproven_probe(self):
        for world in WORLDS:
            for first_unproven in range(4):
                for skipped in (False, True):
                    with self.subTest(grade=world.grade, index=first_unproven, skipped=skipped):
                        check = PlacementCheck(world, rng=Random(3))
                        with self.assertRaises(ValueError):
                            check.suggestion()
                        for index in range(len(check.probes)):
                            question = check.question
                            self.assertEqual(set(check.choices), set(question.choices))
                            if index == first_unproven:
                                answer = (None if skipped else next(
                                    choice for choice in question.choices
                                    if choice != question.answer))
                            else:
                                answer = question.answer
                            check.answer(answer)
                        self.assertEqual(check.suggestion(), check.probes[first_unproven][0])
                        with self.assertRaises(ValueError):
                            check.answer(None)

    def test_placement_check_handles_all_correct_all_skipped_and_invalid_answers(self):
        for world in WORLDS:
            with self.subTest(grade=world.grade):
                check = PlacementCheck(world, rng=Random(1))
                with self.assertRaises(ValueError):
                    check.answer("not a choice")
                self.assertEqual(check.results, [])
                for _ in check.probes:
                    check.answer(check.question.answer)
                self.assertEqual(check.suggestion(), check.probes[-1][0])
                check = PlacementCheck(world, rng=Random(1))
                for _ in check.probes:
                    check.answer(None)
                self.assertIsNone(check.suggestion())

    def test_existing_lesson_ids_still_point_to_same_lessons(self):
        for world, module in zip(WORLDS, (kindergarten, grade1, grade2, grade3)):
            titles = tuple(lesson[0] for lesson in module.LESSONS)
            self.assertEqual(tuple(lesson.title for lesson in world.lessons[:len(titles)]), titles)

    def test_curriculum_question_integrity(self):
        for world in WORLDS:
            self.assertGreaterEqual(len(world.lessons), 10)
            for lesson in world.lessons:
                self.assertGreaterEqual(len(lesson.questions), 5)
                for question in lesson.questions:
                    if question.kind == "generated":
                        self.assertTrue(question.generator)
                        self.assertIn(question.pattern, WORD_BANK)
                        self.assertFalse(question.choices)
                    elif question.kind == "choice":
                        self.assertIn(question.answer, question.choices)
                        self.assertEqual(len(set(question.choices)), len(question.choices))
                    elif question.kind == "spelling":
                        self.assertEqual(question.kind, "spelling")
                        self.assertFalse(question.choices)
                        self.assertTrue(phonemes(question.answer))
                    elif question.kind == "segmenting":
                        self.assertEqual(question.kind, "segmenting")
                        self.assertFalse(question.choices)
                        self.assertTrue(question.tiles)
                        self.assertTrue(phonemes(question.answer))
                    elif question.kind == "constructed":
                        self.assertFalse(question.choices)
                        self.assertTrue(question.answer)
                    else:
                        self.assertEqual(question.kind, "rhyme")
                        self.assertFalse(question.choices)
                        self.assertTrue(rhyming_words(question.answer))
                    self.assertEqual(question.skill, lesson.skill)

    def test_lessons_randomize_five_questions_from_candidate_banks(self):
        lesson = next(lesson for lesson in WORLDS[0].lessons
                      if lesson.title == "Rhymes and beats")
        first = Activity(lesson, "K:1", "story", LearnerProfile(), rng=Random(1))
        second = Activity(lesson, "K:1", "story", LearnerProfile(), rng=Random(2))
        self.assertEqual(first.question_count, 5)
        self.assertEqual(second.question_count, 5)
        self.assertEqual(len(set(first.questions)), 5)
        self.assertNotEqual(first.questions, second.questions)
        self.assertGreaterEqual(len(lesson.questions), 8)

    def test_expanded_lesson_banks_reach_gameplay_on_replay(self):
        for world in WORLDS:
            for index, lesson in enumerate(world.lessons):
                with self.subTest(grade=world.grade, lesson=lesson.title):
                    self.assertGreaterEqual(len(lesson.questions), 8)
                    observed = set()
                    for seed in range(32):
                        activity = make_activity(
                            LearnerProfile(), WORLDS.index(world), index,
                            "story", rng=Random(seed))
                        observed.update((q.prompt, q.answer, q.passage)
                                        for q in activity.questions)
                    self.assertGreaterEqual(len(observed), 8)

    def test_generated_activity_items_use_reviewed_words_and_valid_distractors(self):
        specs = (
            ("K", "Letter sounds", {"initial_sound": "cvc"}),
            ("1", "Consonant blends", {"initial_blend": "ccvc"}),
            ("2", "Complex vowel teams", {
                "vowel_team": "vowel_team", "spelling": "vowel_team",
                "segmenting": "vowel_team",
            }),
            ("3", "Multisyllabic decoding", {
                "multisyllabic": "multisyllabic", "spelling": "multisyllabic",
                "segmenting": "multisyllabic",
            }),
        )
        for grade, title, patterns in specs:
            world = next(world for world in WORLDS if world.grade == grade)
            lesson = next(lesson for lesson in world.lessons if lesson.title == title)
            targets = {generator: set() for generator in patterns}
            for seed in range(12):
                activity = Activity(lesson, f"{world.grade}:generated", "story",
                                    LearnerProfile(), rng=Random(seed))
                generated = [q for q in activity.questions if q.generator]
                self.assertEqual({q.generator for q in generated}, set(patterns))
                for question in generated:
                    pattern = patterns[question.generator]
                    targets[question.generator].add(question.answer)
                    self.assertIn(question.answer, WORD_BANK[pattern])
                    self.assertTrue(phonemes(question.answer))
                    if question.generator == "spelling":
                        sounds = " ".join(
                            f"/{sound}/" for sound in phonemes(question.answer))
                        self.assertEqual(question.kind, "spelling")
                        self.assertFalse(question.choices)
                        self.assertIn(sounds, question.prompt)
                        activity.index = activity.questions.index(question)
                        self.assertTrue(activity.answer(question.answer))
                        continue
                    if question.generator == "segmenting":
                        self.assertEqual(question.kind, "segmenting")
                        self.assertFalse(question.choices)
                        self.assertIn(question.answer, question.prompt)
                        self.assertFalse(
                            Counter(phonemes(question.answer)) - Counter(question.tiles))
                        self.assertEqual(
                            sum((Counter(question.tiles) -
                                 Counter(phonemes(question.answer))).values()), 2)
                        continue

                    self.assertEqual(question.kind, "choice")
                    self.assertIn(question.answer, question.choices)
                    self.assertEqual(len(question.choices), 3)
                    self.assertEqual(len(set(question.choices)), 3)
                    distractors = set(question.choices) - {question.answer}
                    if question.generator == "initial_sound":
                        sound = phonemes(question.answer)[0]
                        self.assertIn(f"/{sound}/", question.prompt)
                        self.assertTrue(all(phonemes(word)[0] != sound
                                            for word in distractors))
                    elif question.generator == "initial_blend":
                        blend = tuple(phonemes(question.answer)[:2])
                        self.assertIn(f"/{blend[0]}/ /{blend[1]}/", question.prompt)
                        self.assertTrue(all(tuple(phonemes(word)[:2]) != blend
                                            for word in distractors))
            for generator_targets in targets.values():
                self.assertGreater(len(generator_targets), 1)

    def test_kindergarten_generated_questions_show_real_words_and_clear_language(self):
        lesson = WORLDS[0].lessons[0]
        activity = Activity(lesson, "K:0", "story", LearnerProfile(), rng=Random(1))
        template = next(q for q in lesson.questions if q.generator == "initial_sound")
        for word in WORD_BANK["cvc"]:
            with self.subTest(word=word):
                question = activity._generate_question(template, target=word)
                sound = phonemes(word)[0]
                self.assertIn(f"/{sound}/", question.prompt)
                self.assertNotIn("CVC", question.prompt)
                self.assertNotIn("reviewed", question.prompt)
                self.assertIn(word, question.choices)
                self.assertTrue(set(question.choices).issubset(WORD_BANK["cvc"]))
                self.assertEqual(sum(phonemes(choice)[0] == sound for choice in question.choices), 1)
                self.assertNotIn("{", question.prompt)

    def test_generated_vowel_team_spelling_provides_the_spelling_clue(self):
        lesson = next(lesson for lesson in WORLDS[2].lessons
                      if lesson.title == "Complex vowel teams")
        activity = Activity(lesson, "2:10", "story", LearnerProfile(), rng=Random(1))
        template = next(q for q in lesson.questions if q.generator == "spelling")
        for word, team in (("mail", "ai"), ("tail", "ai"), ("week", "ee"),
                           ("right", "igh"), ("night", "igh"),
                           ("soap", "oa"), ("cow", "ow")):
            with self.subTest(word=word):
                question = activity._generate_question(template, target=word)
                self.assertEqual(question.answer, word)
                self.assertIn(f"Use {team}.", question.prompt)
                if word == "night":
                    self.assertIn("Not day.", question.prompt)
                elif word == "right":
                    self.assertIn("Not left.", question.prompt)

    def test_skipping_after_a_wrong_answer_describes_recorded_evidence(self):
        profile = LearnerProfile()
        activity = Activity(WORLDS[0].lessons[0], "K:0", "story", profile, rng=Random(0))
        wrong = next(choice for choice in activity.question.choices
                     if choice != activity.question.answer)
        self.assertFalse(activity.answer(wrong))
        activity.skip()
        self.assertEqual(len(profile.history), 1)
        self.assertFalse(profile.history[0].correct)
        self.assertIn("No additional", activity.feedback)

    def test_previously_repeated_curriculum_prompts_are_distinct(self):
        k_rhymes = next(lesson for lesson in WORLDS[0].lessons
                        if lesson.title == "Rhymes and beats")
        grade3_syllables = next(lesson for lesson in WORLDS[3].lessons
                                if lesson.title == "Syllable types")
        for lesson in (k_rhymes, grade3_syllables):
            prompts = [question.prompt for question in lesson.questions]
            self.assertEqual(len(prompts), len(set(prompts)))

    def test_encoding_lessons_use_reviewed_typed_targets(self):
        lessons_by_grade = {
            world.grade: {lesson.title: lesson for lesson in world.lessons}
            for world in WORLDS
        }
        targets = {
            ("K", "Letter names"): {"cent", "gem", "fly"},
            ("1", "Common vowel teams"): {"day", "team", "boat"},
            ("1", "Inflectional endings"): {"jumping", "helped"},
            ("3", "Spell multisyllabic words"): {
                "sunset", "raincoat", "bedtime", "sunshine", "napkin",
            },
        }
        for (grade, title), expected in targets.items():
            lesson = lessons_by_grade[grade][title]
            typed = {question.answer for question in lesson.questions
                     if question.kind == "spelling"}
            self.assertTrue(expected <= typed)
            for word in expected:
                self.assertTrue(phonemes(word))

    def test_grade3_added_spelling_uses_reviewed_sounds_and_varies_by_run(self):
        world = WORLDS[3]
        expected = {
            "Vowel teams in words": {
                "rain": ("r", "long a", "n"),
                "green": ("g", "r", "long e", "n"),
                "boat": ("b", "long o", "t"),
            },
            "Vowels with r": {
                "fern": ("f", "er", "n"),
                "bird": ("b", "er", "d"),
                "turn": ("t", "er", "n"),
                "fork": ("f", "or", "k"),
            },
            "Prefixes and suffixes": {
                "helped": ("h", "short e", "l", "p", "t"),
                "played": ("p", "l", "long a", "d"),
                "cats": ("k", "short a", "t", "s"),
            },
            "Spell multisyllabic words": {
                "sunset": ("s", "short u", "n", "s", "short e", "t"),
                "napkin": ("n", "short a", "p", "k", "short i", "n"),
                "raincoat": ("r", "long a", "n", "k", "long o", "t"),
                "sunshine": ("s", "short u", "n", "sh", "long i", "n"),
                "bedtime": ("b", "short e", "d", "t", "long i", "m"),
                "jumping": ("j", "short u", "m", "p", "short i", "ng"),
                "helping": ("h", "short e", "l", "p", "short i", "ng"),
            },
        }
        for title, targets in expected.items():
            lesson = next(lesson for lesson in world.lessons if lesson.title == title)
            typed = [question for question in lesson.questions if question.kind == "spelling"]
            with self.subTest(lesson=title):
                self.assertGreater(len(lesson.questions), 5)
                self.assertTrue(set(targets) <= {question.answer for question in typed})
                for word, sounds in targets.items():
                    self.assertEqual(tuple(phonemes(word)), sounds)
                    if (title not in ("Prefixes and suffixes", "Spell multisyllabic words")
                            or word in ("jumping", "helping")):
                        cue = " ".join(f"/{sound}/" for sound in sounds)
                        self.assertTrue(any(question.answer == word and cue in question.prompt
                                            for question in typed))
                samples = [
                    Activity(lesson, "3:test", "story", LearnerProfile(), rng=Random(seed))
                    for seed in range(10)
                ]
                self.assertTrue(all(activity.question_count == 5 for activity in samples))
                self.assertGreater(len({frozenset(activity.questions)
                                        for activity in samples}), 1)
                self.assertTrue(all(len({question.answer for question in activity.questions
                                         if question.kind == "spelling"}) ==
                                    sum(question.kind == "spelling"
                                        for question in activity.questions)
                                    for activity in samples))

    def test_grade_banded_sight_word_lists_are_used_in_lessons(self):
        lesson_titles = {
            "K": "Kindergarten high-frequency words",
            "1": "Sight words",
            "2": "High-frequency and irregular words",
            "3": "High-frequency and irregular words",
        }
        for world in WORLDS:
            lesson = next(lesson for lesson in world.lessons
                          if lesson.title == lesson_titles[world.grade])
            content = " ".join(
                question.prompt + " " + " ".join(question.choices)
                for question in lesson.questions
            ).lower()
            used_words = set(re.findall(r"[a-z]+", content))
            self.assertTrue(set(word.lower() for word in SIGHT_WORDS[world.grade])
                            <= used_words)

    def test_fluency_lessons_reuse_connected_text(self):
        lesson_titles = {
            "K": "Read short passages",
            "1": "Read beginning blends",
            "2": "Read a small story",
            "3": "Read with expression",
        }
        for world in WORLDS:
            lesson = next(lesson for lesson in world.lessons
                          if lesson.title == lesson_titles[world.grade])
            passages = [question.passage for question in lesson.questions
                        if question.passage]
            self.assertTrue(passages)
            self.assertGreaterEqual(
                max(passages.count(passage) for passage in set(passages)), 2)

    def test_reading_collection_is_structured_and_varied_by_grade(self):
        self.assertEqual(len(TEXTS), 23)
        for grade in ("K", "1", "2", "3"):
            texts = texts_for_grade(grade)
            self.assertGreaterEqual(len(texts), 3)
            self.assertGreaterEqual(len({text.kind for text in texts}), 2)
            self.assertGreaterEqual(len({text.genre for text in texts}), 2)
            self.assertGreaterEqual(len({text.subject for text in texts}), 2)
            self.assertTrue(all(len(text.paragraphs) >= 2 for text in texts))
            self.assertTrue(all(text.features for text in texts))
            self.assertTrue(all(len(text.questions) >= 3 for text in texts))
            for text in texts:
                ids = {question.answer for question in text.questions}
                self.assertGreaterEqual(len(ids), 3)
                for question in text.questions:
                    self.assertIn(question.answer, question.choices)
        pairs = [text for text in TEXTS if text.paired_with]
        self.assertGreaterEqual(len(pairs), 6)
        ids = {text.id for text in TEXTS}
        self.assertTrue(all(text.paired_with in ids for text in pairs))

    def test_paired_texts_include_visible_titles_features_and_captions(self):
        paired_texts = [text for text in TEXTS if text.paired_with]
        self.assertGreaterEqual(len(paired_texts), 6)
        for text in paired_texts:
            pair = paired_text_for_passage(text.passage)
            self.assertIsNotNone(pair)
            first, second = pair
            self.assertTrue(first.title)
            self.assertTrue(second.title)
            self.assertTrue(first.features)
            self.assertTrue(second.features)
            self.assertIsNotNone(text_for_passage(text.passage))

    def test_collection_passages_are_used_in_curriculum_lessons(self):
        lesson_titles = {
            "K": "Read short passages",
            "1": ("Story details and retelling", "Informational details"),
            "2": "Informational texts",
            "3": ("Retell a story", "Informational texts"),
        }
        for grade, titles in lesson_titles.items():
            world = next(world for world in WORLDS if world.grade == grade)
            if isinstance(titles, str):
                titles = (titles,)
            used = set()
            for title in titles:
                lesson = next(lesson for lesson in world.lessons
                              if lesson.title == title)
                used.update(question.passage for question in lesson.questions
                            if question.passage)
            collection_used = {text.passage for text in texts_for_grade(grade)
                               if text.passage in used}
            self.assertGreaterEqual(len(collection_used), 2)

    def test_comprehension_lessons_cover_distinct_passages_and_skills(self):
        lesson_specs = (
            ("2", "Informational texts", "RI.2.2", {
                "What is the passage mostly about?",
                "What does migrate mean here?",
            }),
            ("3", "Retell a story", "RL.3.2", {
                "Which choice best retells the events?",
                "Which event happened first?",
            }),
            ("3", "Informational texts", "RI.3.2", {
                "What is the passage mostly about?",
                "What does camouflage mean here?",
                "Which sentence states the main idea?",
            }),
        )
        for grade, title, skill, required_prompts in lesson_specs:
            world = next(world for world in WORLDS if world.grade == grade)
            lesson = next(lesson for lesson in world.lessons
                          if lesson.title == title)
            with self.subTest(grade=grade, lesson=title):
                self.assertEqual(lesson.skill, skill)
                self.assertGreaterEqual(len(lesson.questions), 8)
                passages = [question.passage for question in lesson.questions]
                self.assertTrue(all(passages))
                self.assertGreaterEqual(len(set(passages)), 3)
                self.assertTrue(required_prompts <= {
                    question.prompt for question in lesson.questions
                })

    def test_print_concept_lessons_cover_basic_print_features(self):
        lesson_titles = {"K": "Print concepts", "1": "Print concepts and sentences"}
        expected_answers = {
            "K": {"left", "3", "m", "title and author"},
            "1": {"spaces", "We read a book.", "3", "?", "left"},
        }
        for world in WORLDS[:2]:
            lesson = next(lesson for lesson in world.lessons
                          if lesson.title == lesson_titles[world.grade])
            self.assertGreaterEqual(len(lesson.questions), 8)
            self.assertEqual(lesson.skill, f"RF.{world.grade}.1")
            answers = {question.answer for question in lesson.questions}
            self.assertTrue(expected_answers[world.grade] <= answers)

    def test_kindergarten_letter_names_cover_full_alphabet(self):
        world = WORLDS[0]
        lesson = next(lesson for lesson in world.lessons
                      if lesson.title == "Letter names")
        self.assertEqual(lesson.skill, "RF.K.1d")
        content = " ".join(question.answer for question in lesson.questions)
        for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
            self.assertIn(letter, content)
            self.assertIn(letter.lower(), content)

    def test_kindergarten_passages_add_literary_and_informational_content(self):
        lesson = next(lesson for lesson in WORLDS[0].lessons
                      if lesson.title == "Read short passages")
        prompts = {question.prompt for question in lesson.questions}
        self.assertIn("What happens first?", prompts)
        self.assertIn("What does the passage teach?", prompts)
        self.assertIn("What does a seed need to grow?", prompts)

    def test_grade1_literature_and_informational_lessons(self):
        world = WORLDS[1]
        story = next(lesson for lesson in world.lessons
                     if lesson.title == "Story details and retelling")
        informational = next(lesson for lesson in world.lessons
                             if lesson.title == "Informational details")
        self.assertEqual(story.skill, "RL.1.2")
        self.assertEqual(informational.skill, "RI.1.2")
        self.assertTrue(all(question.passage for question in story.questions))
        self.assertTrue(all(question.passage for question in informational.questions))

    def test_every_lesson_completes_in_both_modes(self):
        profile = LearnerProfile()
        for world_index, world in enumerate(WORLDS):
            for lesson_index, lesson in enumerate(world.lessons):
                for mode in ("story", "academy"):
                    with self.subTest(grade=world.grade, lesson=lesson.title, mode=mode):
                        activity = make_activity(profile, world_index, lesson_index, mode)
                        if mode == "academy":
                            self.assertEqual(activity.stage_name, "Teaching")
                            activity.begin()
                            self.assertEqual(activity.stage_name, "Guided")
                        for index in range(activity.question_count):
                            if mode == "academy":
                                expected = "Guided" if index < 2 else "Independent"
                                self.assertEqual(activity.stage_name, expected)
                            answer = activity.question.answer
                            if activity.question.kind == "segmenting":
                                answer = " | ".join(phonemes(answer))
                            elif activity.question.kind == "rhyme":
                                answer = rhyming_words(answer)[0]
                            elif activity.question.kind == "constructed":
                                answer = activity.question.passage
                                if activity.question.prompt == "Explain the theme of Lin's story.":
                                    answer = ("Practice and revision help. Lin tested a "
                                              "bridge, then revised it. The revised bridge "
                                              "held the toy.")
                            self.assertTrue(activity.answer(answer))
                            activity.advance()
                        self.assertEqual(activity.stage, "complete")
                        if mode == "story":
                            self.assertEqual(profile.stars[f"{world.grade}:{lesson_index}"], 5)

    def test_story_evidence_stars_and_retry(self):
        profile = LearnerProfile()
        a = make_activity(profile, 0, 0, "story", rng=Random(0))
        a.questions = tuple(sorted(a.questions, key=lambda question: bool(question.generator)))
        a._shuffle_choices()
        wrong = next(c for c in a.question.choices if c != a.question.answer)
        self.assertFalse(a.answer(wrong))
        self.assertTrue(a.answer(a.question.answer))
        a.advance()
        self.assertTrue(a.unscored_review)
        self.assertTrue(a.answer(a.question.answer))
        a.advance()
        a.hint()
        a.answer(a.question.answer)
        a.advance()
        a.answer(a.question.answer)
        a.advance()
        for _ in range(2):
            a.answer(a.question.answer)
            a.advance()
        self.assertEqual(a.stage, "complete")
        self.assertEqual(profile.stars["K:0"], 3)
        evidence = profile.evidence[a.lesson.skill]
        self.assertEqual((evidence.correct, evidence.incorrect,
                          evidence.aided_correct, evidence.aided_incorrect), (3, 1, 2, 0))
        self.assertAlmostEqual(evidence.mastery, 0.8)

    def test_skip_advances_without_creating_evidence_or_stars(self):
        profile = LearnerProfile()
        activity = make_activity(profile, 0, 0, "story", rng=Random(0))
        activity.questions = tuple(sorted(activity.questions, key=lambda question: bool(question.generator)))
        activity._shuffle_choices()
        skill = activity.question.skill
        activity.skip()
        self.assertEqual(activity.stage, "feedback")
        self.assertIn("Skipped", activity.feedback)
        self.assertEqual(activity.earned, 0)
        self.assertEqual(profile.history, [])
        with self.assertRaises(ValueError):
            activity.skip()

        activity.advance()
        self.assertTrue(activity.unscored_review)
        self.assertEqual(activity.index, 0)
        activity.skip()
        activity.advance()
        self.assertEqual(activity.index, 1)
        while activity.stage == "question":
            self.assertTrue(activity.answer(activity.question.answer))
            activity.advance()
        self.assertEqual(activity.stage, "complete")
        self.assertEqual(activity.earned, 4)
        self.assertEqual(profile.stars["K:0"], 4)
        self.assertEqual(profile.evidence[skill].correct, 4)
        self.assertEqual(len(profile.history), 4)

    def test_every_fixed_choice_offers_unscored_two_choice_review(self):
        count = 0
        for world in WORLDS:
            for lesson in world.lessons:
                activity = Activity(lesson, "review", "story", LearnerProfile(), rng=Random(0))
                for question in lesson.questions:
                    if question.kind != "choice":
                        continue
                    with self.subTest(grade=world.grade, lesson=lesson.title,
                                      question=question.prompt):
                        activity.questions = (question,)
                        activity.index = 0
                        activity.stage = "question"
                        activity.extra_used = False
                        activity.skip()
                        self.assertEqual(activity.profile.history, [])
                        activity.advance()
                        review = activity.question
                        self.assertTrue(activity.unscored_review)
                        self.assertEqual(review.prompt, question.prompt)
                        self.assertEqual(review.passage, question.passage)
                        self.assertEqual(review.hint, question.hint)
                        self.assertEqual(review.answer, question.answer)
                        self.assertEqual(len(review.choices), 2)
                        self.assertIn(question.answer, review.choices)
                        self.assertTrue(set(review.choices) <= set(question.choices))
                        self.assertEqual(set(activity.display_choices), set(review.choices))
                        self.assertTrue(activity.aided)
                        self.assertTrue(activity.answer(review.answer))
                        self.assertEqual(activity.profile.history, [])
                        self.assertEqual(activity.earned, 0)
                        activity.advance()
                        self.assertEqual(activity.stage, "complete")
                        count += 1
        self.assertGreater(count, 0)

    def test_fixed_choice_miss_adds_review_without_double_counting(self):
        for mode in ("story", "academy"):
            with self.subTest(mode=mode):
                profile = LearnerProfile()
                activity = Activity(WORLDS[0].lessons[0], "K:0", mode,
                                    profile, rng=Random(0))
                activity.questions = tuple(sorted(activity.questions, key=lambda question: bool(question.generator)))
                activity._shuffle_choices()
                if mode == "academy":
                    activity.begin()
                original = activity.question
                wrong = next(choice for choice in original.choices
                             if choice != original.answer)
                self.assertFalse(activity.answer(wrong))
                self.assertTrue(activity.answer(original.answer))
                self.assertEqual(len(profile.history), 2)
                activity.advance()
                self.assertTrue(activity.unscored_review)
                wrong = next(choice for choice in activity.question.choices
                             if choice != activity.question.answer)
                self.assertFalse(activity.answer(wrong))
                self.assertTrue(activity.answer(activity.question.answer))
                self.assertEqual(len(profile.history), 2)
                self.assertEqual(activity.earned, 0)
                activity.advance()
                self.assertEqual(activity.index, 1)
                self.assertFalse(activity.unscored_review)

    def test_generated_misses_and_skips_offer_one_aided_alternate(self):
        examples = (
            (0, "Letter sounds", "initial_sound"),
            (1, "Consonant blends", "initial_blend"),
            (2, "Complex vowel teams", "spelling"),
            (3, "Multisyllabic decoding", "segmenting"),
        )
        for world_index, title, generator in examples:
            for mode in ("story", "academy"):
                for skip in (False, True):
                    with self.subTest(grade=world_index, mode=mode, skip=skip):
                        world = WORLDS[world_index]
                        lesson = next(lesson for lesson in world.lessons
                                      if lesson.title == title)
                        profile = LearnerProfile()
                        activity = Activity(lesson, "test", mode, profile, rng=Random(4))
                        if mode == "academy":
                            activity.begin()
                        activity.index = next(
                            i for i, q in enumerate(activity.questions)
                            if q.generator == generator)
                        activity._shuffle_choices()
                        original = activity.question
                        if skip:
                            activity.skip()
                        else:
                            if original.kind == "choice":
                                wrong = next(c for c in original.choices if c != original.answer)
                            elif original.kind == "segmenting":
                                wrong = original.tiles[0]
                            else:
                                wrong = "wrong"
                            self.assertFalse(activity.answer(wrong))
                            answer = (" | ".join(phonemes(original.answer))
                                      if original.kind == "segmenting" else original.answer)
                            self.assertTrue(activity.answer(answer))
                        original_index = activity.index
                        attempts_before_extra = len(profile.history)
                        activity.advance()
                        self.assertEqual(activity.index, original_index)
                        self.assertEqual(activity.stage_name, "Extra practice")
                        self.assertEqual(activity.question.generator, generator)
                        self.assertNotEqual(activity.question.answer, original.answer)
                        self.assertIn(activity.question.answer, WORD_BANK[original.pattern])
                        self.assertTrue(activity.aided)
                        extra = activity.question
                        answer = (" | ".join(phonemes(extra.answer))
                                  if extra.kind == "segmenting" else extra.answer)
                        self.assertTrue(activity.answer(answer))
                        self.assertEqual(len(profile.history), attempts_before_extra + 1)
                        self.assertTrue(profile.history[-1].aided)
                        self.assertIn("extra_practice", profile.history[-1].activity)
                        self.assertEqual(activity.earned, 0)
                        activity.advance()
                        self.assertIsNone(activity.extra_question)
                        self.assertEqual(activity.stage, "complete" if original_index == 4 else "question")

    def test_extra_practice_can_be_skipped_without_looping(self):
        lesson = WORLDS[0].lessons[0]
        activity = Activity(lesson, "K:0", "story", LearnerProfile(), rng=Random(6))
        activity.questions = tuple(sorted(activity.questions, key=lambda question: not bool(question.generator)))
        activity._shuffle_choices()
        self.assertTrue(activity.question.generator)
        activity.skip()
        activity.advance()
        activity.skip()
        activity.advance()
        self.assertEqual(activity.index, 1)
        self.assertIsNone(activity.extra_question)
        self.assertEqual(activity.profile.history, [])
        self.assertEqual(activity.earned, 0)

    def test_only_one_extra_practice_is_offered_per_run(self):
        lesson = next(lesson for lesson in WORLDS[2].lessons
                      if lesson.title == "Complex vowel teams")
        activity = Activity(lesson, "2:practice", "story", LearnerProfile(), rng=Random(3))
        activity.questions = tuple(sorted(activity.questions, key=lambda q: not bool(q.generator)))
        activity.skip()
        activity.advance()
        activity.skip()
        activity.advance()
        self.assertTrue(activity.question.generator)
        activity.skip()
        activity.advance()
        self.assertEqual(activity.index, 2)
        self.assertIsNone(activity.extra_question)
        self.assertEqual(activity.profile.history, [])

    def test_extra_practice_after_last_question_keeps_five_star_scale(self):
        profile = LearnerProfile()
        activity = Activity(WORLDS[0].lessons[0], "K:0", "story", profile, rng=Random(0))
        activity.questions = tuple(sorted(activity.questions, key=lambda question: bool(question.generator)))
        activity._shuffle_choices()
        self.assertTrue(activity.questions[-1].generator)
        for _ in range(4):
            self.assertTrue(activity.answer(activity.question.answer))
            activity.advance()
        activity.skip()
        activity.advance()
        self.assertEqual(activity.stage_name, "Extra practice")
        self.assertTrue(activity.answer(activity.question.answer))
        activity.advance()
        self.assertEqual(activity.stage, "complete")
        self.assertEqual(activity.question_count, 5)
        self.assertEqual(profile.stars["K:0"], 4)
        self.assertEqual(profile.evidence[activity.lesson.skill].correct, 4)
        self.assertEqual(profile.evidence[activity.lesson.skill].aided_correct, 1)

    def test_academy_guided_independent_and_no_story_stars(self):
        profile = LearnerProfile()
        a = make_activity(profile, 1, 0, "academy")
        self.assertEqual(a.stage_name, "Teaching")
        a.begin()
        self.assertEqual(a.stage_name, "Guided")
        a.answer(a.question.answer)
        a.advance()
        self.assertEqual(a.stage_name, "Guided")
        self.assertTrue(a.aided)
        a.answer(a.question.answer)
        a.advance()
        self.assertEqual(a.stage_name, "Independent")
        for _ in range(3):
            a.answer(a.question.answer)
            a.advance()
        evidence = profile.evidence[a.lesson.skill]
        self.assertEqual((evidence.aided_correct, evidence.correct), (2, 3))
        self.assertEqual(profile.stars, {})

    def test_save_round_trip_and_corruption(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            profile = LearnerProfile()
            profile.record("RF.K.3a", True, False)
            profile.award_stars("K:0", 3)
            profile.placement["2"] = 8
            save_profile(profile, path)
            self.assertEqual(load_profile(path), profile)
            path.write_text(json.dumps({"version": 1, "stars": {"K:0": -1},
                                        "evidence": {}}), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_profile(path)
            self.assertTrue(path.exists())

    def test_placement_save_migration_and_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            old_save = {"version": 2, "evidence": {}, "stars": {}, "name": "Reader",
                        "grade": "K", "history": []}
            path.write_text(json.dumps(old_save), encoding="utf-8")
            profile = load_profile(path)
            self.assertEqual(profile.placement, {})
            profile.placement["1"] = 12
            save_profile(profile, path)
            self.assertEqual(load_profile(path).placement, {"1": 12})
            saved = json.loads(path.read_text(encoding="utf-8"))
            for invalid in ({"1": -1}, {"1": 100}, {"4": 0}, {"1": True}):
                saved["placement"] = invalid
                path.write_text(json.dumps(saved), encoding="utf-8")
                with self.subTest(placement=invalid), self.assertRaises(ValueError):
                    load_profile(path)

    def test_progress_save_migrates_old_saves_and_rejects_bad_items(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            old = {"version": 3, "evidence": {}, "stars": {"K:0": 5},
                   "name": "Reader", "grade": "K", "history": [], "placement": {}}
            path.write_text(json.dumps(old), encoding="utf-8")
            profile = load_profile(path)
            self.assertEqual(profile.stars, {"K:0": 5})
            self.assertEqual(profile.completed_items, {})
            lesson = WORLDS[0].lessons[1]
            first, second = [item[2] for item in lesson_items(lesson)[:2]]
            profile.complete_item("K:1", first)
            profile.retry_item("K:1", second)
            profile.active_lessons["K"] = 1
            save_profile(profile, path)
            self.assertEqual(load_profile(path), profile)
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(saved["version"], 8)
            for bad in (["bad-id"], [first, first], [42], first):
                broken = dict(saved, completed_items={"K:1": bad})
                path.write_text(json.dumps(broken), encoding="utf-8")
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    load_profile(path)
            broken = dict(saved, retry_items={"K:1": [first]})
            path.write_text(json.dumps(broken), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_profile(path)
            broken = dict(saved, active_lessons={"K": 999})
            path.write_text(json.dumps(broken), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_profile(path)

    def test_cross_context_mastery_requires_transfer_evidence(self):
        profile = LearnerProfile()
        for activity, correct in (
                ("story:choice", True),
                ("academy:guided", True),
                ("story:choice", True)):
            profile.record("RI.2.2", correct, False, activity)
        self.assertTrue(cross_context_mastery(profile, "RI.2.2"))
        profile.record("RI.2.2", False, False, "academy:independent")
        self.assertFalse(cross_context_mastery(profile, "RI.2.2"))

    def test_prerequisites_and_diagnostic_results_survive_save(self):
        profile = LearnerProfile()
        profile.diagnostic_results["RI.2.2"] = False
        self.assertFalse(prerequisite_ready(profile, "RI.3.2"))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            save_profile(profile, path)
            restored = load_profile(path)
            self.assertEqual(restored.diagnostic_results, {"RI.2.2": False})

    def test_recommended_lesson_uses_misconception_remediation(self):
        profile = LearnerProfile()
        profile.record_misconception("main_idea")
        world = WORLDS[2]
        suggested = recommended_lesson(profile, world)
        lesson = world.lessons[suggested]
        self.assertTrue(
            lesson.skill == "RI.2.2"
            or lesson.skill.startswith("RI.2.2.")
            or lesson.skill == "RI.1.2"
        )

    def test_misconception_remediation_uses_cross_context_targets(self):
        profile = LearnerProfile()
        profile.record_misconception("main_idea")
        profile.record_misconception("main_idea")
        profile.record_misconception("vocabulary")
        targets = remediation_skills(profile)
        self.assertIn("RI.1.2", targets)
        self.assertIn("RI.2.4", targets)
        self.assertEqual(remediation_skills(skill="RI.3.2"),
                         ("RI.2.2",))

    def test_repeated_fluency_trend_compares_same_passage(self):
        timestamp = datetime.now(timezone.utc).isoformat()
        first = FluencyObservation(
            "3", "Reading", "A short passage.", 20, 18, True, False, 2,
            timestamp, 60, 1, 1, 0, reading_number=1)
        second = FluencyObservation(
            "3", "Reading", "A short passage.", 20, 20, True, True, 0,
            timestamp, 50, 0, 0, 0, reading_number=2)
        trend = fluency_trend([first, second], "A short passage.")
        self.assertEqual(trend["reads"], 2)
        self.assertAlmostEqual(trend["accuracy_change"], 0.1)
        self.assertAlmostEqual(trend["wpm_change"], 6.0)
        self.assertEqual(trend["error_change"], -2)

    def test_fluency_observation_is_saved_separately(self):
        observation = FluencyObservation(
            "K", "Read short passages",
            "Mia threw a red ball. Her dog ran and brought it back.",
            12, 10, True, True, 2,
            datetime.now(timezone.utc).isoformat())
        profile = LearnerProfile()
        profile.record_fluency(observation)
        self.assertEqual(observation.accuracy, 10 / 12)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            save_profile(profile, path)
            restored = load_profile(path)
            self.assertEqual(restored.fluency_observations, [observation])
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(saved["version"], 8)

    def test_fluency_observation_rejects_invalid_counts(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            bad_observations = {
                "grade": "K",
                "lesson_title": "Read short passages",
                "passage": "Sam saw a bug.",
                "words_read": 4,
                "correct_words": 5,
                "rereading": False,
                "expression": True,
                "self_corrections": 0,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
            profile = LearnerProfile()
            save_profile(profile, path)
            saved = json.loads(path.read_text(encoding="utf-8"))
            saved["fluency_observations"] = [bad_observations]
            path.write_text(json.dumps(saved), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_profile(path)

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
            a = make_activity(profile, 1, 3, "story", rng=Random(0))
            spelling = next(q for q in a.questions if q.answer == "stop")
            a.index = a.questions.index(spelling)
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

    def test_tiles_are_aided_and_correct_feedback_shows_spelling_parts(self):
        profile = LearnerProfile()
        activity = make_activity(profile, 2, 7, "story", rng=Random(0))
        rain = next(q for q in activity.questions if q.answer == "rain")
        activity.index = activity.questions.index(rain)
        self.assertEqual(activity.use_tiles(), ("a", "i", "n", "r"))
        self.assertTrue(activity.answer("rain"))
        self.assertIn("r | ai | n", activity.feedback)
        self.assertEqual(activity.earned, 0)
        self.assertEqual(profile.evidence[activity.lesson.skill].aided_correct, 1)
        with self.assertRaises(ValueError):
            activity.use_tiles()
        choice = make_activity(profile, 0, 0, "story")
        with self.assertRaises(ValueError):
            choice.use_tiles()


if __name__ == "__main__":
    unittest.main()
