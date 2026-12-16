# Tony's Reading Adventure

A local-first Pygame reading game for Kindergarten through Grade 3. Explore
Letter Land, Blend Bay, Digraph Dunes and Chapter Peaks with Tony, or visit
Reading Academy for teaching, guided practice and independent questions.

## Run

Install Python 3.10 or later. In this folder, run:

```powershell
py -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python reading_adventure.py
```

On macOS or Linux, use `python3 -m venv .venv`, then
`.venv/bin/python -m pip install -r requirements.txt` and
`.venv/bin/python reading_adventure.py`. After installing Pygame, play does not
require an internet connection.

## How to play

Choose Story or Academy, a grade world, then a lesson. Read the prompt and
choose an answer. In Story, answer the three questions to finish an adventure;
earn one star for each correct first answer without a hint. Your best score
for each lesson is saved. In Academy, read the teaching card, answer one guided
question, then two independent questions. Lessons can be replayed in any order.
Set a local nickname and grade using the reader profile button on the home
screen. The grade is informational; all worlds remain available.

Use the mouse or Tab / arrow keys and Enter / Space. Press 1-3 to answer, H for
a hint, R for the speaker placeholder, and Escape to go back. Hints sometimes
show letter tiles; these are visual supports, not draggable input. The speaker
does not play audio yet: a grown-up can read with the child. Some activities
require a reader's help; this is not yet a full audio-accessible experience.
In Blend Bay's "Type the sounds" lesson, type the word and press Enter to
check it. Tab to Hint or Speaker and press Enter to use them; letter keys are
reserved for typing during spelling questions.

Progress includes correct and incorrect attempts, separately for aided and
unaided work. Guided answers, hinted answers, and retries count as aided.
New attempts also store a timestamp, skill, result and activity type. Saves from
version 1 keep their accumulated counts and stars, but cannot reconstruct old
individual attempts or timestamps.
Mastery is a simple weighted accuracy (aided attempts count half); readiness
requires at least three unaided attempts and 80% weighted accuracy. These
numbers are practice indicators, not formal assessment. Skills use
standards-style IDs for organization; this starter curriculum is not a
complete standards-aligned program.

## Saves and privacy

One local learner profile is saved automatically to
`%LOCALAPPDATA%\TonysReadingAdventure\progress.json` on Windows, or
`~/.local/share/TonysReadingAdventure/progress.json` on macOS/Linux.
There is no cloud sync, encryption, or account system. Back up this file to
keep progress. A malformed save stops loading instead of overwriting it; a
write failure is shown in the game. Keep learner data private.

## Structure and limitations

* `reading_adventure.py` contains the mode and question state machine.
* `game_ui.py` contains Pygame rendering and input.
* `phonics_engine.py` contains segmentation, reviewed sound labels, blending,
  spelling feedback, curated word generators and sight-word lists.
* `learning.py` and `storage.py` manage evidence and local persistence.
* `curriculum/` contains the grade-specific lesson data.
* `tests/` contains focused engine, progression and storage tests.

The phonics engine exposes possible sounds for more graphemes and uses a
longest-match segmentation heuristic. A spelling can have different valid
segmentations in context, so this is not a general pronunciation dictionary.
It intentionally supports word pronunciations only for its curated
word bank; English grapheme-to-sound mapping has exceptions and varies by
dialect. It rejects unreviewed words instead of inventing a pronunciation.
The spelling checker offers position-based feedback for typed answers; word
generators are available to future activities.
Fluency activities are short reading passages, not timed fluency assessments.
The app is a first version, not a substitute for reading instruction.

Run tests with `py -m unittest discover -s tests` (or `python3 -m unittest
discover -s tests`).
