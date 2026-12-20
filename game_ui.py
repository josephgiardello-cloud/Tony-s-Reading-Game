"""Pygame presentation; all game rules live outside the display layer."""
import pygame
from datetime import datetime, timezone

from curriculum import WORLDS
from learning import FluencyObservation, fluency_trend
from phonics_engine import phonemes
from curriculum.reading_collection import paired_text_for_passage, text_for_passage
from placement import PlacementCheck
from reading_adventure import lesson_progress, make_activity, recommended_lesson
from semantic_scoring import LocalNliScorer
from storage import load_profile, save_profile
from voice import LocalVoice
from visuals import background, character, companion, font, world_card

WIDTH, HEIGHT = 1100, 720
INK = (35, 54, 80)
BLUE = (31, 94, 157)
GREEN = (31, 112, 61)
RED = (153, 43, 43)
TILE_COLORS = (BLUE, (165, 44, 80), GREEN, (112, 65, 151))
WHITE = (255, 255, 255)
PALE = (236, 247, 252)
YELLOW = (255, 219, 112)
LESSONS_PER_PAGE = 4
SKILLS_PER_PAGE = 5
ADULT_BUTTON = (835, 17, 230, 44)
ADULT_HOLD_MS = 2000
CONSTRUCTED_LIMIT = 500


def _choice_only_production_skill(skill):
    if not skill.startswith(("W.", "SL.")):
        return False
    questions = [question for world in WORLDS for lesson in world.lessons
                 if lesson.skill == skill for question in lesson.questions]
    return bool(questions) and all(question.kind == "choice" for question in questions)


class ReadingUI:
    def __init__(self, screen, profile):
        self.screen = screen
        self.profile = profile
        self.voice = LocalVoice()
        self.backgrounds = [background(i, (WIDTH, HEIGHT)) for i in range(4)]
        self.characters = [character(i, (225, 325)) for i in range(4)]
        self.world_cards = [world_card(image, (470, 95)) for image in self.backgrounds]
        story_character = self.characters[0]
        self.story_character = None
        if story_character is not None:
            scale = min(170 / story_character.get_width(), 230 / story_character.get_height())
            self.story_character = pygame.transform.smoothscale(
                story_character, (round(story_character.get_width() * scale),
                                  round(story_character.get_height() * scale)))
        self.wash = pygame.Surface((WIDTH, HEIGHT - 80), pygame.SRCALPHA)
        self.wash.fill((250, 253, 255, 200))
        self.title_font = font(38)
        self.font = font(26)
        self.small = font(20)
        self.button_font = font(24)
        self.page = "home"
        self.mode = "story"
        self.world_index = 0
        self.lesson_page = 0
        self.progress_page = 0
        self.activity = None
        self.semantic_scorer = LocalNliScorer()
        self.placement_check = None
        self.buttons = []
        self.button_art = {}
        self.quiet_buttons = set()
        self.adult_hold_source = None
        self.adult_hold_started = None
        self.selected = 0
        self.notice = ""
        self.status = ""
        self.save_error = ""
        self.show_hint = False
        self.typed_answer = ""
        self.keyboard_open = False
        self.keyboard_scroll = 0
        self.answer_input_rect = None
        self.tile_choices = ()
        self.tile_used = []
        self.tile_mode = False
        self.profile_name = profile.name
        self.profile_grade = profile.grade
        self.fluency_world_index = next(
            (index for index, world in enumerate(WORLDS) if world.grade == profile.grade),
            0)
        self.fluency_passage_index = 0
        self.fluency_field = "words_read"
        self.fluency_words_read = ""
        self.fluency_correct_words = ""
        self.fluency_self_corrections = ""
        self.fluency_rereading = False
        self.fluency_expression = False
        self.fluency_reading_time = ""
        self.fluency_substitutions = ""
        self.fluency_omissions = ""
        self.fluency_insertions = ""
        self.fluency_reading_number = 1
        self.fluency_reading_time = ""
        self.fluency_substitutions = ""
        self.fluency_omissions = ""
        self.fluency_insertions = ""

    def persist(self):
        try:
            save_profile(self.profile)
            self.save_error = ""
        except OSError as exc:
            self.save_error = f"Progress not saved: {exc}"

    def text(self, text, x, y, font=None, color=INK):
        font = font or self.font
        self.screen.blit(font.render(str(text), True, color), (x, y))

    def wrap(self, text, x, y, width, font=None, color=INK):
        font = font or self.font
        line = ""
        for word in text.split():
            trial = f"{line} {word}".strip()
            if line and font.size(trial)[0] > width:
                self.text(line, x, y, font, color)
                y += font.get_linesize()
                line = word
            else:
                line = trial
        if line:
            self.text(line, x, y, font, color)
            y += font.get_linesize()
        return y

    def render_reading_passage(self, passage, x, y, width):
        paired = paired_text_for_passage(passage)
        if paired is not None:
            first, second = paired
            column_width = (width - 20) // 2
            bottoms = []
            for column_x, text in ((x, first), (x + column_width + 20, second)):
                bottoms.append(self._render_reading_text(text, column_x, y, column_width))
            return max(bottoms)
        text = text_for_passage(passage)
        if text is not None:
            return self._render_reading_text(text, x, y, width)
        return self.wrap(passage, x, y, width, self.small) + 8

    def _render_reading_text(self, text, x, y, width):
        y = self.wrap(text.title, x, y, width, self.small, BLUE) + 2
        features = ", ".join(text.features)
        if features:
            y = self.wrap("Features: " + features, x, y, width, self.small) + 2
        y = self.wrap(text.passage, x, y, width, self.small) + 4
        if text.caption:
            y = self.wrap("Caption: " + text.caption, x, y, width, self.small) + 4
        return y

    def button(self, label, rect, action, color=BLUE, quiet=False):
        if quiet:
            self.quiet_buttons.add(len(self.buttons))
        self.buttons.append((pygame.Rect(rect), action, label, color))

    def draw_buttons(self):
        if self.buttons:
            self.selected %= len(self.buttons)
        mouse = pygame.mouse.get_pos()
        for i, (rect, _, label, color) in enumerate(self.buttons):
            hovered = rect.collidepoint(mouse) and pygame.mouse.get_focused()
            quiet = i in self.quiet_buttons
            if quiet:
                fill = (224, 236, 244) if hovered else (244, 248, 251)
                pygame.draw.rect(self.screen, fill, rect, border_radius=12)
                pygame.draw.rect(self.screen, (190, 207, 220), rect, 2, border_radius=12)
            elif i in self.button_art:
                pygame.draw.rect(self.screen, (36, 75, 96), rect.move(0, 5), border_radius=15)
                self.screen.blit(self.button_art[i], rect)
                pygame.draw.rect(self.screen, WHITE, rect, 2, border_radius=15)
            else:
                pygame.draw.rect(self.screen, (36, 75, 96), rect.move(0, 5), border_radius=15)
                fill = tuple(min(255, component + 18) for component in color) if hovered else color
                pygame.draw.rect(self.screen, fill, rect, border_radius=15)
                highlight = tuple(min(255, component + 40) for component in fill)
                pygame.draw.line(self.screen, highlight, (rect.x + 18, rect.y + 4),
                                 (rect.right - 18, rect.y + 4), 2)
            if hovered and not quiet:
                pygame.draw.rect(self.screen, WHITE, rect.inflate(2, 2), 2, border_radius=15)
            if i == self.selected:
                pygame.draw.rect(self.screen, YELLOW, rect.inflate(6, 6), 4, border_radius=14)
                pygame.draw.rect(self.screen, INK, rect.inflate(10, 10), 2, border_radius=17)
            font = self.button_font if self.button_font.size(label)[0] <= rect.width - 16 else self.small
            image = font.render(label, True, INK if quiet else WHITE)
            self.screen.blit(image, image.get_rect(center=rect.center))

    def go_home(self):
        self.voice.stop()
        self.cancel_adult_hold()
        self.page = "home"
        self.selected = 0
        self.notice = ""

    def choose_mode(self, mode):
        self.cancel_adult_hold()
        self.mode = mode
        self.page = "worlds"
        self.selected = 0
        self.notice = ""

    def choose_world(self, index):
        self.world_index = index
        self.lesson_page = 0
        self.page = "lessons"
        self.selected = 0
        self.notice = ""

    def change_lesson_page(self, delta):
        pages = (len(WORLDS[self.world_index].lessons) + LESSONS_PER_PAGE - 1) // LESSONS_PER_PAGE
        self.lesson_page = max(0, min(pages - 1, self.lesson_page + delta))
        self.selected = 0

    def edit_profile(self):
        self.profile_name = self.profile.name
        self.profile_grade = self.profile.grade
        self.page = "profile"
        self.selected = 0
        self.notice = ""

    def show_progress(self):
        self.page = "progress"
        self.progress_page = 0
        self.selected = 0
        self.notice = ""

    def start_fluency(self):
        self.page = "fluency"
        self.fluency_world_index = next(
            (index for index, world in enumerate(WORLDS) if world.grade == self.profile.grade),
            0)
        self.fluency_passage_index = 0
        self.fluency_field = "words_read"
        self.fluency_words_read = ""
        self.fluency_correct_words = ""
        self.fluency_self_corrections = ""
        self.fluency_rereading = False
        self.fluency_expression = False
        self.fluency_reading_number = 1
        self.fluency_reading_time = ""
        self.fluency_substitutions = ""
        self.fluency_omissions = ""
        self.fluency_insertions = ""
        self.selected = 0
        self.notice = ""

    def fluency_passages(self):
        world = WORLDS[self.fluency_world_index]
        passages = []
        for lesson in world.lessons:
            for question in lesson.questions:
                if question.passage and question.passage not in passages:
                    passages.append((lesson.title, question.passage))
        return passages

    def change_fluency_world(self):
        self.fluency_world_index = (self.fluency_world_index + 1) % len(WORLDS)
        self.fluency_passage_index = 0
        self.notice = ""

    def change_fluency_passage(self, delta):
        passages = self.fluency_passages()
        if passages:
            self.fluency_passage_index = (
                (self.fluency_passage_index + delta) % len(passages))
        self.notice = ""

    def save_fluency(self):
        try:
            words_read = int(self.fluency_words_read)
            correct_words = int(self.fluency_correct_words)
            self_corrections = int(self.fluency_self_corrections or "0")
            reading_time = int(self.fluency_reading_time or "0")
            substitutions = int(self.fluency_substitutions or "0")
            omissions = int(self.fluency_omissions or "0")
            insertions = int(self.fluency_insertions or "0")
        except ValueError:
            self.notice = "Enter whole numbers for words read, correct words, and self-corrections."
            return
        if words_read < 1 or words_read > 1000:
            self.notice = "Words read must be from 1 to 1000."
            return
        if correct_words < 0 or correct_words > words_read:
            self.notice = "Correct words must be between 0 and words read."
            return
        if self_corrections < 0:
            self.notice = "Self-corrections cannot be negative."
            return
        if (reading_time < 0 or substitutions < 0 or omissions < 0 or insertions < 0):
            self.notice = "Reading time and error counts cannot be negative."
            return
        passages = self.fluency_passages()
        if not passages:
            self.notice = "Choose a world that has connected text."
            return
        lesson_title, passage = passages[
            self.fluency_passage_index % len(passages)]
        self.fluency_reading_number = max(
            (item.reading_number for item in self.profile.fluency_observations
             if item.passage == passage),
            default=0,
        ) + 1
        observation = FluencyObservation(
            WORLDS[self.fluency_world_index].grade,
            lesson_title,
            passage,
            words_read,
            correct_words,
            self.fluency_rereading,
            self.fluency_expression,
            self_corrections,
            datetime.now(timezone.utc).isoformat(),
            reading_time,
            substitutions,
            omissions,
            insertions,
            self.fluency_reading_number,
        )
        self.profile.record_fluency(observation)
        self.persist()
        self.notice = "Oral reading observation saved."

    def change_progress_page(self, delta):
        pages = max(1, (len(self.profile.evidence) + SKILLS_PER_PAGE - 1) // SKILLS_PER_PAGE)
        self.progress_page = max(0, min(pages - 1, self.progress_page + delta))
        self.selected = 0

    def next_grade(self):
        grades = ("K", "1", "2", "3")
        self.profile_grade = grades[(grades.index(self.profile_grade) + 1) % len(grades)]

    def save_learner(self):
        name = self.profile_name.strip()
        if not name:
            self.notice = "Please enter a name or nickname."
            return
        self.profile.name = name
        self.profile.grade = self.profile_grade
        self.persist()
        self.go_home()

    def start_lesson(self, index):
        self.activity = make_activity(
            self.profile, self.world_index, index, self.mode,
            semantic_scorer=self.semantic_scorer)
        grade = WORLDS[self.world_index].grade
        completed, total = lesson_progress(self.profile, self.activity.lesson_id, self.activity.lesson)
        changed = False
        if completed < total and self.profile.active_lessons.get(grade) != index:
            self.profile.active_lessons[grade] = index
            changed = True
        if grade in self.profile.placement:
            del self.profile.placement[grade]
            changed = True
        if changed:
            self.persist()
        self.page = "activity"
        self.selected = 0
        self.show_hint = False
        self.notice = ""
        self.prepare_question_input()

    def start_placement(self):
        self.voice.stop()
        self.placement_check = PlacementCheck(WORLDS[self.world_index])
        self.page = "placement"
        self.selected = 0
        self.notice = ""

    def answer_placement(self, choice):
        self.voice.stop()
        self.placement_check.answer(choice)
        self.selected = 0
        if self.placement_check.complete:
            for (index, question), result in zip(
                    self.placement_check.probes, self.placement_check.results):
                if result is not None:
                    self.profile.diagnostic_results[question.skill] = result
            suggestion = self.placement_check.suggestion()
            if suggestion is not None:
                self.profile.placement[self.placement_check.world.grade] = suggestion
                self.persist()

    def prepare_question_input(self):
        self.typed_answer = ""
        self.keyboard_open = False
        self.keyboard_scroll = 0
        self.tile_used = []
        self.tile_choices = ()
        self.tile_mode = False
        if (self.activity.stage == "question" and
                self.activity.question.kind == "segmenting"):
            self.tile_choices = self.activity.question.tiles
            self.tile_mode = True

    def back(self):
        self.voice.stop()
        self.cancel_adult_hold()
        self.selected = 0
        self.notice = ""
        if self.page in ("activity", "placement"):
            self.page = "lessons"
        elif self.page == "lessons":
            self.page = "worlds"
        else:
            self.page = "home"

    def begin(self):
        self.activity.begin()
        self.prepare_question_input()
        self.show_hint = True
        self.selected = 0

    def hint(self):
        self.activity.hint()
        self.notice = ""
        self.show_hint = True

    def toggle_voice(self):
        if self.voice.enabled:
            self.voice.disable()
            self.status = "Local voice is off."
            return
        try:
            self.voice.enable()
        except RuntimeError as exc:
            self.status = str(exc)
            return
        self.status = "Local voice enabled for this session. Press F2 to read the screen."

    def cancel_adult_hold(self):
        self.adult_hold_source = None
        self.adult_hold_started = None

    def start_adult_hold(self, source):
        if self.adult_hold_source != source:
            self.adult_hold_source = source
            self.adult_hold_started = pygame.time.get_ticks()

    def finish_adult_hold(self, source, inside=True):
        if self.adult_hold_source != source:
            return
        elapsed = pygame.time.get_ticks() - self.adult_hold_started
        self.cancel_adult_hold()
        if self.page == "home" and inside and elapsed >= ADULT_HOLD_MS:
            self.open_adult_menu()

    def open_adult_menu(self):
        self.page = "adult_menu"
        self.selected = 0
        self.notice = ""

    def speak_text(self, text):
        try:
            self.voice.speak(text)
        except (RuntimeError, ValueError, OSError) as exc:
            if self.page == "activity":
                self.notice = str(exc)
            else:
                self.status = str(exc)
            return
        if self.page == "activity" and self.activity.stage == "question":
            self.activity.aided = True

    def screen_text(self):
        if self.page == "home":
            completed, total = self.curriculum_progress()
            status = " All curriculum lessons are complete; choose any lesson to review." if completed == total else ""
            return (f"Tony's Reading Adventure. Reader {self.profile.name}, grade {self.profile.grade}. "
                    "Choose Start Story to explore worlds and earn stars, or Reading Academy "
                    "for teaching and guided practice. For grown-up tools, hold the Adults "
                    "button or hold Enter for two seconds, then release."
                    + status)
        if self.page == "adult_menu":
            return ("Grown-up tools: reader profile, record oral reading, parent progress, "
                    "and local voice. Back returns to the reading choices.")
        if self.page == "worlds":
            return "Choose a world. " + ". ".join(f"Grade {w.grade}, {w.name}" for w in WORLDS)
        if self.page == "lessons":
            world = WORLDS[self.world_index]
            lessons = world.lessons
            start = self.lesson_page * LESSONS_PER_PAGE
            index = recommended_lesson(self.profile, world)
            suggestion = (f" Next lesson: {lessons[index].title}." if index is not None
                          else " All lessons are complete. Choose one for review.")
            return ("Choose a lesson." + suggestion + " Find a starting lesson offers an optional check. " +
                    ". ".join(lesson.title for lesson in lessons[start:start + LESSONS_PER_PAGE]))
        if self.page == "profile":
            return f"Reader profile. Name {self.profile_name}. Grade {self.profile_grade}."
        if self.page == "fluency":
            world = WORLDS[self.fluency_world_index]
            passages = self.fluency_passages()
            if passages:
                lesson_title, passage = passages[
                    self.fluency_passage_index % len(passages)]
                return (f"Adult oral reading observation. Grade {world.grade}. "
                        f"{lesson_title}. Passage: {passage}. Enter words read, "
                        "correct words, and self-corrections. This is separate from "
                        "automated comprehension accuracy.")
            return "Adult oral reading observation. Choose a grade with connected text."
        if self.page == "progress":
            items = sorted(self.profile.evidence.items())
            start = self.progress_page * SKILLS_PER_PAGE
            details = [
                f"{skill}: {e.correct} correct and {e.incorrect} incorrect unaided; "
                f"{e.aided_correct} correct and {e.aided_incorrect} incorrect with help; "
                f"weighted practice accuracy {int(e.mastery * 100)} percent; " +
                ("choice practice only; writing or discussion is not assessed."
                 if _choice_only_production_skill(skill)
                 else f"{'ready' if e.ready else 'practicing'}.")
                for skill, e in items[start:start + SKILLS_PER_PAGE]
            ]
            completed, total = self.curriculum_progress()
            fluency = ""
            if self.profile.fluency_observations:
                latest = self.profile.fluency_observations[-1]
                fluency = (f" Latest oral reading accuracy "
                           f"{int(latest.accuracy * 100)} percent.")
            return (f"Reader progress. {completed} of {total} lessons complete. "
                    f"{sum(self.profile.stars.values())} best story stars. " +
                    (" ".join(details) if details else "No practice recorded yet.") +
                    fluency)
        if self.page == "placement":
            check = self.placement_check
            if check.complete:
                suggestion = check.suggestion()
                if suggestion is None:
                    return "No new suggestion. Choose a lesson or try again; any earlier suggestion is unchanged."
                title = check.world.lessons[suggestion].title
                return f"Suggested starting lesson: {title}. This is not a diagnosis. You may choose any lesson."
            question = check.question
            choices = " ".join(f"Choice {i + 1}: {choice}."
                               for i, choice in enumerate(check.choices))
            return (f"Starting-point check, question {len(check.results) + 1} of {len(check.probes)}. "
                    "This is not a diagnosis. No mastery evidence or stars are recorded. "
                    f"{question.passage} {question.prompt} {choices} Skip if unsure.")
        a = self.activity
        if a.stage == "teaching":
            observation = (
                f" Optional adult activity, not recorded: {a.lesson.adult_observation}"
                if a.lesson.adult_observation else ""
            )
            return f"{a.lesson.title}. Teaching. {a.lesson.teaching}{observation}"
        if a.stage == "complete":
            completed, total = lesson_progress(self.profile, a.lesson_id, a.lesson)
            curriculum_done, curriculum_total = self.curriculum_progress()
            result = f"You earned {a.earned} stars. " if a.mode == "story" else ""
            celebration = (" All curriculum lessons are complete; you can review anytime."
                           if curriculum_done == curriculum_total else "")
            observation = (
                f" Optional adult activity, not recorded: {a.lesson.adult_observation}"
                if a.mode == "academy" and a.lesson.adult_observation else ""
            )
            return (f"Practice complete. {result}{completed} of {total} lesson items "
                    "answered correctly on a first try." + celebration + observation)
        if a.stage == "feedback":
            return a.feedback + " Continue to the next question."
        q = a.question
        options = " ".join(
            f"Choice {i + 1}: {choice}."
            for i, choice in enumerate(a.display_choices))
        passage_text = q.passage
        paired = paired_text_for_passage(q.passage)
        if paired is not None:
            first, second = paired
            passage_text = (
                f"{first.title}. {first.passage} "
                f"Paired text: {second.title}. {second.passage}"
            )
        hint = " Hint: " + q.hint if self.show_hint else ""
        entry = ""
        if q.kind == "spelling":
            entry = " Your letters: " + (" ".join(self.typed_answer) if self.typed_answer else "empty") + "."
        elif q.kind == "segmenting":
            entry = " Your sound boxes: " + (self.typed_answer or "empty") + "."
        elif q.kind == "rhyme":
            entry = " Your rhyme: " + (self.typed_answer or "empty") + "."
        elif q.kind == "constructed":
            entry = " Your answer: " + (self.typed_answer or "empty") + "."
        if q.kind in ("spelling", "rhyme", "constructed") and not self.tile_mode:
            entry += (" On-screen keyboard is open." if self.keyboard_open else
                      " Type on your keyboard or open the on-screen keyboard.")
        if a.unscored_review:
            prefix = "Easier practice. Same question, fewer choices. No star or evidence is recorded. "
        elif a.extra_question:
            prefix = "Extra practice. This question counts as help and earns no star. "
        else:
            prefix = ""
        return f"{prefix}{passage_text} {q.prompt} {options}{hint}{entry}"

    def speaker(self):
        self.speak_text(self.screen_text())

    def answer(self, choice):
        self.voice.stop()
        try:
            self.activity.answer(choice)
        except ValueError as exc:
            self.notice = str(exc)
            return
        self.notice = self.activity.feedback
        if (self.show_hint and self.activity.stage == "question" and
                self.activity.question.kind == "choice"):
            self.notice = "Not quite. Try again!"
        self.persist()
        self.selected = 0
        if self.voice.enabled:
            self.speak_text(self.notice)

    def submit_typed(self):
        self.keyboard_open = False
        self.answer(self.typed_answer)

    def open_keyboard(self):
        self.keyboard_open = True
        self.keyboard_scroll = 0
        self.selected = 0
        self.notice = ""

    def close_keyboard(self):
        self.keyboard_open = False
        self.selected = 0

    def append_answer(self, char):
        limit = CONSTRUCTED_LIMIT if self.activity.question.kind == "constructed" else 24
        if len(self.typed_answer) >= limit:
            self.notice = f"Answer is limited to {limit} characters."
            return
        self.typed_answer += char
        self.keyboard_scroll = 0
        self.notice = ""
        self.selected = next((i for i, (_, action, _, _) in enumerate(self.buttons)
                              if action == self.submit_typed), self.selected)

    def erase_answer(self):
        self.typed_answer = self.typed_answer[:-1]
        self.keyboard_scroll = 0
        self.notice = ""
        self.selected = next((i for i, (_, action, _, _) in enumerate(self.buttons)
                              if action == self.submit_typed), self.selected)

    def answer_lines(self):
        lines = [""]
        for char in self.typed_answer:
            if self.small.size(lines[-1] + char)[0] > 725:
                split = lines[-1].rfind(" ")
                if split > 0:
                    remainder = lines[-1][split + 1:]
                    lines[-1] = lines[-1][:split]
                    lines.append(remainder)
                else:
                    lines.append("")
            lines[-1] += char
        return lines

    def scroll_answer(self, delta):
        self.keyboard_scroll = max(0, min(max(0, len(self.answer_lines()) - 3),
                                          self.keyboard_scroll + delta))

    def skip(self):
        self.voice.stop()
        try:
            self.activity.skip()
        except ValueError as exc:
            self.notice = str(exc)
            return
        self.notice = self.activity.feedback
        self.persist()
        self.show_hint = False
        self.selected = 0

    def toggle_tiles(self):
        if self.tile_mode:
            self.tile_mode = False
        elif self.typed_answer:
            self.notice = "Clear your typed word before using tiles."
            return
        else:
            self.tile_choices = self.activity.use_tiles()
            self.tile_used = []
            self.tile_mode = True
        self.notice = ""
        self.selected = 0

    def add_tile(self, index):
        if index not in self.tile_used:
            if (self.activity.question.kind == "segmenting" and
                    len(self.tile_used) >= len(phonemes(self.activity.question.answer))):
                return
            self.tile_used.append(index)
            if self.activity.question.kind == "segmenting":
                self.typed_answer = " | ".join(self.tile_choices[i] for i in self.tile_used)
            else:
                self.typed_answer += self.tile_choices[index]
            self.notice = ""
            self.selected = 0

    def undo_tile(self):
        if self.tile_used:
            self.tile_used.pop()
            if self.activity.question.kind == "segmenting":
                self.typed_answer = " | ".join(self.tile_choices[i] for i in self.tile_used)
            else:
                self.typed_answer = self.typed_answer[:-1]
            self.notice = ""

    def advance(self):
        self.voice.stop()
        self.activity.advance()
        self.show_hint = self.activity.extra_question is not None
        self.notice = ""
        self.selected = 0
        self.prepare_question_input()
        if self.activity.stage == "complete":
            self.persist()

    def render(self):
        self.buttons = []
        self.button_art = {}
        self.quiet_buttons = set()
        self.answer_input_rect = None
        error = self.voice.poll_error()
        if error:
            print(error)
            if self.page == "activity":
                self.notice = "Local voice failed. See the console for details."
            else:
                self.status = "Local voice failed. See the console for details."
        if self.page == "home":
            self.screen.fill((237, 245, 249))
        else:
            scene = self.world_index if self.page in ("activity", "lessons", "placement") else 1
            self.screen.blit(self.backgrounds[scene], (0, 0))
            if self.page != "activity":
                self.screen.blit(self.wash, (0, 80))
        pygame.draw.rect(self.screen, (197, 216, 222), (12, 16, 580, 58), border_radius=25)
        pygame.draw.rect(self.screen, WHITE, (12, 10, 580, 58), border_radius=25)
        self.text("Tony's Reading Adventure", 32, 17, self.title_font)
        pygame.draw.rect(self.screen, WHITE, (610, 10, 478, 58), border_radius=25)
        pygame.draw.polygon(self.screen, (237, 177, 42),
                            [(640, 20), (645, 29), (655, 30), (648, 37), (650, 47),
                             (640, 42), (631, 47), (633, 37), (625, 30), (635, 29)])
        self.text(f"Stars: {sum(self.profile.stars.values())}", 665, 26, self.small)
        if self.page == "activity":
            pygame.draw.rect(self.screen, (225, 233, 219), (820, 27, 235, 22), border_radius=10)
            completed = self.activity.question_count if self.activity.stage == "complete" else self.activity.index
            width = int(235 * completed / self.activity.question_count)
            if width:
                pygame.draw.rect(self.screen, (66, 157, 69), (820, 27, width, 22), border_radius=10)
        else:
            if self.page != "home":
                self.text("Local adventure", 835, 26, self.small)
        if self.page == "home":
            pygame.draw.rect(self.screen, (115, 145, 159), (67, 87, 966, 557), border_radius=10)
            pygame.draw.rect(self.screen, (255, 253, 245), (75, 95, 950, 540), border_radius=6)
            for y in range(195, 632, 72):
                pygame.draw.line(self.screen, (172, 210, 230), (154, y), (1012, y), 2)
                if y + 36 < 630:
                    for x in range(154, 1012, 18):
                        pygame.draw.line(self.screen, (225, 190, 195),
                                         (x, y + 36), (min(x + 9, 1012), y + 36), 1)
            pygame.draw.line(self.screen, (223, 157, 162), (150, 100), (150, 630), 2)
            for y in (190, 365, 540):
                pygame.draw.circle(self.screen, (195, 211, 217), (110, y), 12)
                pygame.draw.circle(self.screen, (237, 245, 249), (110, y), 8)
            self.text("Choose your adventure", 180, 110, self.title_font)
            completed, total = self.curriculum_progress()
            message = ("All lessons complete! Choose any lesson to review." if completed == total
                       else f"Welcome, {self.profile.name}! Grade {self.profile.grade}")
            self.wrap(message, 180, 158, 800, self.small)
            self.text("Story Mode", 180, 208, self.title_font)
            self.text("Explore worlds and earn stars.", 180, 257, self.font)
            if self.story_character is not None:
                self.screen.blit(self.story_character,
                                 self.story_character.get_rect(midbottom=(845, 405)))
            self.button("Start Story", (180, 305, 350, 60),
                        lambda: self.choose_mode("story"))
            self.text("Reading Academy", 180, 400, self.title_font)
            self.text("Learn and practice at your own pace.", 180, 449, self.font)
            self.button("Open Academy", (180, 498, 300, 60),
                        lambda: self.choose_mode("academy"), quiet=True)
            adult_label = "Adults: hold 2 sec"
            if (self.adult_hold_started is not None and
                    pygame.time.get_ticks() - self.adult_hold_started >= ADULT_HOLD_MS):
                adult_label = "Release to open"
            self.button(adult_label, ADULT_BUTTON, self.open_adult_menu, quiet=True)
        elif self.page == "adult_menu":
            self.text("Grown-up tools", 60, 115, self.title_font)
            self.wrap("Manage the reader profile, observations, progress, and optional local voice.",
                      60, 175, 950, self.font)
            self.button("Reader profile", (60, 270, 440, 60), self.edit_profile)
            self.button("Record oral reading", (550, 270, 440, 60), self.start_fluency, GREEN)
            self.button("Parent progress", (60, 370, 440, 60), self.show_progress)
            voice_label = "Turn local voice off" if self.voice.enabled else "Enable local voice"
            self.button(voice_label, (550, 370, 440, 60), self.toggle_voice, GREEN)
            self.text("Optional local voice; no internet.", 550, 445, self.small)
            self.button("Back", (60, 560, 180, 55), self.back)
        elif self.page == "profile":
            self.text("Your reader profile", 60, 120, self.title_font)
            self.text("Type a name or nickname (24 characters):", 60, 205)
            pygame.draw.rect(self.screen, WHITE, (60, 245, 500, 60), border_radius=8)
            self.text(self.profile_name or "_", 75, 258)
            self.text("Choose a grade:", 60, 335)
            self.button(f"Grade {self.profile_grade} (change)", (60, 380, 300, 60), self.next_grade)
            self.button("Save profile", (60, 485, 230, 60), self.save_learner)
            self.button("Cancel", (320, 485, 180, 60), self.back)
            if self.notice:
                self.text(self.notice, 60, 560, self.small)
        elif self.page == "fluency":
            self.text("Adult oral reading observation", 60, 105, self.title_font)
            world = WORLDS[self.fluency_world_index]
            self.button(f"Grade {world.grade}", (60, 155, 180, 50),
                        self.change_fluency_world, GREEN)
            passages = self.fluency_passages()
            if passages:
                lesson_title, passage = passages[
                    self.fluency_passage_index % len(passages)]
                self.text(lesson_title, 270, 165, self.small)
                existing_reads = sum(
                    item.passage == passage
                    for item in self.profile.fluency_observations)
                self.text(f"Reading {existing_reads + 1}", 550, 165, self.small)
                y = self.wrap(passage, 60, 220, 980, self.font) + 12
                self.text("Words read", 60, y)
                pygame.draw.rect(self.screen, WHITE, (60, y + 35, 300, 55),
                                 border_radius=8)
                self.button("", (60, y + 35, 300, 55),
                            lambda: setattr(self, "fluency_field", "words_read"))
                self.text(self.fluency_words_read or "_", 75, y + 47)
                self.text("Correct words", 390, y)
                pygame.draw.rect(self.screen, WHITE, (390, y + 35, 300, 55),
                                 border_radius=8)
                self.button("", (390, y + 35, 300, 55),
                            lambda: setattr(self, "fluency_field", "correct_words"))
                self.text(self.fluency_correct_words or "_", 405, y + 47)
                self.text("Self-corrections", 720, y)
                pygame.draw.rect(self.screen, WHITE, (720, y + 35, 300, 55),
                                 border_radius=8)
                self.button("", (720, y + 35, 300, 55),
                            lambda: setattr(self, "fluency_field", "self_corrections"))
                self.text(self.fluency_self_corrections or "0", 735, y + 47)
                toggles_y = y + 105
                reread_label = "Rereading: Yes" if self.fluency_rereading else "Rereading: No"
                expression_label = "Expression: Yes" if self.fluency_expression else "Expression: No"
                self.button(reread_label, (60, toggles_y, 300, 50),
                            lambda: setattr(self, "fluency_rereading", not self.fluency_rereading),
                            GREEN)
                self.button(expression_label, (390, toggles_y, 300, 50),
                            lambda: setattr(self, "fluency_expression", not self.fluency_expression),
                            GREEN)
                detail_y = toggles_y + 65
                detail_fields = (
                    ("reading_time", "Seconds", 60),
                    ("substitutions", "Substitutions", 310),
                    ("omissions", "Omissions", 560),
                    ("insertions", "Insertions", 810),
                )
                for field_name, label, field_x in detail_fields:
                    self.text(label, field_x, detail_y)
                    pygame.draw.rect(self.screen, WHITE, (field_x, detail_y + 30, 220, 50),
                                     border_radius=8)
                    value = getattr(self, "fluency_" + field_name)
                    self.text(value or "0", field_x + 15, detail_y + 42)
                    self.button("", (field_x, detail_y + 30, 220, 50),
                                lambda field_name=field_name:
                                setattr(self, "fluency_field", field_name),
                                BLUE)
                self.button("Previous passage", (60, 580, 220, 50),
                            lambda: self.change_fluency_passage(-1))
                self.button("Next passage", (300, 580, 220, 50),
                            lambda: self.change_fluency_passage(1))
                self.button("Save observation", (540, 580, 250, 50),
                            self.save_fluency, GREEN)
                self.button("Back", (810, 580, 160, 50), self.back)
            else:
                self.text("No connected text is available for this grade.", 60, 220)
                self.button("Back", (60, 580, 160, 50), self.back)
            if self.notice:
                self.text(self.notice, 60, 630, self.small)
        elif self.page == "progress":
            self.render_progress()
        elif self.page == "worlds":
            self.text("Choose a world", 60, 105, self.title_font)
            for i, world in enumerate(WORLDS):
                x, y = 60 + (i % 2) * 510, 185 + (i // 2) * 135
                label = f"Grade {world.grade}: {world.name}"
                self.button(label, (x, y, 470, 95), lambda i=i: self.choose_world(i))
                self.button_art[len(self.buttons) - 1] = self.world_cards[i]
            self.button("Back", (60, 540, 160, 55), self.back)
        elif self.page == "lessons":
            world = WORLDS[self.world_index]
            placement_index = self.profile.placement.get(world.grade)
            recommended_index = recommended_lesson(self.profile, world)
            self.text(world.name, 60, 103, self.title_font)
            if recommended_index is None:
                self.text("All lessons complete! Choose one to review.",
                          650, 113, self.small, GREEN)
            else:
                prefix = "Start" if placement_index == recommended_index else "Next"
                self.text(f"{prefix}: {world.lessons[recommended_index].title}",
                          650, 113, self.small, GREEN)
            self.wrap(world.description, 60, 155, 950)
            start = self.lesson_page * LESSONS_PER_PAGE
            page_count = (len(world.lessons) + LESSONS_PER_PAGE - 1) // LESSONS_PER_PAGE
            for row, lesson in enumerate(world.lessons[start:start + LESSONS_PER_PAGE]):
                i = start + row
                stars = self.profile.stars.get(f"{world.grade}:{i}", 0)
                suffix = f"  ({stars}/5 stars)" if self.mode == "story" else ""
                self.button(lesson.title + suffix, (70, 205 + row * 76, 600, 60),
                            lambda i=i: self.start_lesson(i))
                done, total = lesson_progress(self.profile, f"{world.grade}:{i}", lesson)
                status = "Complete" if done == total else "First try"
                self.text(f"{done}/{total} - {status}", 700, 222 + row * 76, self.small)
            self.text(f"Page {self.lesson_page + 1} of {page_count}", 470, 540, self.small)
            self.button("Back", (70, 575, 160, 55), self.back)
            if self.lesson_page > 0:
                self.button("Previous", (280, 575, 170, 55), lambda: self.change_lesson_page(-1))
            if self.lesson_page + 1 < page_count:
                self.button("Next", (500, 575, 170, 55), lambda: self.change_lesson_page(1))
            if recommended_index is not None:
                self.button("Start recommended", (690, 575, 330, 55),
                            lambda i=recommended_index: self.start_lesson(i), GREEN)
            self.button("Find a starting lesson", (690, 510, 330, 55),
                        self.start_placement, GREEN)
        elif self.page == "placement":
            self.render_placement()
        else:
            self.render_activity()
        self.draw_buttons()
        if self.page == "home" and self.adult_hold_started is not None:
            progress = min(1, (pygame.time.get_ticks() - self.adult_hold_started) / ADULT_HOLD_MS)
            pygame.draw.rect(self.screen, BLUE, (ADULT_BUTTON[0] + 8, ADULT_BUTTON[1] + 38,
                                                int((ADULT_BUTTON[2] - 16) * progress), 3))
        pygame.draw.rect(self.screen, WHITE, (15, 670, 1070, 42), border_radius=16)
        self.text("Tab / arrows: choose   Enter: select   F2: read screen   Esc: back",
                  32, 679, self.small)
        if self.status and self.page != "activity":
            pygame.draw.rect(self.screen, WHITE, (15, 647, 1070, 23), border_radius=5)
            self.text(self.status, 25, 647, self.small)
        if self.save_error:
            pygame.draw.rect(self.screen, (153, 43, 43), (0, 640, WIDTH, 35))
            self.wrap(self.save_error, 12, 645, WIDTH - 24, self.small, WHITE)
        pygame.display.flip()

    def curriculum_progress(self):
        counts = [lesson_progress(self.profile, f"{world.grade}:{index}", lesson)
                  for world in WORLDS for index, lesson in enumerate(world.lessons)]
        return sum(done == total for done, total in counts), len(counts)

    def render_progress(self):
        self.text("Reader progress", 60, 105, self.title_font)
        self.text(f"{self.profile.name} | Grade {self.profile.grade}", 60, 155)
        completed, total = self.curriculum_progress()
        self.text(f"Story stars: {sum(self.profile.stars.values())} | "
                  f"Lessons complete: {completed}/{total}", 60, 188, self.small)
        if self.profile.fluency_observations:
            latest = self.profile.fluency_observations[-1]
            accuracy = int(latest.accuracy * 100)
            wpm = f"{int(latest.words_per_minute)} WPM" if latest.words_per_minute else "timing not set"
            self.text(f"Latest oral reading: {accuracy}% accuracy | "
                      f"{latest.correct_words}/{latest.words_read} correct words | "
                      f"{latest.self_corrections} self-corrections | {wpm}",
                      60, 210, self.small)
            trend = fluency_trend(
                self.profile.fluency_observations, latest.passage)
            if trend["reads"] > 1:
                self.text(
                    f"Repeated-reading trend: accuracy "
                    f"{trend['accuracy_change']:+.0%}; "
                    f"WPM {trend['wpm_change']:+.0f}; "
                    f"errors {trend['error_change']:+d}",
                    60, 235, self.small)
        self.text("Weighted mastery / readiness", 725, 245, self.small)
        items = sorted(self.profile.evidence.items())
        if not items:
            self.text("No practice recorded yet.", 60, 265)
        start = self.progress_page * SKILLS_PER_PAGE
        for row, (skill, evidence) in enumerate(items[start:start + SKILLS_PER_PAGE]):
            y = 265 + row * 60
            pygame.draw.rect(self.screen, WHITE, (55, y, 990, 53), border_radius=8)
            self.text(skill, 70, y + 6, self.small)
            self.text(f"Unaided C/I: {evidence.correct}/{evidence.incorrect}", 230, y + 6, self.small)
            self.text(f"Aided C/I: {evidence.aided_correct}/{evidence.aided_incorrect}", 475, y + 6, self.small)
            attempts = evidence.correct + evidence.incorrect + evidence.aided_correct + evidence.aided_incorrect
            status = ("choice practice" if _choice_only_production_skill(skill)
                      else "ready" if evidence.ready else "practicing")
            label = f"{int(evidence.mastery * 100)}% - {status}" if attempts else "No attempts"
            self.text(label, 725, y + 6, self.small)
        pages = max(1, (len(items) + SKILLS_PER_PAGE - 1) // SKILLS_PER_PAGE)
        self.text(f"Page {self.progress_page + 1} of {pages} | C/I = correct/incorrect",
                  300, 555, self.small)
        self.button("Back", (70, 590, 160, 50), self.back)
        if self.progress_page > 0:
            self.button("Previous", (280, 590, 170, 50), lambda: self.change_progress_page(-1))
        if self.progress_page + 1 < pages:
            self.button("Next", (500, 590, 170, 50), lambda: self.change_progress_page(1))

    def render_placement(self):
        check = self.placement_check
        self.text(f"Grade {check.world.grade}: starting-point check", 60, 105, self.title_font)
        if check.complete:
            suggestion = check.suggestion()
            if suggestion is None:
                self.wrap("No new suggestion because every question was skipped. "
                          "Any earlier suggestion is unchanged. Choose any lesson or try again.",
                          60, 225, 950)
            else:
                title = check.world.lessons[suggestion].title
                self.wrap(f"Suggested starting lesson: {title}", 60, 225, 950, self.title_font)
                self.wrap("This is a quick check, not a diagnosis. You may choose any lesson.",
                          60, 310, 950)
            self.button("Back to lessons", (60, 540, 300, 58), self.back, GREEN)
            self.button("Try again", (390, 540, 220, 58), self.start_placement)
            return
        self.wrap("Four questions. A grown-up may read them. Skip if unsure. "
                  "No mastery evidence or stars are recorded.", 60, 165, 950)
        self.text(f"Question {len(check.results) + 1} of {len(check.probes)}",
                  60, 250, self.small)
        question = check.question
        y = 285
        if question.passage:
            y = self.wrap(question.passage, 60, y, 950) + 8
        self.wrap(question.prompt, 60, y, 950)
        for i, choice in enumerate(check.choices):
            self.button(f"{i + 1}. {choice}", (60 + i * 320, 420, 290, 58),
                        lambda choice=choice: self.answer_placement(choice))
        self.button("Skip", (60, 540, 150, 58), lambda: self.answer_placement(None), GREEN)
        self.button("Speaker (F2)", (240, 540, 220, 58), self.speaker, GREEN)
        self.button("Cancel", (490, 540, 180, 58), self.back)

    def render_activity(self):
        a = self.activity
        world = WORLDS[self.world_index]
        companion(self.screen, self.characters[self.world_index])
        pygame.draw.rect(self.screen, GREEN, (250, 85, 360, 42), border_radius=20)
        self.text(f"{world.name}  |  {a.stage_name}", 265, 93, self.small, WHITE)
        pygame.draw.rect(self.screen, WHITE, (238, 132, 828, 48), border_radius=16)
        self.text(a.lesson.title, 250, 135, self.title_font)
        pygame.draw.rect(self.screen, (146, 174, 185), (242, 195, 828, 425), border_radius=25)
        pygame.draw.rect(self.screen, WHITE, (238, 188, 828, 425), border_radius=25)
        pygame.draw.rect(self.screen, (196, 224, 240), (243, 193, 818, 415), 3, border_radius=23)
        if self.keyboard_open and a.stage == "question":
            self.render_keyboard()
            return
        if a.stage == "teaching":
            self.text("Let's learn together!", 270, 215, self.font)
            if a.lesson.adult_observation:
                y = self.wrap(a.lesson.teaching, 270, 260, 755, self.small) + 12
                self.wrap("Optional adult activity (not recorded): " +
                          a.lesson.adult_observation, 270, y, 755, self.small)
            else:
                self.wrap(a.lesson.teaching, 270, 260, 755)
            self.button("Try guided practice", (270, 525, 300, 58), self.begin, GREEN)
        elif a.stage == "complete":
            self.text("Practice complete! Great work!", 270, 225, self.title_font)
            if a.mode == "story":
                self.text(f"You earned {a.earned} of {a.question_count} stars this time.", 270, 300)
                self.text("Your best stars are saved.", 270, 345)
            else:
                self.wrap("You finished this Academy practice session!", 270, 285, 755, self.small)
                if a.lesson.adult_observation:
                    self.wrap("Optional adult activity (not recorded): " +
                              a.lesson.adult_observation, 270, 320, 755, self.small)
            completed, total = lesson_progress(self.profile, a.lesson_id, a.lesson)
            self.text(f"Lesson progress: {completed} of {total} first-try items.", 270, 405, self.small)
            if completed == total:
                curriculum_done, curriculum_total = self.curriculum_progress()
                message = ("All curriculum lessons complete! Review anytime."
                           if curriculum_done == curriculum_total else
                           "All lesson items complete! You can review anytime.")
                self.text(message, 270, 440, self.small, GREEN)
            self.button("Choose another lesson", (270, 525, 360, 58), self.back, GREEN)
        else:
            q = a.question
            if a.unscored_review:
                label = "Easier practice (not scored)"
            elif a.extra_question:
                label = "Extra practice (no star)"
            else:
                label = f"Question {a.index + 1} of {a.question_count}"
            self.text(label, 270, 205, self.small)
            y = 240
            if q.passage:
                y = self.render_reading_passage(q.passage, 270, y, 755) + 8
            y = self.wrap(q.prompt, 270, y, 755, self.font) + 10
            if self.show_hint:
                y = self.wrap("Hint: " + q.hint, 270, y, 755, self.small) + 5
            if a.stage == "question":
                if q.kind in ("spelling", "rhyme", "constructed"):
                    if q.kind == "spelling" and self.tile_mode:
                        for i, tile in enumerate(self.tile_choices):
                            rect = (270 + i * 55, 335, 48, 45)
                            if i in self.tile_used:
                                pygame.draw.rect(self.screen, (170, 185, 195), rect, border_radius=10)
                            else:
                                self.button(tile, rect, lambda i=i: self.add_tile(i),
                                            TILE_COLORS[i % len(TILE_COLORS)])
                        self.text("Choose tiles to build the word.", 560, 330, self.small)
                        self.text("Tiles count as help.", 560, 355, self.small)
                        for i in range(len(self.tile_choices)):
                            box = pygame.Rect(270 + i * 55, 400, 48, 55)
                            pygame.draw.rect(self.screen, PALE, box, border_radius=8)
                            pygame.draw.rect(self.screen, BLUE, box, 2, border_radius=8)
                            if i < len(self.typed_answer):
                                image = self.font.render(self.typed_answer[i], True, INK)
                                self.screen.blit(image, image.get_rect(center=box.center))
                    else:
                        input_y = max(400, y + 4)
                        self.answer_input_rect = pygame.Rect(270, input_y, 320, 55)
                        pygame.draw.rect(self.screen, (255, 242, 191),
                                         self.answer_input_rect, border_radius=8)
                        placeholder = ("Type a rhyming word" if q.kind == "rhyme"
                                       else "Type an answer" if q.kind == "constructed"
                                       else "Type your word")
                        preview = self.typed_answer or placeholder
                        truncated = False
                        while self.font.size(("..." if truncated else "") + preview)[0] > 290:
                            preview = preview[1:]
                            truncated = True
                        self.text(("..." if truncated else "") + preview, 285, input_y + 12, self.font)
                    input_y = 400 if self.tile_mode else self.answer_input_rect.y
                    self.button("Check answer", (620, input_y, 235, 55), self.submit_typed, GREEN)
                    if not self.tile_mode:
                        self.button("Keyboard", (865, input_y, 175, 55), self.open_keyboard)
                elif q.kind == "segmenting":
                    self.text("Choose one sound tile for each box, in order.", 270, 326, self.small)
                    tile_gap = 8
                    tile_count = len(self.tile_choices)
                    tile_width = min(
                        96, (755 - tile_gap * (tile_count - 1)) // tile_count)
                    tile_step = tile_width + tile_gap
                    tile_start = 270 + (755 - tile_width * tile_count -
                                         tile_gap * (tile_count - 1)) // 2
                    for i, tile in enumerate(self.tile_choices):
                        rect = (tile_start + i * tile_step, 350, tile_width, 48)
                        if i in self.tile_used:
                            pygame.draw.rect(self.screen, (170, 185, 195), rect, border_radius=10)
                            image = self.small.render(tile, True, INK)
                            self.screen.blit(image, image.get_rect(center=pygame.Rect(rect).center))
                        else:
                            self.button(tile, rect, lambda i=i: self.add_tile(i),
                                        TILE_COLORS[i % len(TILE_COLORS)])
                    sound_count = len(phonemes(q.answer))
                    box_width, gap = 88, 10
                    total_width = sound_count * box_width + (sound_count - 1) * gap
                    start_x = 270 + (755 - total_width) // 2
                    for i in range(sound_count):
                        box = pygame.Rect(start_x + i * (box_width + gap), 408,
                                          box_width, 52)
                        pygame.draw.rect(self.screen, PALE, box, border_radius=8)
                        pygame.draw.rect(self.screen, BLUE, box, 2, border_radius=8)
                        if i < len(self.tile_used):
                            image = self.small.render(self.tile_choices[self.tile_used[i]],
                                                      True, INK)
                            self.screen.blit(image, image.get_rect(center=box.center))
                    self.button("Check sounds", (270, 465, 235, 52), self.submit_typed, GREEN)
                else:
                    for i, choice in enumerate(a.display_choices):
                        self.button(f"{i + 1}. {choice}", (270 + i * 250, 410, 225, 58),
                                    lambda choice=choice: self.answer(choice))
                hint_label = "Hint" if q.kind in ("spelling", "rhyme", "constructed") else "Hint (H)"
                self.button(hint_label, (270, 535, 155, 52), self.hint, GREEN)
                self.button("Speaker (F2)", (435, 535, 170, 52), self.speaker, GREEN)
                if q.kind == "spelling":
                    label = "Type instead" if self.tile_mode else "Use tiles"
                    self.button(label, (615, 535, 170, 52), self.toggle_tiles, GREEN)
                    if self.tile_mode:
                        self.button("Undo tile", (795, 535, 170, 52), self.undo_tile, GREEN)
                elif q.kind == "segmenting":
                    self.button("Undo sound", (795, 535, 170, 52), self.undo_tile, GREEN)
                self.button("Skip", (970, 535, 90, 52), self.skip, GREEN)
            else:
                self.button("Continue", (270, 535, 200, 52), self.advance, GREEN)
            if self.notice:
                notice_x = 520 if q.kind == "segmenting" else 270
                notice_width = 500 if q.kind == "segmenting" else 755
                notice_color = RED if a.stage == "question" else (
                    BLUE if self.notice.startswith("Skipped.") else GREEN)
                self.wrap(self.notice, notice_x, 477, notice_width, self.small, notice_color)
        self.button("Back", (860, 615, 170, 50), self.back)

    def render_keyboard(self):
        self.text(self.activity.question.prompt, 270, 205, self.small)
        pygame.draw.rect(self.screen, (255, 242, 191), (270, 240, 755, 76), border_radius=8)
        lines = self.answer_lines()
        start = max(0, len(lines) - 3 - self.keyboard_scroll)
        for index, line in enumerate(lines[start:start + 3]):
            self.text(line, 285, 244 + index * self.small.get_linesize(), self.small)
        if not self.typed_answer:
            self.text("Your answer", 285, 244, self.small)
        if self.notice:
            self.text(self.notice, 270, 318, self.small, RED)
        elif len(lines) > 3:
            self.text(f"Lines {start + 1}-{min(start + 3, len(lines))} of {len(lines)}",
                      270, 318, self.small)
        self.button("Check answer", (870, 525, 170, 52), self.submit_typed, GREEN)
        self.button("Done", (760, 525, 105, 52), self.close_keyboard)
        self.button("Erase", (445, 525, 105, 52), self.erase_answer)
        if self.activity.question.kind == "constructed":
            self.button("Space", (270, 525, 100, 52), lambda: self.append_answer(" "))
            self.button(".", (375, 525, 65, 52), lambda: self.append_answer("."))
            self.button("Earlier", (555, 525, 105, 52), lambda: self.scroll_answer(1))
            self.button("Later", (665, 525, 90, 52), lambda: self.scroll_answer(-1))
        for row, letters in enumerate(("qwertyuiop", "asdfghjkl", "zxcvbnm")):
            start_x = 270 + (755 - (len(letters) * 65 + (len(letters) - 1) * 10)) // 2
            for index, letter in enumerate(letters):
                self.button(letter, (start_x + index * 75, 345 + row * 55, 65, 48),
                            lambda letter=letter: self.append_answer(letter), quiet=True)

    def _activate_button_at(self, position):
        for rect, action, _, _ in self.buttons:
            if rect.collidepoint(position):
                action()
                return
        if (self.page == "activity" and self.activity.stage == "question" and
                not self.keyboard_open and not self.tile_mode and
                self.activity.question.kind in ("spelling", "rhyme", "constructed") and
                self.answer_input_rect is not None and
                self.answer_input_rect.collidepoint(position)):
            self.open_keyboard()

    def handle(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if not getattr(event, "touch", False):
                if self.page == "home" and pygame.Rect(ADULT_BUTTON).collidepoint(event.pos):
                    self.start_adult_hold(("mouse", 1))
                else:
                    self.cancel_adult_hold()
                    self._activate_button_at(event.pos)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if not getattr(event, "touch", False):
                self.finish_adult_hold(("mouse", 1), pygame.Rect(ADULT_BUTTON).collidepoint(event.pos))
        elif event.type == pygame.MOUSEMOTION:
            if self.adult_hold_source == ("mouse", 1) and not pygame.Rect(ADULT_BUTTON).collidepoint(event.pos):
                self.cancel_adult_hold()
        elif event.type == pygame.FINGERDOWN:
            position = (int(event.x * self.screen.get_width()),
                        int(event.y * self.screen.get_height()))
            if self.page == "home" and pygame.Rect(ADULT_BUTTON).collidepoint(position):
                self.start_adult_hold(("finger", event.touch_id, event.finger_id))
            else:
                self.cancel_adult_hold()
                self._activate_button_at(position)
        elif event.type in (pygame.FINGERUP, pygame.FINGERMOTION):
            position = (int(event.x * self.screen.get_width()),
                        int(event.y * self.screen.get_height()))
            source = ("finger", event.touch_id, event.finger_id)
            inside = pygame.Rect(ADULT_BUTTON).collidepoint(position)
            if event.type == pygame.FINGERUP:
                self.finish_adult_hold(source, inside)
            elif self.adult_hold_source == source and not inside:
                self.cancel_adult_hold()
        elif event.type == pygame.WINDOWFOCUSLOST:
            self.cancel_adult_hold()
        elif event.type == pygame.KEYUP:
            self.finish_adult_hold(("key", event.key))
        elif event.type == pygame.KEYDOWN:
            if self.adult_hold_source != ("key", event.key):
                self.cancel_adult_hold()
            if event.key == pygame.K_F2:
                self.speaker()
            elif event.key == pygame.K_ESCAPE:
                if self.keyboard_open:
                    self.close_keyboard()
                else:
                    self.back()
            elif event.key in (pygame.K_TAB, pygame.K_RIGHT, pygame.K_DOWN):
                step = -1 if event.key == pygame.K_TAB and getattr(event, "mod", 0) & pygame.KMOD_SHIFT else 1
                self.selected = (self.selected + step) % max(1, len(self.buttons))
                if self.voice.enabled and self.buttons:
                    self.speak_text(self.buttons[self.selected][2])
            elif event.key in (pygame.K_LEFT, pygame.K_UP):
                self.selected = (self.selected - 1) % max(1, len(self.buttons))
                if self.voice.enabled and self.buttons:
                    self.speak_text(self.buttons[self.selected][2])
            elif (event.key == pygame.K_SPACE and self.page == "activity" and
                  self.activity.stage == "question" and self.activity.question.kind == "constructed" and
                  self.buttons and self.buttons[self.selected][1] == self.submit_typed):
                self.append_answer(" ")
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and self.buttons and not (
                    event.key == pygame.K_SPACE and self.page == "profile"):
                action = self.buttons[self.selected][1]
                if self.page == "home" and action == self.open_adult_menu:
                    self.start_adult_hold(("key", event.key))
                else:
                    action()
            elif self.page == "fluency":
                field_name = self.fluency_field
                current = getattr(self, f"fluency_{field_name}")
                if event.key == pygame.K_BACKSPACE:
                    setattr(self, f"fluency_{field_name}", current[:-1])
                elif getattr(event, "unicode", "").isdigit():
                    if len(current) < 4:
                        setattr(self, f"fluency_{field_name}", current + event.unicode)
            elif self.page == "profile":
                if event.key == pygame.K_BACKSPACE:
                    self.profile_name = self.profile_name[:-1]
                elif len(self.profile_name) < 24 and getattr(event, "unicode", "") in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 -'":
                    self.profile_name += getattr(event, "unicode", "")
            elif (self.page == "placement" and not self.placement_check.complete and
                  event.key in (pygame.K_1, pygame.K_2, pygame.K_3)):
                index = event.key - pygame.K_1
                if index < len(self.placement_check.choices):
                    self.answer_placement(self.placement_check.choices[index])
            elif self.page == "activity" and self.activity.stage == "question":
                if self.activity.question.kind in ("spelling", "segmenting", "rhyme", "constructed"):
                    if self.tile_mode and event.key == pygame.K_BACKSPACE:
                        self.undo_tile()
                    elif self.tile_mode:
                        return
                    elif event.key == pygame.K_BACKSPACE:
                        self.erase_answer()
                    else:
                        char = getattr(event, "unicode", "")
                        if (len(char) == 1 and char.isascii() and
                                (char.isalpha() or
                                 (self.activity.question.kind == "constructed" and
                                  (char.isdigit() or char in ".,!?;:'-")))):
                            self.append_answer(char)
                elif event.key == pygame.K_h:
                    self.hint()
                elif event.key == pygame.K_r:
                    self.speaker()
                elif pygame.K_1 <= event.key <= pygame.K_9:
                    index = event.key - pygame.K_1
                    if index < len(self.activity.display_choices):
                        self.answer(self.activity.display_choices[index])


def run():
    # Do not silently overwrite an unreadable or corrupt save.
    profile = load_profile()
    pygame.init()
    ui = None
    try:
        screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Tony's Reading Adventure")
        ui = ReadingUI(screen, profile)
        clock = pygame.time.Clock()
        running = True
        while running:
            ui.render()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                else:
                    ui.handle(event)
                    ui.render()
            clock.tick(60)
    finally:
        if ui is not None:
            ui.voice.disable()
        pygame.quit()
