"""Pygame presentation; all game rules live outside the display layer."""
import pygame

from curriculum import WORLDS
from reading_adventure import make_activity
from storage import load_profile, save_profile

WIDTH, HEIGHT = 1100, 720
INK = (35, 54, 80)
BLUE = (48, 116, 178)
WHITE = (255, 255, 255)
PALE = (236, 247, 252)
YELLOW = (255, 219, 112)


class ReadingUI:
    def __init__(self, screen, profile):
        self.screen = screen
        self.profile = profile
        self.title_font = pygame.font.SysFont("arial", 38, bold=True)
        self.font = pygame.font.SysFont("arial", 26)
        self.small = pygame.font.SysFont("arial", 20)
        self.button_font = pygame.font.SysFont("arial", 24, bold=True)
        self.page = "home"
        self.mode = "story"
        self.world_index = 0
        self.activity = None
        self.buttons = []
        self.selected = 0
        self.notice = ""
        self.save_error = ""
        self.show_hint = False
        self.typed_answer = ""
        self.profile_name = profile.name
        self.profile_grade = profile.grade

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

    def button(self, label, rect, action, color=BLUE):
        self.buttons.append((pygame.Rect(rect), action, label, color))

    def draw_buttons(self):
        if self.buttons:
            self.selected %= len(self.buttons)
        for i, (rect, _, label, color) in enumerate(self.buttons):
            pygame.draw.rect(self.screen, color, rect, border_radius=12)
            if i == self.selected:
                pygame.draw.rect(self.screen, YELLOW, rect.inflate(6, 6), 4, border_radius=14)
            image = self.button_font.render(label, True, WHITE)
            self.screen.blit(image, image.get_rect(center=rect.center))

    def go_home(self):
        self.page = "home"
        self.selected = 0
        self.notice = ""

    def choose_mode(self, mode):
        self.mode = mode
        self.page = "worlds"
        self.selected = 0
        self.notice = ""

    def choose_world(self, index):
        self.world_index = index
        self.page = "lessons"
        self.selected = 0
        self.notice = ""

    def edit_profile(self):
        self.profile_name = self.profile.name
        self.profile_grade = self.profile.grade
        self.page = "profile"
        self.selected = 0
        self.notice = ""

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
        self.activity = make_activity(self.profile, self.world_index, index, self.mode)
        self.page = "activity"
        self.selected = 0
        self.show_hint = False
        self.notice = ""
        self.typed_answer = ""

    def back(self):
        self.selected = 0
        self.notice = ""
        if self.page == "activity":
            self.page = "lessons"
        elif self.page == "lessons":
            self.page = "worlds"
        else:
            self.page = "home"

    def begin(self):
        self.activity.begin()
        self.show_hint = True
        self.selected = 0

    def hint(self):
        self.notice = self.activity.hint()
        self.show_hint = True

    def speaker(self):
        self.notice = "Read-aloud is not available yet. Ask a grown-up to read with you!"

    def answer(self, choice):
        try:
            self.activity.answer(choice)
        except ValueError as exc:
            self.notice = str(exc)
            return
        self.notice = self.activity.feedback
        self.persist()
        self.selected = 0

    def submit_typed(self):
        self.answer(self.typed_answer)

    def advance(self):
        self.activity.advance()
        self.show_hint = False
        self.notice = ""
        self.selected = 0
        self.typed_answer = ""
        if self.activity.stage == "complete":
            self.persist()

    def render(self):
        self.buttons = []
        self.screen.fill(PALE)
        pygame.draw.rect(self.screen, BLUE, (0, 0, WIDTH, 80))
        self.text("Tony's Reading Adventure", 32, 18, self.title_font, WHITE)
        if self.page == "home":
            self.text("Choose your reading adventure!", 60, 120, self.title_font)
            self.wrap(f"Tony says: {self.profile.name}, every try helps your brain grow!", 60, 185, 900)
            self.button("Story Mode", (100, 280, 400, 90), lambda: self.choose_mode("story"))
            self.button("Reading Academy", (600, 280, 400, 90), lambda: self.choose_mode("academy"))
            self.wrap("Story: explore worlds and earn stars. Academy: learn, practice together, then try on your own.",
                      100, 420, 900)
            self.button(f"Reader: {self.profile.name} | Grade {self.profile.grade}",
                        (100, 525, 500, 60), self.edit_profile)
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
        elif self.page == "worlds":
            self.text("Choose a world", 60, 105, self.title_font)
            for i, world in enumerate(WORLDS):
                x, y = 60 + (i % 2) * 510, 185 + (i // 2) * 135
                label = f"Grade {world.grade}: {world.name}"
                self.button(label, (x, y, 470, 95), lambda i=i: self.choose_world(i))
            self.button("Back", (60, 540, 160, 55), self.back)
        elif self.page == "lessons":
            world = WORLDS[self.world_index]
            self.text(world.name, 60, 103, self.title_font)
            self.wrap(world.description, 60, 155, 950)
            for i, lesson in enumerate(world.lessons):
                stars = self.profile.stars.get(f"{world.grade}:{i}", 0)
                suffix = f"  ({stars}/3 stars)" if self.mode == "story" else ""
                self.button(lesson.title + suffix, (70, 205 + i * 76, 600, 60),
                            lambda i=i: self.start_lesson(i))
                evidence = self.profile.evidence.get(lesson.skill)
                if evidence:
                    readiness = "ready" if evidence.ready else "practicing"
                    self.text(f"{int(evidence.mastery * 100)}% - {readiness}", 700, 222 + i * 76, self.small)
            self.button("Back", (70, 520, 160, 55), self.back)
        else:
            self.render_activity()
        self.draw_buttons()
        self.text("Tab / arrows: choose   Enter / Space: select   Esc: back",
                  32, 680, self.small)
        if self.save_error:
            pygame.draw.rect(self.screen, (153, 43, 43), (0, 640, WIDTH, 35))
            self.wrap(self.save_error, 12, 645, WIDTH - 24, self.small, WHITE)
        pygame.display.flip()

    def render_activity(self):
        a = self.activity
        world = WORLDS[self.world_index]
        self.text(f"{world.name}  |  {a.stage_name}", 45, 98, self.small)
        self.text(a.lesson.title, 45, 128, self.title_font)
        pygame.draw.rect(self.screen, WHITE, (35, 190, 1030, 425), border_radius=18)
        if a.stage == "teaching":
            self.text("Let's learn together!", 65, 215, self.font)
            self.wrap(a.lesson.teaching, 65, 260, 945)
            self.button("Try guided practice", (65, 500, 300, 58), self.begin)
        elif a.stage == "complete":
            self.text("Adventure complete! Great work!", 65, 225, self.title_font)
            if a.mode == "story":
                self.text(f"You earned {a.earned} of {len(a.lesson.questions)} stars this time.", 65, 300)
                self.text("Your best stars are saved.", 65, 345)
            else:
                self.text("You finished teaching, guided, and independent practice!", 65, 300)
            self.button("Choose another lesson", (65, 500, 360, 58), self.back)
        else:
            q = a.question
            self.text(f"Question {a.index + 1} of {len(a.lesson.questions)}  |  {q.skill}",
                      65, 205, self.small)
            y = 240
            if q.passage:
                y = self.wrap(q.passage, 65, y, 955, self.font) + 8
            y = self.wrap(q.prompt, 65, y, 955, self.font) + 10
            if self.show_hint and q.tiles:
                for i, tile in enumerate(q.tiles):
                    box = pygame.Rect(65 + i * 56, y, 46, 42)
                    pygame.draw.rect(self.screen, (221, 240, 251), box, border_radius=7)
                    pygame.draw.rect(self.screen, BLUE, box, 2, border_radius=7)
                    image = self.font.render(tile, True, INK)
                    self.screen.blit(image, image.get_rect(center=box.center))
                y += 50
            if self.show_hint:
                y = self.wrap("Hint: " + q.hint, 65, y, 950, self.small) + 5
            if a.stage == "question":
                if q.kind == "spelling":
                    pygame.draw.rect(self.screen, PALE, (65, 395, 400, 55), border_radius=8)
                    self.text(self.typed_answer or "Type your word", 80, 407, self.font)
                    self.button("Check answer", (490, 395, 235, 55), self.submit_typed)
                else:
                    for i, choice in enumerate(q.choices):
                        self.button(f"{i + 1}. {choice}", (65 + i * 300, 410, 275, 55),
                                    lambda choice=choice: self.answer(choice))
                self.button("Hint (H)", (65, 525, 175, 52), self.hint, (105, 93, 161))
                self.button("Speaker (R)", (255, 525, 210, 52), self.speaker, (105, 93, 161))
            else:
                self.button("Continue", (65, 525, 200, 52), self.advance)
            if self.notice:
                self.wrap(self.notice, 65, 477, 945, self.small, (35, 103, 70))
        self.button("Back", (860, 625, 170, 45), self.back)

    def handle(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, action, _, _ in self.buttons:
                if rect.collidepoint(event.pos):
                    action()
                    break
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.back()
            elif event.key in (pygame.K_TAB, pygame.K_RIGHT, pygame.K_DOWN):
                self.selected = (self.selected + 1) % max(1, len(self.buttons))
            elif event.key in (pygame.K_LEFT, pygame.K_UP):
                self.selected = (self.selected - 1) % max(1, len(self.buttons))
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and self.buttons and not (
                    event.key == pygame.K_SPACE and self.page == "profile"):
                self.buttons[self.selected][1]()
            elif self.page == "profile":
                if event.key == pygame.K_BACKSPACE:
                    self.profile_name = self.profile_name[:-1]
                elif len(self.profile_name) < 24 and getattr(event, "unicode", "") in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 -'":
                    self.profile_name += getattr(event, "unicode", "")
            elif self.page == "activity" and self.activity.stage == "question":
                if self.activity.question.kind == "spelling":
                    if event.key == pygame.K_BACKSPACE:
                        self.typed_answer = self.typed_answer[:-1]
                    elif len(self.typed_answer) < 24 and getattr(event, "unicode", "").isascii() and getattr(event, "unicode", "").isalpha():
                        self.typed_answer += event.unicode
                elif event.key == pygame.K_h:
                    self.hint()
                elif event.key == pygame.K_r:
                    self.speaker()
                elif pygame.K_1 <= event.key <= pygame.K_9:
                    index = event.key - pygame.K_1
                    if index < len(self.activity.question.choices):
                        self.answer(self.activity.question.choices[index])


def run():
    # Do not silently overwrite an unreadable or corrupt save.
    profile = load_profile()
    pygame.init()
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
        pygame.quit()
