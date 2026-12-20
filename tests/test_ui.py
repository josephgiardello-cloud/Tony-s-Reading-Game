import os
import tempfile
import unittest
from pathlib import Path
from random import Random
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
from curriculum import WORLDS
from game_ui import ADULT_BUTTON, ADULT_HOLD_MS, HEIGHT, WIDTH, ReadingUI
from learning import LearnerProfile
from phonics_engine import WORD_BANK
from reading_adventure import Activity, lesson_items, question_id
from storage import load_profile, save_profile
from visuals import background, character, companion, cover, font


def select_question(ui, answer, seed=0):
    previous = ui.activity
    ui.activity = Activity(previous.lesson, previous.lesson_id, previous.mode,
                           ui.profile, rng=Random(seed))
    ui.activity.index = next(i for i, question in enumerate(ui.activity.questions)
                             if question.answer == answer)
    ui.prepare_question_input()


class UISmokeTests(unittest.TestCase):
    def setUp(self):
        save = patch("game_ui.save_profile")
        save.start()
        self.addCleanup(save.stop)

    def test_supplemental_teaching_and_prompts_fit_and_announce_adult_activity(self):
        pygame.init()
        try:
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())
            ui.choose_mode("academy")
            for world_index, world in enumerate(WORLDS):
                ui.choose_world(world_index)
                for index, lesson in enumerate(world.lessons):
                    if not lesson.adult_observation:
                        continue
                    with self.subTest(grade=world.grade, lesson=lesson.title):
                        self.assertLessEqual(ui.title_font.size(lesson.title)[0], 804)
                        ui.start_lesson(index)
                        self.assertIn(lesson.adult_observation, ui.screen_text())
                        self.assertIn("not recorded", ui.screen_text())
                        y = ui.wrap(lesson.teaching, 270, 260, 755, ui.small) + 12
                        bottom = ui.wrap("Optional adult activity (not recorded): " +
                                         lesson.adult_observation, 270, y, 755, ui.small)
                        self.assertLessEqual(bottom, 525)
                        ui.render()
                        ui.activity.stage = "complete"
                        self.assertIn(lesson.adult_observation, ui.screen_text())
                        bottom = ui.wrap("Optional adult activity (not recorded): " +
                                         lesson.adult_observation, 270, 320, 755, ui.small)
                        self.assertLessEqual(bottom, 405)
                        ui.render()
                        for question in lesson.questions:
                            y = 240
                            if question.passage:
                                y = ui.render_reading_passage(question.passage, 270, y, 755) + 8
                            y = ui.wrap(question.prompt, 270, y, 755, ui.font) + 10
                            y = ui.wrap("Hint: " + question.hint, 270, y, 755, ui.small) + 5
                            self.assertLessEqual(y, 410, question.prompt)
                            for choice in question.choices:
                                self.assertLessEqual(ui.small.size("1. " + choice)[0], 209, choice)
        finally:
            pygame.quit()

    def test_lesson_menu_starts_first_unfinished_lesson(self):
        pygame.init()
        try:
            profile = LearnerProfile()
            for _ in range(3):
                profile.record("RF.K.3a", True, False)
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), profile)
            ui.choose_world(0)
            with patch.object(ui, "start_lesson") as start_lesson:
                with patch.object(ui, "text", wraps=ui.text) as text:
                    ui.render()
                rendered_text = [call.args[0] for call in text.call_args_list]
                self.assertIn("Next: Letter sounds", rendered_text)
                action = next(action for _, action, label, _ in ui.buttons
                              if label == "Start recommended")
                action()
                start_lesson.assert_called_once_with(0)
        finally:
            pygame.quit()

    def test_choice_only_writing_and_discussion_do_not_show_readiness(self):
        pygame.init()
        try:
            profile = LearnerProfile()
            for skill in ("W.K.2", "SL.K.1b", "RF.K.3a"):
                for _ in range(3):
                    profile.record(skill, True, False)
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), profile)
            ui.show_progress()
            with patch.object(ui, "text", wraps=ui.text) as text:
                ui.render()
            labels = [call.args[0] for call in text.call_args_list]
            self.assertEqual(labels.count("100% - choice practice"), 2)
            self.assertIn("100% - ready", labels)
            spoken = ui.screen_text()
            self.assertEqual(spoken.count("choice practice only"), 2)
            self.assertIn("writing or discussion is not assessed", spoken)
        finally:
            pygame.quit()

    def test_completed_grade_offers_manual_review_not_automatic_repeat(self):
        pygame.init()
        try:
            profile = LearnerProfile()
            world = WORLDS[0]
            for index, lesson in enumerate(world.lessons):
                profile.completed_items[f"K:{index}"] = {
                    item_id for _, _, item_id in lesson_items(lesson)}
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), profile)
            ui.choose_world(0)
            with patch.object(ui, "text", wraps=ui.text) as text:
                ui.render()
            self.assertTrue(any("All lessons complete" in call.args[0]
                                for call in text.call_args_list))
            self.assertFalse(any(label == "Start recommended" for _, _, label, _ in ui.buttons))
            self.assertIn("review", ui.screen_text())
            ui.start_lesson(0)
            self.assertEqual(ui.activity.stage, "question")
            self.assertEqual(ui.activity.question_count, 5)
        finally:
            pygame.quit()

    def test_completed_curriculum_is_announced_on_home_screen(self):
        pygame.init()
        try:
            profile = LearnerProfile()
            for world in WORLDS:
                for index, lesson in enumerate(world.lessons):
                    profile.completed_items[f"{world.grade}:{index}"] = {
                        item_id for _, _, item_id in lesson_items(lesson)}
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), profile)
            with patch.object(ui, "wrap", wraps=ui.wrap) as wrap:
                ui.render()
            self.assertTrue(any("All lessons complete!" in call.args[0]
                                for call in wrap.call_args_list))
            self.assertIn("all curriculum lessons are complete", ui.screen_text().lower())
        finally:
            pygame.quit()

    def test_home_mode_selection_supports_keyboard_mouse_and_touch(self):
        pygame.init()
        try:
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())
            for mode, label, stage in (("story", "Start Story", "question"),
                                       ("academy", "Open Academy", "teaching")):
                for method in ("keyboard", "mouse", "touch"):
                    with self.subTest(mode=mode, method=method):
                        ui.go_home()
                        ui.render()
                        self.assertEqual(ui.buttons[ui.selected][2], "Start Story")
                        rect = next(rect for rect, _, text, _ in ui.buttons if text == label)
                        if method == "keyboard":
                            if mode == "academy":
                                ui.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_TAB))
                            ui.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
                        elif method == "mouse":
                            ui.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                                                         button=1, pos=rect.center))
                        else:
                            ui.handle(pygame.event.Event(pygame.FINGERDOWN,
                                                         x=rect.centerx / WIDTH,
                                                         y=rect.centery / HEIGHT))
                        self.assertEqual((ui.page, ui.mode), ("worlds", mode))
                        ui.choose_world(0)
                        ui.start_lesson(0)
                        self.assertEqual(ui.activity.stage, stage)
        finally:
            pygame.quit()

    def test_home_controls_fit_and_narration_describes_both_modes(self):
        pygame.init()
        try:
            profile = LearnerProfile(name="W" * 24)
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), profile)
            with patch.object(ui, "wrap", wraps=ui.wrap) as wrap:
                ui.render()
            labels = [label for _, _, label, _ in ui.buttons]
            self.assertEqual(labels, ["Start Story", "Open Academy", "Adults: hold 2 sec"])
            self.assertGreater(ui.buttons[0][0].width, ui.buttons[1][0].width)
            for index, (rect, _, label, _) in enumerate(ui.buttons):
                self.assertTrue(pygame.Rect(0, 0, WIDTH, 640).contains(rect))
                font = (ui.button_font if ui.button_font.size(label)[0] <= rect.width - 16
                        else ui.small)
                self.assertLessEqual(font.size(label)[0], rect.width - 16)
                for other, _, _, _ in ui.buttons[index + 1:]:
                    self.assertFalse(rect.inflate(10, 10).colliderect(other.inflate(10, 10)))
            welcome = next(call.args for call in wrap.call_args_list
                           if call.args[0].startswith("Welcome, "))
            self.assertLessEqual(ui.small.size(welcome[0])[0], welcome[3])
            spoken = ui.screen_text()
            for phrase in ("Story", "Reading Academy", "hold", "two seconds"):
                self.assertIn(phrase, spoken)
        finally:
            pygame.quit()

    def test_adult_menu_requires_hold_and_release_for_mouse_touch_and_keyboard(self):
        pygame.init()
        try:
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())
            center = pygame.Rect(ADULT_BUTTON).center
            for method in ("mouse", "touch", "keyboard"):
                with self.subTest(method=method):
                    ui.go_home()
                    ui.render()
                    if method == "mouse":
                        down = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=center)
                        up = pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=center)
                    elif method == "touch":
                        args = {"touch_id": 1, "finger_id": 2,
                                "x": center[0] / WIDTH, "y": center[1] / HEIGHT}
                        down = pygame.event.Event(pygame.FINGERDOWN, **args)
                        up = pygame.event.Event(pygame.FINGERUP, **args)
                    else:
                        ui.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_TAB))
                        ui.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_TAB))
                        down = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)
                        up = pygame.event.Event(pygame.KEYUP, key=pygame.K_RETURN)
                    with patch("game_ui.pygame.time.get_ticks", return_value=1000) as ticks:
                        ui.handle(down)
                        ticks.return_value = 1000 + ADULT_HOLD_MS - 1
                        ui.handle(up)
                        self.assertEqual(ui.page, "home")
                        ticks.return_value = 5000
                        ui.handle(down)
                        ticks.return_value = 5000 + ADULT_HOLD_MS
                        if method == "keyboard":
                            ui.handle(down)
                        ui.render()
                        self.assertEqual(ui.page, "home")
                        self.assertEqual(ui.buttons[2][2], "Release to open")
                        ui.handle(up)
                        self.assertEqual(ui.page, "adult_menu")
        finally:
            pygame.quit()

    def test_adult_hold_is_cancelled_when_pointer_moves_away_or_focus_is_lost(self):
        pygame.init()
        try:
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())
            ui.render()
            center = pygame.Rect(ADULT_BUTTON).center
            with patch("game_ui.pygame.time.get_ticks", return_value=1000) as ticks:
                for cancel in (pygame.event.Event(pygame.MOUSEMOTION, pos=(20, 100)),
                               pygame.event.Event(pygame.WINDOWFOCUSLOST)):
                    ui.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=center))
                    ui.handle(cancel)
                    ticks.return_value += ADULT_HOLD_MS
                    ui.handle(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=center))
                    self.assertEqual(ui.page, "home")
                ui.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_TAB))
                ui.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_TAB))
                ui.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
                ui.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_TAB))
                ticks.return_value += ADULT_HOLD_MS
                ui.handle(pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE))
                self.assertEqual(ui.page, "home")
                args = {"touch_id": 1, "finger_id": 2,
                        "x": center[0] / WIDTH, "y": center[1] / HEIGHT}
                ui.handle(pygame.event.Event(pygame.FINGERDOWN, **args))
                moved = dict(args, x=0.1, y=0.2)
                ui.handle(pygame.event.Event(pygame.FINGERMOTION, **moved))
                ticks.return_value += ADULT_HOLD_MS
                ui.handle(pygame.event.Event(pygame.FINGERUP, **args))
                self.assertEqual(ui.page, "home")
        finally:
            pygame.quit()

    def test_home_renders_without_character_art(self):
        pygame.init()
        try:
            with patch("game_ui.character", return_value=None):
                ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())
                ui.render()
            self.assertEqual(ui.buttons[0][2], "Start Story")
        finally:
            pygame.quit()

    def test_adult_menu_support_controls_still_open_their_destinations(self):
        pygame.init()
        try:
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())
            for label, page in (("Reader profile", "profile"),
                                ("Record oral reading", "fluency"),
                                ("Parent progress", "progress")):
                with self.subTest(label=label):
                    ui.open_adult_menu()
                    ui.render()
                    rect = next(rect for rect, _, text, _ in ui.buttons if text == label)
                    ui.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                                                 button=1, pos=rect.center))
                    self.assertEqual(ui.page, page)
            ui.open_adult_menu()
            self.assertIn("reader profile", ui.screen_text())
            self.assertIn("oral reading", ui.screen_text())
            with patch.object(ui.voice, "enable") as enable:
                ui.render()
                rect = next(rect for rect, _, text, _ in ui.buttons
                            if text == "Enable local voice")
                ui.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                                             button=1, pos=rect.center))
                enable.assert_called_once_with()
            ui.back()
            self.assertEqual(ui.page, "home")
        finally:
            pygame.quit()

    def test_skip_persists_retry_for_the_student(self):
        pygame.init()
        try:
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "progress.json"
                profile = LearnerProfile()
                ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), profile)
                ui.choose_world(1)
                ui.start_lesson(4)
                item_id = question_id(ui.activity.question)
                with patch("game_ui.save_profile", side_effect=lambda p: save_profile(p, path)):
                    ui.skip()
                self.assertIn(item_id, load_profile(path).retry_items["1:4"])
        finally:
            pygame.quit()

    def test_placement_check_saves_and_starts_suggested_lesson(self):
        pygame.init()
        try:
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "progress.json"
                profile = LearnerProfile()
                ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), profile)
                ui.choose_world(1)
                with patch("game_ui.save_profile", side_effect=lambda p: save_profile(p, path)):
                    ui.render()
                    action = next(action for _, action, label, _ in ui.buttons
                                  if label == "Find a starting lesson")
                    action()
                    for index in range(4):
                        ui.render()
                        question = ui.placement_check.question
                        answer = (next(choice for choice in question.choices
                                       if choice != question.answer)
                                  if index == 2 else question.answer)
                        key = pygame.K_1 + ui.placement_check.choices.index(answer)
                        ui.handle(pygame.event.Event(pygame.KEYDOWN, key=key, unicode=""))
                    self.assertTrue(ui.placement_check.complete)
                    self.assertEqual(profile.placement, {"1": 12})
                    self.assertEqual(load_profile(path).placement, {"1": 12})
                    self.assertEqual(profile.history, [])
                    self.assertEqual(profile.evidence, {})
                    self.assertEqual(profile.stars, {})
                    self.assertIn("not a diagnosis", ui.screen_text())
                    ui.render()
                    ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), load_profile(path))
                    ui.choose_world(1)
                    self.assertIn("Common vowel teams", ui.screen_text())
                    ui.render()
                    action = next(action for _, action, label, _ in ui.buttons
                                  if label == "Start recommended")
                    action()
                    self.assertEqual(ui.activity.lesson_id, "1:12")
                    self.assertEqual(load_profile(path).placement, {})
                    self.assertEqual(load_profile(path).active_lessons, {"1": 12})
        finally:
            pygame.quit()

    def test_placement_can_be_cancelled_or_skipped_without_a_new_suggestion(self):
        pygame.init()
        try:
            profile = LearnerProfile(placement={"K": 8})
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), profile)
            ui.choose_world(0)
            ui.start_placement()
            ui.answer_placement(None)
            ui.back()
            self.assertEqual(profile.placement, {"K": 8})
            ui.start_placement()
            for _ in range(4):
                ui.answer_placement(None)
            self.assertIsNone(ui.placement_check.suggestion())
            self.assertEqual(profile.placement, {"K": 8})
            self.assertEqual(profile.history, [])
            self.assertIn("earlier suggestion is unchanged", ui.screen_text())
        finally:
            pygame.quit()

    def test_placement_questions_fit_the_screen(self):
        pygame.init()
        try:
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())
            for world_index, world in enumerate(WORLDS):
                ui.choose_world(world_index)
                ui.start_placement()
                while not ui.placement_check.complete:
                    question = ui.placement_check.question
                    y = 285
                    if question.passage:
                        y = ui.wrap(question.passage, 60, y, 950) + 8
                    y = ui.wrap(question.prompt, 60, y, 950)
                    self.assertLessEqual(y, 410)
                    for i, choice in enumerate(ui.placement_check.choices):
                        label = f"{i + 1}. {choice}"
                        font = ui.button_font if ui.button_font.size(label)[0] <= 274 else ui.small
                        self.assertLessEqual(font.size(label)[0], 274)
                    ui.answer_placement(None)
        finally:
            pygame.quit()

    def test_world_art_loads_and_matches_world_selection(self):
        pygame.init()
        try:
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())
            expected = ("dino-valley", "pirate-cove", "safari-sunrise", "dragon-castle")
            for index, name in enumerate(expected):
                with self.subTest(world=name):
                    with patch("visuals.pygame.image.load", wraps=pygame.image.load) as load:
                        scene = background(index, (WIDTH, HEIGHT))
                        mascot = character(index, (225, 325))
                    self.assertEqual(Path(load.call_args_list[0].args[0]).stem, name)
                    self.assertEqual(Path(load.call_args_list[1].args[0]).stem, name)
                    self.assertEqual(scene.get_size(), (WIDTH, HEIGHT))
                    self.assertIsNotNone(mascot)
                    self.assertEqual(mascot.get_at((0, 0)).a, 0)
                    self.assertGreater(mascot.get_bounding_rect().width, 0)
            ui.choose_mode("story")
            ui.render()
            self.assertEqual([ui.button_art[i] for i in range(4)], ui.world_cards)
            ui.choose_world(1)
            ui.start_lesson(0)
            with patch("game_ui.companion") as draw:
                ui.render()
            draw.assert_called_once_with(ui.screen, ui.characters[1])
        finally:
            pygame.quit()

    def test_artwork_preserves_proportions_and_missing_assets_have_fallbacks(self):
        pygame.init()
        try:
            screen = pygame.display.set_mode((WIDTH, HEIGHT))
            image = pygame.Surface((200, 100))
            image.fill((255, 0, 0))
            pygame.draw.rect(image, (0, 0, 255), (50, 0, 100, 100))
            result = cover(image, (100, 100))
            self.assertEqual(result.get_at((0, 50))[:3], (0, 0, 255))
            self.assertEqual(result.get_at((99, 50))[:3], (0, 0, 255))
            with tempfile.TemporaryDirectory() as directory:
                with patch("visuals.ASSET_DIR", Path(directory)):
                    with self.assertLogs("visuals", level="WARNING") as logs:
                        scene = background(1, (WIDTH, HEIGHT))
                        mascot = character(1, (225, 325))
                        fallback_font = font(24)
                    self.assertEqual(len(logs.output), 3)
                    self.assertEqual(scene.get_size(), (WIDTH, HEIGHT))
                    self.assertIsNone(mascot)
                    self.assertGreater(fallback_font.size("Hello")[0], 0)
                    screen.fill((0, 0, 0))
                    companion(screen, mascot)
                    self.assertNotEqual(screen.get_at((115, 460))[:3], (0, 0, 0))
        finally:
            pygame.quit()

    def test_voice_requires_opt_in_and_question_speech_counts_as_help(self):
        pygame.init()
        try:
            profile = LearnerProfile()
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), profile)
            ui.choose_world(1)
            ui.start_lesson(3)
            select_question(ui, "stop")
            ui.render()
            ui.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F2, unicode=""))
            self.assertIn("Turn on", ui.notice)
            self.assertFalse(ui.activity.aided)
            with patch.object(ui.voice, "speak") as speak:
                ui.voice.enabled = True
                ui.render()
                ui.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F2, unicode=""))
                self.assertIn(ui.activity.question.prompt, speak.call_args.args[0])
                self.assertTrue(ui.activity.aided)
                self.assertTrue(ui.activity.answer(ui.activity.question.answer))
                self.assertEqual(profile.evidence["RF.1.3b"].aided_correct, 1)
        finally:
            pygame.quit()

    def test_shift_tab_moves_backwards_and_speaks_focus(self):
        pygame.init()
        try:
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())
            ui.render()
            with patch.object(ui.voice, "speak") as speak:
                ui.voice.enabled = True
                ui.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_TAB,
                                             mod=pygame.KMOD_SHIFT, unicode=""))
                self.assertEqual(ui.selected, len(ui.buttons) - 1)
                self.assertEqual(speak.call_args.args[0], ui.buttons[-1][2])
        finally:
            pygame.quit()

    def test_touch_can_skip_without_recording_an_answer(self):
        pygame.init()
        try:
            profile = LearnerProfile()
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), profile)
            ui.choose_world(0)
            ui.start_lesson(0)
            ui.activity = Activity(WORLDS[0].lessons[0], "K:0", "story",
                                   profile, rng=Random(0))
            ui.activity.questions = tuple(sorted(ui.activity.questions,
                                                 key=lambda question: bool(question.generator)))
            ui.activity._shuffle_choices()
            ui.render()
            skip = next(rect for rect, _, label, _ in ui.buttons if label == "Skip")
            ui.handle(pygame.event.Event(
                pygame.FINGERDOWN, touch_id=1, finger_id=1,
                x=skip.centerx / WIDTH, y=skip.centery / HEIGHT))
            self.assertEqual(ui.activity.stage, "feedback")
            self.assertIn("Skipped", ui.notice)
            self.assertEqual(profile.history, [])
            ui.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1,
                                         pos=skip.center, touch=True))
            self.assertEqual(ui.activity.stage, "feedback")

            ui.render()
            continue_button = next(
                rect for rect, _, label, _ in ui.buttons if label == "Continue")
            ui.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1,
                                         pos=continue_button.center))
            self.assertTrue(ui.activity.unscored_review)
            self.assertTrue(ui.show_hint)
            self.assertIn("Same question, fewer choices", ui.screen_text())
            self.assertIn("No star or evidence", ui.screen_text())
            ui.render()
            self.assertEqual(len(ui.activity.display_choices), 2)
            ui.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_3, unicode="3"))
            self.assertEqual(ui.activity.stage, "question")
            ui.skip()
            ui.advance()
            self.assertEqual(ui.activity.index, 1)
            self.assertEqual(profile.history, [])
        finally:
            pygame.quit()

    def test_extra_practice_is_labeled_and_shows_hint(self):
        pygame.init()
        try:
            profile = LearnerProfile()
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), profile)
            ui.choose_world(0)
            ui.start_lesson(0)
            ui.activity = Activity(WORLDS[0].lessons[0], "K:0", "story",
                                   profile, rng=Random(6))
            ui.activity.questions = tuple(sorted(ui.activity.questions,
                                                 key=lambda question: not bool(question.generator)))
            ui.activity._shuffle_choices()
            ui.skip()
            ui.advance()
            self.assertEqual(ui.activity.stage_name, "Extra practice")
            self.assertTrue(ui.show_hint)
            self.assertIn("Extra practice", ui.screen_text())
            self.assertIn("earns no star", ui.screen_text())
            self.assertIn(ui.activity.question.hint, ui.screen_text())
            with patch.object(ui, "text", wraps=ui.text) as text:
                ui.render()
            self.assertTrue(any("Extra practice (no star)" in call.args[0]
                                for call in text.call_args_list))
        finally:
            pygame.quit()

    def test_build_tiles_with_keyboard_only(self):
        pygame.init()
        try:
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())
            with patch("game_ui.save_profile"):
                ui.choose_world(0)
                ui.start_lesson(7)
                target = ui.activity.question.answer
                ui.render()
                ui.selected = next(i for i, button in enumerate(ui.buttons) if button[2] == "Use tiles")

                def key(code):
                    ui.render()
                    ui.handle(pygame.event.Event(pygame.KEYDOWN, key=code, unicode=""))

                key(pygame.K_RETURN)
                for letter in target:
                    ui.render()
                    ui.selected = next(i for i, button in enumerate(ui.buttons)
                                       if button[2] == letter)
                    key(pygame.K_RETURN)
                self.assertEqual(ui.typed_answer, target)
                key(pygame.K_RETURN)
                self.assertEqual(ui.activity.stage, "feedback")
                self.assertTrue(ui.profile.history[-1].aided)
        finally:
            pygame.quit()

    def test_interactive_sound_boxes_with_mouse_and_keyboard(self):
        pygame.init()
        try:
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())
            with patch("game_ui.save_profile"):
                ui.choose_world(0)
                ui.start_lesson(10)
                select_question(ui, "at")

                def click(label):
                    ui.render()
                    rect = next(rect for rect, _, text, _ in ui.buttons if text == label)
                    ui.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1,
                                                 pos=rect.center))

                def press(label):
                    ui.render()
                    ui.selected = next(i for i, button in enumerate(ui.buttons)
                                       if button[2] == label)
                    ui.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN,
                                                 unicode=""))

                click("short a")
                click("t")
                self.assertEqual(ui.typed_answer, "short a | t")
                click("Check sounds")
                self.assertEqual(ui.activity.stage, "feedback")
                self.assertIn("/short a/ | /t/", ui.activity.feedback)
                click("Continue")

                ui.start_lesson(10)
                select_question(ui, "up", seed=2)
                press("short u")
                press("t")
                ui.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_BACKSPACE,
                                             unicode=""))
                press("p")
                self.assertEqual(ui.typed_answer, "short u | p")
                press("Check sounds")
                self.assertEqual(ui.activity.stage, "feedback")
        finally:
            pygame.quit()

    def test_rhyme_production_accepts_a_reviewed_word_by_keyboard(self):
        pygame.init()
        try:
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())
            with patch("game_ui.save_profile"):
                ui.choose_world(0)
                ui.start_lesson(4)
                select_question(ui, "hen")
                ui.render()
                for char in "pen":
                    ui.handle(pygame.event.Event(pygame.KEYDOWN, key=ord(char),
                                                 unicode=char))
                ui.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN,
                                             unicode=""))
                self.assertEqual(ui.activity.stage, "feedback")
                self.assertIn("pen rhymes with hen", ui.activity.feedback)
        finally:
            pygame.quit()

    def test_tile_building_with_mouse_and_keyboard_persists_aided_results(self):
        pygame.init()
        try:
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "progress.json"
                with patch("game_ui.save_profile", side_effect=lambda p: save_profile(p, path)):
                    ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())

                    def click(label):
                        ui.render()
                        rect = next(rect for rect, _, text, _ in ui.buttons if text == label)
                        ui.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=rect.center))

                    ui.choose_mode("story")
                    ui.choose_world(2)
                    ui.start_lesson(7)
                    for _ in range(ui.activity.question_count):
                        target = ui.activity.question.answer
                        click("Use tiles")
                        self.assertTrue(ui.activity.aided)
                        for letter in target:
                            click(letter)
                        self.assertEqual(ui.typed_answer, target)
                        ui.render()
                        ui.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_BACKSPACE, unicode=""))
                        self.assertEqual(ui.typed_answer, target[:-1])
                        click(target[-1])
                        click("Check answer")
                        self.assertEqual(ui.activity.stage, "feedback")
                        click("Continue")
                    saved = load_profile(path)
                    self.assertEqual(ui.activity.stage, "complete")
                    self.assertEqual(saved.stars["2:7"], 0)
                    self.assertEqual(saved.evidence["RF.2.3b"].aided_correct, 5)
        finally:
            pygame.quit()

    def test_adult_fluency_observation_can_be_saved(self):
        pygame.init()
        try:
            profile = LearnerProfile()
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), profile)
            ui.start_fluency()
            ui.fluency_words_read = "12"
            ui.fluency_correct_words = "10"
            ui.fluency_self_corrections = "2"
            ui.fluency_rereading = True
            ui.fluency_expression = True
            with patch("game_ui.save_profile"):
                ui.save_fluency()
            self.assertEqual(len(profile.fluency_observations), 1)
            observation = profile.fluency_observations[0]
            self.assertEqual(observation.words_read, 12)
            self.assertEqual(observation.correct_words, 10)
            self.assertEqual(observation.accuracy, 10 / 12)
            ui.back()
            ui.show_progress()
            with patch.object(ui, "text", wraps=ui.text) as text:
                ui.render()
            lines = [call.args[0] for call in text.call_args_list]
            self.assertTrue(any("Latest oral reading: 83%" in line for line in lines))
        finally:
            pygame.quit()

    def test_progress_overview_shows_saved_counts_and_pages(self):
        pygame.init()
        try:
            profile = LearnerProfile()
            profile.record("RF.1.3a", True, False)
            profile.record("RF.1.3a", False, False)
            profile.record("RF.1.3a", True, True)
            profile.award_stars("1:0", 2)
            for index in range(6):
                profile.record(f"skill{index}", True, False)
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), profile)
            ui.show_progress()
            with patch.object(ui, "text", wraps=ui.text) as text:
                ui.render()
            lines = [call.args[0] for call in text.call_args_list]
            total_lessons = sum(len(world.lessons) for world in WORLDS)
            self.assertIn(f"Story stars: 2 | Lessons complete: 0/{total_lessons}", lines)
            self.assertIn("Unaided C/I: 1/1", lines)
            self.assertIn("Aided C/I: 1/0", lines)
            self.assertIn("Weighted mastery / readiness", lines)
            self.assertIn("60% - practicing", lines)
            next_page = next(action for _, action, label, _ in ui.buttons if label == "Next")
            next_page()
            ui.render()
            self.assertEqual(ui.progress_page, 1)
            self.assertTrue(any(label == "Previous" for _, _, label, _ in ui.buttons))
            ui.back()
            self.assertEqual(ui.page, "home")
            ui.profile = LearnerProfile()
            ui.show_progress()
            with patch.object(ui, "text", wraps=ui.text) as text:
                ui.render()
            self.assertIn("No practice recorded yet.", [call.args[0] for call in text.call_args_list])
        finally:
            pygame.quit()

    def test_all_lesson_pages_are_reachable_and_keep_original_indices(self):
        pygame.init()
        try:
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())
            for world in range(4):
                ui.choose_world(world)
                ui.render()
                self.assertEqual(ui.lesson_page, 0)
                self.assertTrue(any(label == "Next" for _, _, label, _ in ui.buttons))
                next_button = next(action for _, action, label, _ in ui.buttons if label == "Next")
                next_button()
                ui.render()
                self.assertEqual(ui.lesson_page, 1)
                last_lesson = ui.buttons[3][1]
                last_lesson()
                self.assertEqual(ui.activity.lesson_id, f"{WORLDS[world].grade}:7")
                ui.back()
                self.assertEqual(ui.lesson_page, 1)
                ui.render()
                previous = next(action for _, action, label, _ in ui.buttons if label == "Previous")
                previous()
                self.assertEqual(ui.lesson_page, 0)
        finally:
            pygame.quit()

    def test_expanded_questions_fit_the_activity_card(self):
        pygame.init()
        try:
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())
            for world_index, world in enumerate(WORLDS):
                for lesson_index, lesson in enumerate(world.lessons):
                    self.assertLessEqual(ui.title_font.size(lesson.title)[0], 804)
                    self.assertLessEqual(ui.small.size(f"Next: {lesson.title}")[0], 430)
                    if world.grade == "3" and lesson.title in (
                            "Prefixes and suffixes", "Spell multisyllabic words"):
                        self.assertLessEqual(ui.wrap(lesson.teaching, 270, 260, 755), 515)
                    activity = Activity(
                        lesson, f"{world.grade}:{lesson_index}", "story",
                        LearnerProfile(),
                        rng=Random(world_index * 100 + lesson_index))
                    questions = lesson.questions + tuple(
                        question for question in activity.questions
                        if question.generator)
                    for question in questions:
                        with self.subTest(grade=world.grade, lesson=lesson.title, question=question.prompt):
                            y = 240
                            if question.passage:
                                y = ui.wrap(question.passage, 270, y, 755, ui.small) + 8
                            y = ui.wrap(question.prompt, 270, y, 755, ui.font) + 10
                            if question.tiles:
                                y += 53
                            y = ui.wrap("Hint: " + question.hint, 270, y, 755, ui.small) + 5
                            self.assertLessEqual(y, 330 if question.kind == "spelling" else 410)
                            for index, choice in enumerate(question.choices):
                                label = f"{index + 1}. {choice}"
                                font = ui.button_font if ui.button_font.size(label)[0] <= 209 else ui.small
                                self.assertLessEqual(font.size(label)[0], 209)
        finally:
            pygame.quit()

    def test_all_generated_dictation_prompts_fit_with_hints(self):
        pygame.init()
        try:
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())
            for world_index, title in ((2, "Complex vowel teams"), (3, "Multisyllabic decoding")):
                world = WORLDS[world_index]
                lesson = next(lesson for lesson in world.lessons if lesson.title == title)
                template = next(q for q in lesson.questions if q.generator == "spelling")
                activity = Activity(lesson, f"{world.grade}:generated", "story",
                                    LearnerProfile(), rng=Random(0))
                for word in WORD_BANK[template.pattern]:
                    with self.subTest(word=word), patch("reading_adventure.generate_word", return_value=word):
                        question = activity._generate_question(template)
                        y = ui.wrap(question.prompt, 270, 240, 755, ui.font) + 10
                        y = ui.wrap("Hint: " + question.hint, 270, y, 755, ui.small) + 5
                        self.assertLessEqual(y, 330)
        finally:
            pygame.quit()

    def test_activity_controls_remain_large_enough(self):
        pygame.init()
        try:
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())
            for world in range(4):
                ui.choose_world(world)
                for index in range(len(WORLDS[world].lessons)):
                    ui.start_lesson(index)
                    ui.render()
                    for rect, _, label, _ in ui.buttons:
                        with self.subTest(world=world, lesson=index, button=label):
                            self.assertGreaterEqual(rect.width, 44)
                            self.assertGreaterEqual(rect.height, 44)
            ui.choose_world(1)
            ui.start_lesson(3)
            select_question(ui, "stop")
            ui.toggle_tiles()
            ui.render()
            for rect, _, _, _ in ui.buttons:
                self.assertGreaterEqual(min(rect.width, rect.height), 44)
        finally:
            pygame.quit()

    def test_profile_and_typed_spelling_keyboard(self):
        pygame.init()
        try:
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "progress.json"
                with patch("game_ui.save_profile", side_effect=lambda p: save_profile(p, path)):
                    ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())

                    def key(keycode, char=""):
                        ui.render()
                        ui.handle(pygame.event.Event(pygame.KEYDOWN, key=keycode, unicode=char))

                    ui.edit_profile()
                    for _ in range(6):
                        key(pygame.K_BACKSPACE)
                    for char in "Sam":
                        key(ord(char.lower()), char)
                    key(pygame.K_RETURN)
                    key(pygame.K_TAB)
                    key(pygame.K_RETURN)
                    self.assertEqual((ui.profile.name, ui.profile.grade), ("Sam", "1"))
                    self.assertEqual(load_profile(path).grade, "1")
                    ui.choose_mode("story")
                    ui.choose_world(1)
                    ui.start_lesson(3)
                    select_question(ui, "stop")
                    for char in "stp":
                        key(ord(char), char)
                    key(pygame.K_RETURN)
                    self.assertIn("missing", ui.notice)
                    for _ in range(3):
                        key(pygame.K_BACKSPACE)
                    for char in "stop":
                        key(ord(char), char)
                    key(pygame.K_RETURN)
                    self.assertEqual(ui.activity.stage, "feedback")
                    self.assertEqual(len(load_profile(path).history), 2)
        finally:
            pygame.quit()

    def test_spelling_answer_can_be_entered_by_touch_or_physical_keyboard(self):
        pygame.init()
        try:
            for method in ("touch", "keyboard"):
                with self.subTest(method=method):
                    profile = LearnerProfile()
                    ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), profile)
                    ui.choose_world(0)
                    ui.start_lesson(7)
                    select_question(ui, "hen")
                    ui.render()
                    ui.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1,
                                                 pos=(350, 425)))
                    ui.render()
                    self.assertTrue(any(label == "h" for _, _, label, _ in ui.buttons))
                    for char in "hen":
                        if method == "touch":
                            rect = next(rect for rect, _, label, _ in ui.buttons if label == char)
                            ui.handle(pygame.event.Event(pygame.FINGERDOWN,
                                                         x=rect.centerx / WIDTH,
                                                         y=rect.centery / HEIGHT))
                        else:
                            ui.handle(pygame.event.Event(pygame.KEYDOWN,
                                                         key=ord(char), unicode=char))
                        ui.render()
                    self.assertEqual(ui.typed_answer, "hen")
                    if method == "touch":
                        rect = next(rect for rect, _, label, _ in ui.buttons if label == "Check answer")
                        ui.handle(pygame.event.Event(pygame.FINGERDOWN,
                                                     x=rect.centerx / WIDTH,
                                                     y=rect.centery / HEIGHT))
                    else:
                        ui.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, unicode=""))
                    self.assertEqual(ui.activity.stage, "feedback")
                    self.assertFalse(profile.history[-1].aided)
        finally:
            pygame.quit()

    def test_constructed_response_accepts_full_sentences_and_punctuation(self):
        pygame.init()
        try:
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())
            ui.choose_world(3)
            ui.start_lesson(14)
            question = next(q for q in WORLDS[3].lessons[14].questions
                            if q.minimum_response_sentences == 2)
            ui.activity.questions = (question,)
            ui.activity.index = 0
            ui.activity.semantic_scorer = None
            ui.prepare_question_input()
            ui.render()
            answer = ("water carried soil away. engineers restored bends and added stones. "
                      "erosion slowed and fish pools formed.")
            for char in answer:
                ui.handle(pygame.event.Event(pygame.KEYDOWN, key=ord(char), unicode=char))
            self.assertEqual(ui.typed_answer, answer)
            ui.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, unicode=""))
            self.assertEqual(ui.activity.stage, "feedback")
            self.assertTrue(ui.profile.history[-1].correct)
        finally:
            pygame.quit()

    def test_on_screen_keyboard_edits_and_reviews_constructed_responses(self):
        pygame.init()
        try:
            profile = LearnerProfile()
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), profile)
            ui.choose_world(3)
            ui.start_lesson(14)
            question = next(q for q in WORLDS[3].lessons[14].questions
                            if q.minimum_response_sentences == 2)
            ui.activity.questions = (question,)
            ui.activity.index = 0
            ui.activity.semantic_scorer = None
            ui.prepare_question_input()
            ui.render()

            def tap(label):
                ui.render()
                rect = next(rect for rect, _, text, _ in ui.buttons if text == label)
                ui.handle(pygame.event.Event(pygame.FINGERDOWN, x=rect.centerx / WIDTH,
                                             y=rect.centery / HEIGHT))

            tap("Keyboard")
            answer = ("water carried soil away. engineers restored bends and added stones. "
                      "erosion slowed and fish pools formed.")
            for char in answer:
                if char in " .":
                    tap("Space" if char == " " else ".")
                else:
                    ui.handle(pygame.event.Event(pygame.KEYDOWN, key=ord(char), unicode=char))
            tap("Erase")
            self.assertEqual(ui.typed_answer, answer[:-1])
            tap(".")
            tap("Done")
            self.assertEqual(ui.typed_answer, answer)
            tap("Keyboard")
            tap("Check answer")
            self.assertEqual(ui.activity.stage, "feedback")
            self.assertTrue(profile.history[-1].correct)
            self.assertFalse(profile.history[-1].aided)
        finally:
            pygame.quit()

    def test_keyboard_can_review_long_answers_and_shows_length_limit(self):
        pygame.init()
        try:
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())
            ui.choose_world(3)
            ui.start_lesson(14)
            ui.typed_answer = ("water carried soil away " * 15).strip()
            self.assertEqual(" ".join(line.strip() for line in ui.answer_lines()), ui.typed_answer)
            ui.typed_answer = "w" * 500
            ui.open_keyboard()
            ui.render()
            self.assertGreater(len(ui.answer_lines()), 3)
            earlier = next(action for _, action, label, _ in ui.buttons if label == "Earlier")
            earlier()
            self.assertEqual(ui.keyboard_scroll, 1)
            later = next(action for _, action, label, _ in ui.buttons if label == "Later")
            later()
            self.assertEqual(ui.keyboard_scroll, 0)
            ui.append_answer("a")
            self.assertEqual(len(ui.typed_answer), 500)
            self.assertIn("500 characters", ui.notice)
        finally:
            pygame.quit()

    def test_long_constructed_prompt_and_hint_leave_answer_visible(self):
        pygame.init()
        try:
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())
            ui.choose_world(3)
            ui.start_lesson(14)
            question = next(q for q in WORLDS[3].lessons[14].questions
                            if q.prompt.startswith("Give one text detail"))
            ui.activity.questions = (question,)
            ui.activity.index = 0
            ui.prepare_question_input()
            ui.show_hint = True
            bottom = ui.render_reading_passage(question.passage, 270, 240, 755) + 8
            bottom = ui.wrap(question.prompt, 270, bottom, 755, ui.font) + 10
            bottom = ui.wrap("Hint: " + question.hint, 270, bottom, 755, ui.small) + 5
            ui.render()
            self.assertGreaterEqual(ui.answer_input_rect.top, bottom)
            self.assertLessEqual(ui.answer_input_rect.bottom, 477)
        finally:
            pygame.quit()

    def test_typing_after_using_hint_returns_enter_to_check_answer(self):
        pygame.init()
        try:
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())
            with patch("game_ui.save_profile"):
                ui.choose_world(1)
                ui.start_lesson(3)
                ui.render()
                ui.selected = next(i for i, button in enumerate(ui.buttons) if button[2] == "Hint")
                ui.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, unicode=""))
                self.assertTrue(ui.show_hint)
                for char in ui.activity.question.answer:
                    ui.render()
                    ui.handle(pygame.event.Event(pygame.KEYDOWN, key=ord(char), unicode=char))
                ui.render()
                ui.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, unicode=""))
                self.assertEqual(ui.activity.stage, "feedback")
        finally:
            pygame.quit()

    def test_hint_is_not_repeated_in_feedback(self):
        pygame.init()
        try:
            profile = LearnerProfile()
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), profile)
            ui.choose_world(0)
            ui.start_lesson(0)
            ui.activity = Activity(WORLDS[0].lessons[0], "K:0", "story",
                                   profile, rng=Random(0))
            question = ui.activity.question
            ui.hint()
            wrong = next(choice for choice in question.choices if choice != question.answer)
            with patch("game_ui.save_profile"):
                ui.answer(wrong)
            with patch.object(ui, "wrap", wraps=ui.wrap) as wrap:
                ui.render()
            hints = [call.args[0] for call in wrap.call_args_list
                     if question.hint in call.args[0]]
            self.assertEqual(hints, ["Hint: " + question.hint])
            self.assertEqual(ui.notice, "Not quite. Try again!")
        finally:
            pygame.quit()

    def test_hint_does_not_display_answer_letter_tiles(self):
        pygame.init()
        try:
            profile = LearnerProfile()
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), profile)
            ui.choose_world(0)
            ui.start_lesson(0)
            question = next(q for q in WORLDS[0].lessons[0].questions
                            if q.tiles and q.kind == "choice")
            ui.activity.questions = (question,)
            ui.activity.index = 0
            ui.hint()
            with patch("pygame.draw.rect", wraps=pygame.draw.rect) as draw_rect:
                ui.render()
            self.assertFalse(any(call.args[1] == (221, 240, 251)
                                 for call in draw_rect.call_args_list))
        finally:
            pygame.quit()

    def test_story_and_academy_keyboard_flow(self):
        pygame.init()
        try:
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "progress.json"
                with patch("game_ui.save_profile", side_effect=lambda p: save_profile(p, path)):
                    ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())

                    def key(keycode, char=""):
                        ui.render()
                        ui.handle(pygame.event.Event(pygame.KEYDOWN, key=keycode, unicode=char))

                    def answer_current():
                        question = ui.activity.question
                        if question.kind == "spelling":
                            for char in question.answer:
                                key(ord(char), char)
                            key(pygame.K_RETURN)
                        else:
                            index = ui.activity.display_choices.index(question.answer)
                            key(pygame.K_1 + index)

                    key(pygame.K_RETURN)
                    self.assertEqual(ui.page, "worlds")
                    key(pygame.K_RETURN)
                    self.assertEqual(ui.page, "lessons")
                    key(pygame.K_RETURN)
                    for _ in range(ui.activity.question_count):
                        answer_current()
                        self.assertEqual(ui.activity.stage, "feedback")
                        key(pygame.K_RETURN)
                    self.assertEqual(load_profile(path).stars["K:0"], 5)
                    key(pygame.K_RETURN)
                    self.assertEqual(ui.page, "lessons")

                    ui.choose_mode("academy")
                    ui.choose_world(1)
                    ui.start_lesson(0)
                    key(pygame.K_RETURN)
                    self.assertEqual(ui.activity.stage_name, "Guided")
                    for _ in range(ui.activity.question_count):
                        answer_current()
                        key(pygame.K_RETURN)
                    self.assertEqual(ui.activity.stage, "complete")
                    self.assertEqual(load_profile(path).evidence["RF.1.3b"].aided_correct, 2)
        finally:
            pygame.quit()

    def test_generated_multisyllabic_sound_tiles_fit_the_activity_card(self):
        pygame.init()
        try:
            lesson = next(lesson for lesson in WORLDS[3].lessons
                          if lesson.title == "Multisyllabic decoding")
            activity = Activity(lesson, "3:generated", "story",
                                LearnerProfile(), rng=Random(4))
            activity.index = next(
                i for i, question in enumerate(activity.questions)
                if question.generator == "segmenting")
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), activity.profile)
            ui.activity = activity
            ui.page = "activity"
            ui.world_index = 3
            ui.prepare_question_input()
            ui.render()
            tile_buttons = ui.buttons[:len(activity.question.tiles)]
            self.assertEqual(len(tile_buttons), len(activity.question.tiles))
            for rect, _, _, _ in tile_buttons:
                self.assertGreaterEqual(rect.left, 238)
                self.assertLessEqual(rect.right, WIDTH)
                self.assertGreaterEqual(rect.width, 44)
        finally:
            pygame.quit()

    def test_save_failure_is_visible(self):
        pygame.init()
        try:
            ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())
            with patch("game_ui.save_profile", side_effect=OSError("disk full")):
                ui.persist()
            self.assertIn("disk full", ui.save_error)
        finally:
            pygame.quit()


if __name__ == "__main__":
    unittest.main()
