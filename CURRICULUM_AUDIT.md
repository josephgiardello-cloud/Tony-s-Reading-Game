# Curriculum coverage audit

Audit date: 2026-12-16

This is a historical snapshot, not an up-to-date inventory. The game now
includes structured supplemental K–3 lessons with optional adult activities;
see the README for the current lesson counts. Timed fluency observations can
also be entered by an adult. Neither addition is an educator review or a
validated assessment. The standards artifact records candidate evidence
separately from educator-approved coverage.

The standards gap matrix has since been extended to a machine-readable K–3
inventory in `standards/ccss_ela_k3.json`. Its entries are rebuilt and
validated by the standards generator, validator, tests, and CI workflow.
Evidence awaiting educator review is labeled `unreviewed` and contributes no
coverage flags. Passing these software checks is not educator review, a
curriculum certification, or evidence of learning outcomes.

For an item-by-item kindergarten and grade 1 ELA gap map, see
[COMMON_CORE_K1_AUDIT.md](COMMON_CORE_K1_AUDIT.md).

This is an inventory of the current in-repository lesson data, not a standards
certification. The RF identifiers organize lessons; they do not establish that
every part of a standard is taught or assessed. “Present” means there are
explicit practice items. “Partial” means coverage is introductory, limited in
volume, or missing important subskills. “Not present” means no dedicated
activity was found in the grade modules.

## Current inventory

Each session contains up to five not-yet-completed items, with fewer when a
lesson is nearly complete. Completed lessons can be selected for manual
review. Eight generated templates are counted once each below; on a
run, they select targets and distractors only from reviewed words or sound
labels. Two create typed spelling prompts and two create interactive
sound-box questions.
The typed-spelling and sound-box columns count fixed items; generated dictation
and segmentation templates remain in the generated-template column.

| Grade | Lessons | Max items across one session per lesson | Candidate records | Choice candidates | Generated template | Typed spelling | Rhyme | Sound boxes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| K | 16 | 80 | 191 | 155 | 1 | 24 | 3 | 8 |
| 1 | 16 | 80 | 134 | 92 | 1 | 33 | 0 | 8 |
| 2 | 15 | 75 | 123 | 103 | 3 | 17 | 0 | 0 |
| 3 | 17 | 85 | 152 | 124 | 3 | 17 | 0 | 0 |
| **Total** | **64** | **322** | **600** | **474** | **8** | **91** | **3** | **16** |

Generated templates are counted as one candidate record each, not as every
possible target/distractor combination. Every lesson has at least eight fixed
candidates. A profile tracks first-try success for each fixed candidate and
each generated template/target pair. Missed or skipped items remain due;
immediate extra practice and intentional review may repeat material. In
Grades 2–3, generated templates also provide typed spelling and interactive
sound-box questions in the respective vowel-team and multisyllabic lessons
while those items remain unfinished.

The grade-banded starter word lists contain 13 K, 14 Grade 1, 15 Grade 2, and
12 Grade 3 words. They are used in recognition questions; they are not complete
Dolch or Fry lists. The reviewed pronunciation bank is deliberately separate
and contains 313 explicitly reviewed entries. It rejects unreviewed words rather
than assigning them guessed pronunciations.

## Coverage and gaps

| Area | Current coverage | Honest gap |
|---|---|---|
| Phonological awareness | K has rhyme, syllable, onset-rime, sound isolation, blending, manipulation, and sound-box practice. Grade 1 has segmentation and sound changes. Grades 2–3 each include a generated sound-box item in a selected decoding lesson. | Mostly K–1 and introductory. There is little progression evidence beyond the current items, and later-grade phoneme manipulation is not a dedicated strand. |
| Phonics scope and sequence | All grades practice selected letter patterns. Grade 1 includes blends, digraphs, silent-e, vowel teams, inflections, and two-syllable words; Grades 2–3 add r-controlled vowels, complex teams, syllable patterns, affixes, and Latin-derived suffixes. | This is a selected starter scope, not every correspondence or spelling pattern. Pattern coverage and reviewed-word volume are uneven; the word bank is not a pronunciation dictionary. |
| Encoding and spelling | Typed spelling is present in all grades, with sound-by-sound prompts, tile building, and reviewed-target feedback. Grade 3 has fixed spelling practice for selected vowel teams, r-controlled vowels, inflectional endings, and seven reviewed multisyllabic words; selected Grades 2–3 lessons also include generated reviewed-word dictation. | Not every taught pattern has systematic dictation, sorting, and spelling practice. The Grade 3 multisyllabic spelling bank has only seven distinct words; spelling error analysis is limited to the curated bank. |
| High-frequency and irregular words | Each grade has a short grade-banded recognition set. Lessons explain that frequent words are not automatically irregular and prompt learners to notice unexpected spelling parts. | The lists are starter selections, not complete research-based lists. Decodable versus irregular word-part analysis is introductory, and cumulative mixed review is limited. |
| Connected text and fluency | K–1 have short repeated passages; Grades 2–3 have short passage questions, including expression and rereading prompts. Adults can now record words read, correct words, self-corrections, rereading, and expression on a selected passage. | Recording is adult-entered and separate from comprehension accuracy; it does not measure timed words per minute or oral miscues automatically. Text quantity, genres, and pattern control remain limited. |
| Print concepts and letter names | K and Grade 1 have expanded lessons on directionality, word boundaries, letters-versus-words, and basic book/sentence features. K now also covers all 26 uppercase/lowercase letter names. | Coverage is still introductory. Alphabet sequencing, handwriting, book features, and adult-observed letter naming need expansion. |
| Comprehension | A structured K–3 text collection now includes original stories, folktales, poetry-style presentation, informational science and environment texts, headings, sequences, captions, paired texts, and multiparagraph passages. K–3 lessons use collection texts for details, sequence, inference, main ideas, vocabulary, comparison, and text evidence. Grade 3 includes typed constructed responses with labeled criteria, curated paraphrases, selected contradiction checks, and criterion-specific retry feedback. | Most practice is still multiple choice. The constructed-response rubric is lexical, has no human-review workflow, and cannot establish factual accuracy or semantic understanding. Broad genre distribution, controlled text complexity, and recorded oral retelling remain gaps. |
| Instruction and adaptation | Academy presents a teaching card and guided then independent questions. A missed or skipped fixed multiple-choice item offers the same question with two choices and a hint, without new scoring evidence. A missed or skipped generated item offers an aided, skippable question with a different reviewed word. Each missed or skipped item remains due until correct on a first try in a later session. A four-item starting-point check suggests one sampled lesson per grade without recording mastery. | At most one extra practice item is offered per session. Fixed spelling, rhyme, and sound-box items do not trigger that immediate extra item. The starting-point check is not validated diagnostic placement, assesses only four selected items, and does not establish mastery of omitted skills. First-try completion is a coverage rule, not a validated measure of reading mastery. Guided teaching is brief and largely static. |
| Assessment and reporting | Attempts, aided status, stars, skill-level weighted mastery, and a readiness indicator are saved and shown to the learner/parent. Choice positions are shuffled and their balance is regression-tested by grade. | The readiness rule is a practice heuristic, not validated assessment. RF labels are organizational tags rather than a verified standards map; oral-reading accuracy is not measured. |
| Accessibility and delivery | Mouse, keyboard and touch input; interactive spelling tiles and selected K–3 sound boxes; and opt-in local platform-native text-to-speech are present. | Text-to-speech reads written prompts, not verified phoneme models. There is no native screen-reader accessibility tree or speech recording. |

## Next coverage priorities

1. Extend print-concept practice beyond the introductory K–1 lessons and verify
   the full word-boundary and book/print-feature sequence.
2. Expand reviewed pronunciations and spelling items per taught pattern without
   inferring pronunciations for unreviewed words.
3. Add alternate guided/remediation items and validate a broader diagnostic
   placement before claiming adaptive instruction.
4. Provide an adult-supported way to record oral-reading accuracy if that
   metric is added; keep it distinct from comprehension accuracy.
5. Add more controlled literary and informational passages, then audit their
   vocabulary and phonics patterns against the taught scope.
