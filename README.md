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

On the notebook home screen, choose the featured Story adventure or Reading
Academy, then select a grade world and lesson. Read the prompt and choose an
answer. In Story, finish up to five questions per practice session;
earn one star for each correct first answer without a hint. An extra practice
question may also be offered. Your best score for each lesson is saved. In
Academy, read the teaching card, answer up to two guided
questions, then try independent questions when available. Lessons can be chosen
in any order. Kindergarten has twenty lessons, Grade 1 has twenty, Grade 2 has
nineteen, and Grade 3 has twenty-one, including informational comprehension and
story-retelling lessons in Grades 2–3. Use Next and Previous to browse lessons
and skills.
The K–1 scope now includes a complete uppercase/lowercase letter-name lesson,
expanded Kindergarten story and informational passages, and Grade 1 story
detail/retelling and informational main-topic/detail lessons.
To open grown-up tools, hold **Adults: hold 2 sec** for two seconds and release.
With a keyboard, select it using Tab or the arrow keys, then hold Enter or
Space for two seconds and release. This is a deterrent, not a security lock.
The menu includes the reader profile, progress, and local voice settings.
Adults can use **Record oral reading** there to enter words read,
correct words, self-corrections, rereading, and expression for a selected
grade-level connected passage. These observations are separate from automated
question accuracy and stars and appear in Parent progress.
Timed readings also record reading time, WPM, substitutions, omissions,
insertions, and the repeated-reading number for the same passage. Parent
progress shows accuracy, WPM, error, and repeated-reading trends.

## Reading text collection

The structured starter collection is in
`curriculum/reading_collection.json`, loaded by
`curriculum/reading_collection.py`. It includes original stories, folktales,
informational texts, and paired texts for Grades K–3, with headings, sequences,
captions, multi-paragraph passages, and questions about details, sequence,
inference, main ideas, vocabulary, and text evidence.

## Structured lessons

The supplemental lesson files in `curriculum/` use the existing Academy
sequence: a teaching card, up to two guided questions, and independent
questions. Their optional adult activities appear on the teaching and
completion cards; observations and paper writing or conversations are not
recorded or scored.
The accompanying choice questions do not assess those activities.
For writing and discussion skills supported only by choice questions, Parent
progress shows choice-practice accuracy instead of a readiness label.

Each structured lesson supplies `grade`, `title`, `skill`, `teaching`, and at
least five `questions`; `adult_observation` is optional. Choice questions use
`prompt`, three distinct `choices`, `answer`, and `hint`, and may reference an
existing same-grade reading-collection `text_id`. A spelling question instead
supplies a reviewed `word` and `hint`; its sound prompt is generated from the
reviewed pronunciation bank, not guessed. To reuse an entire collection
question, supply `text_id` and its exact `question_prompt`; the reference
must resolve uniquely. The loader rejects invalid fields, answers, text
references, and unreviewed words. Standards validation checks
the skill references. Existing lessons remain in their original order so saved
lesson IDs continue to refer to the same lessons. Append new lessons instead of
reordering existing entries, because saved lesson IDs include their position.

These are starter activities, not a complete K–3 curriculum. New content and
standards evidence remain pending educator review.

## Standards map

The machine-readable K–3 CCSS ELA gap matrix is
`standards/ccss_ela_k3.json`. Rebuild it with
`py standards/build_ccss_ela_k3.py` and validate it with
`py standards/validate_ccss_ela_k3.py`. The validator is also covered by
`tests/test_standards.py`; it checks standard IDs, grade counts, strand fields,
explicit evidence dimensions, educator-review status, and real lesson
references. Evidence marked pending is listed for educator review but grants
no coverage; coverage flags become true only for dimensions with approved
evidence. A `missing` status means no candidate evidence is mapped, not proof
that the game has no related activity. After an educator reviews all evidence
listed for a standard, change its value in `EDUCATOR_REVIEW_STATUS` in the
builder, then rebuild and validate the artifact.
Lesson IDs alone do not grant coverage. Passing software validation does not
establish that the inventory is exhaustive or faithful to every published
standard, establish educational effectiveness, or replace educator review and
piloting.

## Diagnostic adaptation

Starting-point results are saved per skill. Incorrect reading responses are
classified into misconceptions; the lesson recommender prioritizes matching
prerequisite or cross-context remediation lessons. Cross-context mastery
requires unaided evidence across at least two distinct activities and 80%
accuracy.
Set a local nickname and grade using the reader profile button on the home
screen. The grade is informational; all worlds remain available.

The profile tracks each fixed question and each generated activity/word pair.
A correct first answer counts even with a hint, voice, tiles, or guided practice.
Correct items are not selected again in ordinary practice. Missed or skipped
items are prioritized for another session and must then be answered correctly
on the first try; correcting a mistake within the same session does not yet
complete that item. Immediate extra practice remains available after some
misses and does not complete a separate item.

A lesson is complete when every fixed question and every reviewed word for
each generated activity has met this rule. Generated lessons can require many
sessions, and a final session may have fewer than five items. The game
recommends the currently selected unfinished lesson, then the first unfinished
lesson in the grade, and announces when all lessons are complete. Completed
lessons remain available for optional manual review. These completion counts
describe practice coverage, not independently validated reading mastery.

Use the mouse, touchscreen taps, or Tab / arrow keys and Enter / Space;
Shift-Tab moves backward.
Press 1-3 to answer. Multiple-choice options are shuffled when each question
appears, so the correct position is not a clue. Press H for a hint on
multiple-choice questions, F2 to read the current screen, and Escape to go
back. Choose **Skip** if you are stuck; skipping adds no attempt or star, but
any earlier incorrect attempts remain recorded. Local voice is off by default. Choose
**Enable local voice** in the grown-up menu to opt in for this session; choose
**Turn local voice off** to stop speech. Windows uses System.Speech, macOS uses
the built-in `say` engine, and Linux uses installed `espeak-ng` or `espeak`.
Speech runs locally and sends nothing online. Unsupported or missing engines
show an error; mobile platforms are not supported. Speech errors are shown in
the game and details are printed in the console.

When voice is enabled, F2 and the Speaker button read the current content, and
keyboard focus changes are spoken. These actions during a question count as
help. The voice reads the text as written, not verified phoneme audio, so a
grown-up should model sounds when needed. Pygame does not expose a native
screen-reader accessibility tree; this voice and keyboard support is not a
replacement for screen-reader compatibility.
In typed-spelling and dictation-style lessons, type the word and press Enter
to check it. Alternatively, tap the answer box or **Keyboard** to use an
on-screen keyboard with a mouse or touchscreen. This full alphabet does not
count as help. Some prompts give sound-by-sound cues; ask a grown-up to model
the sounds when needed. Tab to Hint or Speaker and press Enter to use them;
letter keys are reserved for typing during spelling questions.
Grade 3 includes spelling practice for selected vowel teams, r-controlled
vowels, inflectional endings, and multisyllabic words. Each lesson has at least
eight fixed candidates, with additional generated reviewed-word practice in
selected lessons. Generated vowel-team dictation provides the vowel spelling
as a clue.

For spelling questions, choose **Use tiles** and click letters to build a word
in the boxes. Tab or use arrow keys and Enter to choose tiles, and Backspace or
**Undo tile** to undo. Tab to **Check answer** to submit. **Type instead**
returns to typing; clear a typed word before switching to tiles. Opening the
tile bank counts as help, even if you switch back to typing. These are letter
boxes; digraphs and silent letters can make their count differ from the sound
count. Selected K–3 sound-segmentation questions use interactive phoneme
boxes: choose one sound tile per box, in order. K rhyme-production items accept
reviewed words typed by the learner; a grown-up can help enter an orally
produced rhyme. Vowel-team items also ask learners to sort words into spelling
groups. Hints give a strategy rather than displaying answer tiles.
Some passage questions reuse the same short text; reread it aloud
with a grown-up when available. The game does not record speech or
automatically measure oral-reading accuracy; an adult can enter timed reading
and miscue observations separately from question accuracy.
Grade 3 constructed-response feedback checks labeled idea-phrase groups,
with curated paraphrases, article-insensitive matching, and common regular
singular/plural variants, including consonant-y plurals. Phrase matches must
occur within one sentence. Answers support spaces and punctuation; the
on-screen keyboard includes **Space**, a period, and controls to review longer
answers. Selected criteria reject curated contradiction
phrases. A local natural-language-inference model can also recognize
high-confidence entailment of authored claims and reject high-confidence
contradictions with the passage. The river-project retelling requires at least
two sentences. When the model is unavailable, the game explicitly falls back
to phrase checks.

Install the declared dependencies and download the pinned, quantized model
(about 84 MB) once before using semantic scoring:

```powershell
python -m pip install -r requirements.txt
python -m tools.download_semantic_model
```

The model files are cached locally; learner responses are not sent to a
service. Provisional model-score cutoffs are 0.80 for entailment and 0.95 for
contradiction; they have not been calibrated. This general-purpose NLI model
was trained on SNLI and MultiNLI, not validated for K–3 assessment, and its
scores are supporting evidence, not proof of comprehension or factual
accuracy. The game has no human-review workflow.
Model: [cross-encoder/nli-MiniLM2-L6-H768](https://huggingface.co/cross-encoder/nli-MiniLM2-L6-H768),
Apache-2.0, pinned to revision `b95119ce93d3e065de6214e38cd4a97b0f2f2c6d`.

Progress includes correct and incorrect attempts, separately for aided and
unaided work. Guided answers, hinted answers, tile use, read-aloud/focus speech
during a question, and retries count as aided.
New attempts also store a timestamp, skill, result and activity type. Saves from
version 1 keep their accumulated counts and stars, but cannot reconstruct old
individual attempts or timestamps. Version 1 and 2 saves load without a
starting-point suggestion. Version 1–3 saves retain their existing progress,
but did not record question identities, so first-try item tracking starts
fresh. They are upgraded on the next save.
Mastery is a simple weighted accuracy (aided attempts count half); readiness
requires at least three unaided attempts and 80% weighted accuracy. These
numbers are practice indicators, not formal assessment. Skills use
standards-style IDs for organization; this starter curriculum is not a
complete standards-aligned program.

**Parent progress** on the home screen shows best story stars, completed
lessons, and each skill's aided and unaided correct/incorrect counts, weighted
mastery, and readiness. Use Next and Previous to browse skills. It is an
informational view, not a protected parent account or a formal assessment.
The lesson menu shows first-try item counts and suggests an unfinished lesson.
Suggestions never lock lessons or prevent learner choice.
For another starting point, choose **Find a starting lesson** in a grade's
lesson menu. Four existing multiple-choice questions sample selected skills;
a grown-up may read them, and any question can be skipped. The suggestion is
the lesson linked to the first missed or skipped question, or the last sampled
lesson if all are correct. Skipping every question gives no new suggestion.
This brief check is not validated diagnostic placement and does not assess
every skill. It records no answers, stars, or mastery evidence. Its suggestion
is saved until a lesson in that grade is started; learners may choose any lesson.
After a missed or skipped multiple-choice question, the game offers the same
question with two choices and a hint. This easier review is not scored and
does not add mastery evidence. In the four lessons with generated questions,
a missed or skipped generated item instead triggers a question using a
different reviewed word. That practice counts as aided evidence. Neither kind
earns a star, and both can be skipped. At most one extra question is offered
per run. Fixed spelling, rhyme, and sound-box items do not yet trigger extra
practice, and this is not diagnostic placement.

## Saves and privacy

One local learner profile is saved automatically to
`%LOCALAPPDATA%\TonysReadingAdventure\progress.json` on Windows, or
`~/.local/share/TonysReadingAdventure/progress.json` on macOS/Linux.
There is no cloud sync, encryption, or account system. Back up this file to
keep progress. A malformed save stops loading instead of overwriting it; a
write failure is shown in the game. Keep learner data private.

## Structure and limitations

See [CURRICULUM_AUDIT.md](./CURRICULUM_AUDIT.md) for the current coverage
inventory and explicit gaps.

* `reading_adventure.py` contains the mode and question state machine.
* `game_ui.py` contains Pygame rendering and input.
* `visuals.py` loads world artwork and provides drawn fallbacks; the UI caches it.
* `assets/` contains the world backgrounds, companions, and interface font.
* `voice.py` provides optional platform-native local text-to-speech.
* `placement.py` contains the brief, unvalidated starting-point checks.
* `phonics_engine.py` contains reviewed phoneme labels, sound and spelling
  checks, curated word generators, rhyming checks and sight-word lists.
* `learning.py` and `storage.py` manage evidence and local persistence.
* `curriculum/` contains the grade-specific lesson data.
* `tests/` contains focused engine, progression and storage tests.

The backgrounds and companion illustrations were reused from Tony's Math
Adventure. Letter Land uses the dinosaur valley, Blend Bay the pirate beach
and parrot, Digraph Dunes a savanna and lion (rather than a desert), and
Chapter Peaks a dragon castle. The Fredoka font is distributed with its
SIL Open Font License in `assets/fonts/OFL.txt`. If artwork or the font cannot
be loaded, the game logs a warning and uses drawn scenes or a system font.

The phonics engine exposes possible sounds for more graphemes and uses a
longest-match segmentation heuristic. A spelling can have different valid
segmentations in context, so this is not a general pronunciation dictionary.
It intentionally supports word pronunciations only for its curated
word bank; English grapheme-to-sound mapping has exceptions and varies by
dialect. It rejects unreviewed words instead of inventing a pronunciation.
The reviewed bank includes CVC, CCVC, CVCC, silent-e, consonant digraph,
selected long-vowel-team, r-controlled, inflectional, and multisyllabic words.
The grade-banded high-frequency-word lists are a starter selection, not a
complete Dolch or Fry list. Frequent words are not all irregular; lessons
practice recognizing the whole word and noticing unexpected spelling parts
without assigning pronunciations to unreviewed words.
Spelling feedback identifies the differing sound when both spellings are
reviewed and shows the target's grapheme parts after an error. Phoneme labels
follow a simplified General American orientation; segmenting arbitrary
spellings remains heuristic.
For two reviewed words with exactly one different sound, spelling feedback
identifies that sound; otherwise it describes a letter-position difference
without guessing a pronunciation. For reviewed targets, an incorrect answer
also shows spelling parts and a pattern-specific phonics reminder. After a
correct reviewed spelling, the game shows spelling parts, not a guarantee of
one box per sound. Four lessons use six reviewed word-bank templates to vary
practice targets; two generate typed spelling prompts for Grades 2–3.
Generated distractors are also selected from reviewed words.
Fluency activities use short reading passages and adult-entered observations,
not automated fluency assessments.
The app is a first version, not a substitute for reading instruction.

Run tests with `py -m unittest discover -s tests` (or `python3 -m unittest
discover -s tests`).
