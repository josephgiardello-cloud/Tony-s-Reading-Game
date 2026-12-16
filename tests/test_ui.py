import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
from game_ui import HEIGHT, WIDTH, ReadingUI
from learning import LearnerProfile
from storage import load_profile, save_profile


class UISmokeTests(unittest.TestCase):
    def test_story_and_academy_keyboard_flow(self):
        pygame.init()
        try:
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "progress.json"
                with patch("game_ui.save_profile", side_effect=lambda p: save_profile(p, path)):
                    ui = ReadingUI(pygame.display.set_mode((WIDTH, HEIGHT)), LearnerProfile())

                    def key(keycode):
                        ui.render()
                        ui.handle(pygame.event.Event(pygame.KEYDOWN, key=keycode))

                    key(pygame.K_RETURN)
                    self.assertEqual(ui.page, "worlds")
                    key(pygame.K_RETURN)
                    self.assertEqual(ui.page, "lessons")
                    key(pygame.K_RETURN)
                    for _ in range(3):
                        index = ui.activity.question.choices.index(ui.activity.question.answer)
                        key(pygame.K_1 + index)
                        self.assertEqual(ui.activity.stage, "feedback")
                        key(pygame.K_RETURN)
                    self.assertEqual(load_profile(path).stars["K:0"], 3)
                    key(pygame.K_RETURN)
                    self.assertEqual(ui.page, "lessons")

                    ui.choose_mode("academy")
                    ui.choose_world(1)
                    ui.start_lesson(0)
                    key(pygame.K_RETURN)
                    self.assertEqual(ui.activity.stage_name, "Guided")
                    for _ in range(3):
                        index = ui.activity.question.choices.index(ui.activity.question.answer)
                        key(pygame.K_1 + index)
                        key(pygame.K_RETURN)
                    self.assertEqual(ui.activity.stage, "complete")
                    self.assertEqual(load_profile(path).evidence["RF.1.3b"].aided_correct, 1)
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
