"""Generate the machine-validated K-3 Common Core ELA standards artifact."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from curriculum import WORLDS


def entry(standard_id, description):
    return {"id": standard_id, "description": description}


def add_strand(rows, grade, strand, entries):
    for item in entries:
        rows.append({
            "id": item["id"],
            "grade": str(grade),
            "strand": strand,
            "description": item["description"],
        })


rows = []

add_strand(rows, "K", "Reading Literature", [
    entry("RL.K.1", "With prompting and support, ask and answer questions about key details in a text."),
    entry("RL.K.2", "With prompting and support, retell familiar stories, including key details."),
    entry("RL.K.3", "With prompting and support, identify characters, settings, and major events in a story."),
    entry("RL.K.4", "Ask and answer questions about unknown words in a text."),
    entry("RL.K.5", "Recognize common types of text, including stories and poems."),
    entry("RL.K.6", "With prompting and support, name the author and illustrator and define their roles."),
    entry("RL.K.7", "With prompting and support, describe the relationship between illustrations and the story."),
    entry("RL.K.9", "With prompting and support, compare and contrast adventures and experiences of characters."),
    entry("RL.K.10", "Actively engage in group reading of stories and poems with purpose and understanding."),
])
add_strand(rows, "K", "Reading Informational Text", [
    entry("RI.K.1", "With prompting and support, ask and answer questions about key details in a text."),
    entry("RI.K.2", "With prompting and support, identify the main topic and retell key details."),
    entry("RI.K.3", "With prompting and support, describe connections between two individuals, events, ideas, or pieces of information."),
    entry("RI.K.4", "Ask and answer questions about unknown words in a text."),
    entry("RI.K.5", "Identify the front cover, back cover, and title page of a book."),
    entry("RI.K.6", "Name the author and illustrator and define their roles in presenting ideas."),
    entry("RI.K.7", "With prompting and support, describe the relationship between illustrations and text."),
    entry("RI.K.8", "With prompting and support, identify reasons an author gives to support points."),
    entry("RI.K.9", "Identify similarities and differences between two texts on the same topic."),
    entry("RI.K.10", "Actively engage in group reading of informational text with purpose and understanding."),
])
add_strand(rows, "K", "Reading Foundational Skills", [
    entry("RF.K.1a", "Follow words from left to right, top to bottom, and page by page."),
    entry("RF.K.1b", "Recognize that spoken words are represented in written language by specific sequences of letters."),
    entry("RF.K.1c", "Understand that words are separated by spaces in print."),
    entry("RF.K.1d", "Recognize and name all upper- and lowercase letters of the alphabet."),
    entry("RF.K.2a", "Recognize and produce rhyming words."),
    entry("RF.K.2b", "Count, pronounce, blend, and segment syllables in spoken words."),
    entry("RF.K.2c", "Blend and segment onsets and rimes of single-syllable spoken words."),
    entry("RF.K.2d", "Isolate and pronounce beginning, medial vowel, and final phonemes in CVC words."),
    entry("RF.K.2e", "Add or substitute individual sounds to make new spoken words."),
    entry("RF.K.3a", "Demonstrate basic knowledge of letter-sound correspondences."),
    entry("RF.K.3b", "Associate long and short vowel sounds with common spellings."),
    entry("RF.K.3c", "Read common high-frequency words by sight."),
    entry("RF.K.3d", "Distinguish between similarly spelled words by identifying sounds of the letters."),
    entry("RF.K.4", "Read emergent-reader text with purpose and understanding."),
])
add_strand(rows, "K", "Writing", [
    entry("W.K.1", "Use drawing, dictating, and writing to compose opinion pieces."),
    entry("W.K.2", "Use drawing, dictating, and writing to compose informative/explanatory texts."),
    entry("W.K.3", "Use drawing, dictating, and writing to narrate an event or events."),
    entry("W.K.5", "Add details to strengthen writing with support from adults and peers."),
    entry("W.K.6", "With support, explore digital tools and publish writing."),
    entry("W.K.7", "Participate in shared research and writing projects."),
    entry("W.K.8", "Recall information and answer questions using experiences or provided sources."),
])
add_strand(rows, "K", "Speaking and Listening", [
    entry("SL.K.1a", "Follow agreed-upon rules for discussions."),
    entry("SL.K.1b", "Continue a conversation through multiple exchanges."),
    entry("SL.K.2", "Confirm understanding of text or information presented orally or through media."),
    entry("SL.K.3", "Ask and answer questions to seek help or information."),
    entry("SL.K.4", "Describe familiar people, places, things, and events with details."),
    entry("SL.K.5", "Add drawing or other visual display to descriptions."),
    entry("SL.K.6", "Speak audibly and express thoughts, feelings, and ideas clearly."),
])
add_strand(rows, "K", "Language", [
    entry("L.K.1a", "Print many upper- and lowercase letters."),
    entry("L.K.1b", "Use frequently occurring nouns and verbs."),
    entry("L.K.1c", "Form regular plural nouns orally."),
    entry("L.K.1d", "Understand and use question words."),
    entry("L.K.1e", "Use frequently occurring prepositions."),
    entry("L.K.1f", "Produce and expand complete sentences in shared language activities."),
    entry("L.K.2a", "Capitalize the first word in a sentence and the pronoun I."),
    entry("L.K.2b", "Recognize and name end punctuation."),
    entry("L.K.2c", "Write a letter or letters for most consonant and short-vowel sounds."),
    entry("L.K.2d", "Spell simple words phonetically based on phoneme awareness."),
    entry("L.K.4a", "Identify multiple meanings of frequently occurring words."),
    entry("L.K.4b", "Use frequently occurring inflections and affixes as clues to word meaning."),
    entry("L.K.5a", "Sort common objects into categories."),
    entry("L.K.5b", "Define common words by category and one or more key attributes."),
    entry("L.K.5c", "Identify real-life connections between words and uses."),
    entry("L.K.5d", "Distinguish shades of meaning among verbs and adjectives."),
    entry("L.K.6", "Use newly acquired words and phrases in conversation and responses."),
])

add_strand(rows, "1", "Reading Literature", [
    entry("RL.1.1", "Ask and answer questions about key details in a text."),
    entry("RL.1.2", "Retell stories, including key details, and demonstrate understanding of the central message or lesson."),
    entry("RL.1.3", "Describe characters, settings, and major events using key details."),
    entry("RL.1.4", "Identify words or phrases that suggest feelings or appeal to the senses."),
    entry("RL.1.5", "Explain major differences between books that tell stories and books that give information."),
    entry("RL.1.6", "Identify who is telling the story at various points."),
    entry("RL.1.7", "Use illustrations and details to describe characters, settings, or events."),
    entry("RL.1.9", "Compare and contrast adventures and experiences of characters in stories."),
    entry("RL.1.10", "Read and comprehend grade-appropriate prose and poetry."),
])
add_strand(rows, "1", "Reading Informational Text", [
    entry("RI.1.1", "Ask and answer questions about key details in informational text."),
    entry("RI.1.2", "Identify the main topic and retell key details."),
    entry("RI.1.3", "Describe connections between two individuals, events, ideas, or pieces of information."),
    entry("RI.1.4", "Ask and answer questions to determine or clarify unknown words and phrases."),
    entry("RI.1.5", "Use text features to locate facts or information."),
    entry("RI.1.6", "Distinguish between information provided by pictures and information provided by words."),
    entry("RI.1.7", "Use illustrations and details to describe key ideas."),
    entry("RI.1.8", "Identify reasons an author gives to support points."),
    entry("RI.1.9", "Identify basic similarities and differences between two texts on the same topic."),
    entry("RI.1.10", "Read and comprehend grade-appropriate informational text."),
])
add_strand(rows, "1", "Reading Foundational Skills", [
    entry("RF.1.1a", "Recognize the distinguishing features of a sentence."),
    entry("RF.1.2a", "Distinguish long from short vowel sounds in one-syllable spoken words."),
    entry("RF.1.2b", "Orally produce one-syllable words by blending sounds."),
    entry("RF.1.2c", "Isolate and pronounce initial, medial vowel, and final phonemes."),
    entry("RF.1.2d", "Segment spoken one-syllable words into complete phoneme sequences."),
    entry("RF.1.3a", "Know spelling-sound correspondences for common consonant digraphs."),
    entry("RF.1.3b", "Decode regularly spelled one-syllable words."),
    entry("RF.1.3c", "Know final-e and common vowel-team conventions."),
    entry("RF.1.3d", "Use knowledge that every syllable must have a vowel sound."),
    entry("RF.1.3e", "Decode two-syllable words following basic patterns."),
    entry("RF.1.3f", "Read inflectional endings."),
    entry("RF.1.3g", "Recognize and read grade-appropriate irregularly spelled words."),
    entry("RF.1.4a", "Read with purpose and understanding."),
    entry("RF.1.4b", "Read orally with accuracy, appropriate rate, and expression on successive readings."),
    entry("RF.1.4c", "Use context to confirm or self-correct word recognition and reread as necessary."),
])
add_strand(rows, "1", "Writing", [
    entry("W.1.1", "Write opinion pieces that introduce a topic or book and supply a reason for the opinion."),
    entry("W.1.2", "Write informative/explanatory texts that name a topic and supply facts."),
    entry("W.1.3", "Write narratives with two or more ordered events and details."),
    entry("W.1.5", "With support, revise writing to strengthen focus and details."),
    entry("W.1.6", "Use digital tools to produce and publish writing with support."),
    entry("W.1.7", "Participate in shared research and writing projects."),
    entry("W.1.8", "Recall information and gather information from provided sources."),
])
add_strand(rows, "1", "Speaking and Listening", [
    entry("SL.1.1a", "Follow agreed-upon rules for discussions."),
    entry("SL.1.1b", "Build on others' talk and respond to comments."),
    entry("SL.1.1c", "Ask questions to clarify information in discussions."),
    entry("SL.1.2", "Ask and answer questions about key details in read-alouds or media."),
    entry("SL.1.3", "Ask and answer questions about a speaker's information."),
    entry("SL.1.4", "Describe people, places, things, and events with details and feelings."),
    entry("SL.1.5", "Add drawings or visual displays to clarify ideas."),
    entry("SL.1.6", "Produce complete sentences appropriate to task and situation."),
])
add_strand(rows, "1", "Language", [
    entry("L.1.1a", "Print all upper- and lowercase letters."),
    entry("L.1.1b", "Use common, proper, and possessive nouns."),
    entry("L.1.1c", "Use singular and plural nouns with matching verbs."),
    entry("L.1.1d", "Use personal, possessive, and indefinite pronouns."),
    entry("L.1.1e", "Use verbs to convey past, present, and future."),
    entry("L.1.1f", "Use frequently occurring adjectives."),
    entry("L.1.1g", "Use conjunctions."),
    entry("L.1.1h", "Use articles and determiners."),
    entry("L.1.1i", "Use frequently occurring prepositions."),
    entry("L.1.1j", "Produce simple and compound declarative, interrogative, imperative, and exclamatory sentences."),
    entry("L.1.2a", "Capitalize dates and names of people."),
    entry("L.1.2b", "Use end punctuation for sentences."),
    entry("L.1.2c", "Use commas in dates and lists."),
    entry("L.1.2d", "Use conventional spelling for common words and patterns."),
    entry("L.1.2e", "Spell unknown words phonetically."),
    entry("L.1.4a", "Use sentence-level context to determine word meaning."),
    entry("L.1.4b", "Use frequently occurring affixes as clues to word meaning."),
    entry("L.1.4c", "Identify frequently occurring root words and their inflections."),
    entry("L.1.5a", "Sort words into categories."),
    entry("L.1.5b", "Define words by category and attributes."),
    entry("L.1.5c", "Identify real-life connections between words and uses."),
    entry("L.1.5d", "Distinguish shades of meaning among verbs and adjectives."),
    entry("L.1.6", "Use learned words and phrases in speech and writing."),
])

# Grades 2 and 3 use the same strand sets but grade-specific substandards.
for grade in ("2", "3"):
    if grade == "2":
        rl_entries = [
            ("RL.2.1", "Ask and answer who, what, where, when, why, and how questions."),
            ("RL.2.2", "Recount stories and determine their central message, lesson, or moral."),
            ("RL.2.3", "Describe how characters respond to major events and challenges."),
            ("RL.2.4", "Describe how words supply rhythm and meaning in stories, poems, and songs."),
            ("RL.2.5", "Describe the overall structure of a story, including beginning, middle, and end."),
            ("RL.2.6", "Acknowledge differences in characters' points of view."),
            ("RL.2.7", "Use illustrations and words to demonstrate understanding."),
            ("RL.2.9", "Compare and contrast two or more versions of the same story."),
            ("RL.2.10", "Read and comprehend grade-appropriate literature."),
        ]
        ri_entries = [
            ("RI.2.1", "Ask and answer who, what, where, when, why, and how questions."),
            ("RI.2.2", "Identify the main topic of a multiparagraph text and retell key details."),
            ("RI.2.3", "Describe connections between historical events, scientific ideas, or steps in procedures."),
            ("RI.2.4", "Determine meanings of words and phrases in context."),
            ("RI.2.5", "Know and use text features to locate key facts or information."),
            ("RI.2.6", "Identify the main purpose of informational text."),
            ("RI.2.7", "Explain how images contribute to and clarify text."),
            ("RI.2.8", "Describe reasons an author gives to support points."),
            ("RI.2.9", "Compare important points and details in two texts on the same topic."),
            ("RI.2.10", "Read and comprehend grade-appropriate informational text."),
        ]
        rf_entries = [
            ("RF.2.3a", "Distinguish long and short vowels and read regularly spelled one-syllable words."),
            ("RF.2.3b", "Know common vowel teams."),
            ("RF.2.3c", "Decode regularly spelled two-syllable words with long vowels."),
            ("RF.2.3d", "Decode words with common prefixes and suffixes."),
            ("RF.2.3e", "Identify words with inconsistent but common spelling-sound correspondences."),
            ("RF.2.3f", "Recognize and read grade-appropriate irregularly spelled words."),
            ("RF.2.4a", "Read text with purpose and understanding."),
            ("RF.2.4b", "Read orally with accuracy, appropriate rate, and expression on successive readings."),
            ("RF.2.4c", "Use context to confirm or self-correct and reread as necessary."),
        ]
        w_entries = [
            ("W.2.1", "Write opinion pieces that introduce a topic and connect opinion and reasons."),
            ("W.2.2", "Write informative/explanatory texts to introduce a topic and use facts and definitions."),
            ("W.2.3", "Write narratives with an ordered event sequence and details."),
            ("W.2.4", "Produce writing in which development and organization are appropriate to task and purpose."),
            ("W.2.5", "Focus on a topic and strengthen writing with support."),
            ("W.2.6", "Use digital tools to produce and publish writing."),
            ("W.2.7", "Participate in shared research and writing projects."),
            ("W.2.8", "Recall information or gather information from sources."),
        ]
        sl_entries = [
            ("SL.2.1a", "Follow agreed-upon rules for discussions."),
            ("SL.2.1b", "Build on others' talk and link comments to remarks."),
            ("SL.2.1c", "Ask for clarification and follow agreed discussion rules."),
            ("SL.2.2", "Recount or describe key ideas from text or media."),
            ("SL.2.3", "Ask and answer questions about reasons for ideas or explanations."),
            ("SL.2.4", "Tell a story or recount experiences with facts and details."),
            ("SL.2.5", "Create recordings or visual displays to clarify ideas."),
            ("SL.2.6", "Produce complete sentences when appropriate."),
        ]
        l_entries = [
            ("L.2.1a", "Use collective nouns."),
            ("L.2.1b", "Form and use frequently occurring irregular plural nouns."),
            ("L.2.1c", "Use reflexive pronouns."),
            ("L.2.1d", "Form and use past tense of irregular verbs."),
            ("L.2.1e", "Use adjectives and adverbs and choose between them."),
            ("L.2.1f", "Produce and expand complete simple and compound sentences."),
            ("L.2.2a", "Capitalize holidays, product names, and geographic names."),
            ("L.2.2b", "Use commas in greetings and closings."),
            ("L.2.2c", "Use apostrophes for contractions and possessives."),
            ("L.2.2d", "Generalize spelling patterns and consult references."),
            ("L.2.2e", "Spell irregularly spelled words."),
            ("L.2.3a", "Compare formal and informal uses of English."),
            ("L.2.4a", "Use sentence-level context as a clue."),
            ("L.2.4b", "Determine meanings of compound words."),
            ("L.2.4c", "Use individual words and parts of words to determine meaning."),
            ("L.2.4d", "Use glossaries and beginning dictionaries."),
            ("L.2.5a", "Identify real-life connections between words and uses."),
            ("L.2.5b", "Distinguish shades of meaning among closely related verbs."),
            ("L.2.6", "Use grade-appropriate words and phrases."),
        ]
    else:
        rl_entries = [
            ("RL.3.1", "Ask and answer questions to demonstrate understanding and refer explicitly to details."),
            ("RL.3.2", "Recount stories and determine central message, lesson, or moral."),
            ("RL.3.3", "Describe characters and explain how their actions contribute to events."),
            ("RL.3.4", "Determine meanings of literal and nonliteral words and phrases."),
            ("RL.3.5", "Refer to parts of stories, dramas, and poems and describe structure."),
            ("RL.3.6", "Distinguish own point of view from that of narrator or characters."),
            ("RL.3.7", "Explain how words and illustrations contribute to a story."),
            ("RL.3.9", "Compare and contrast themes, settings, and plots."),
            ("RL.3.10", "Read and comprehend grade-appropriate literature."),
        ]
        ri_entries = [
            ("RI.3.1", "Ask and answer questions to demonstrate understanding and refer explicitly to text."),
            ("RI.3.2", "Determine main idea and recount key details."),
            ("RI.3.3", "Describe relationships among events, ideas, concepts, or steps."),
            ("RI.3.4", "Determine meanings of general academic and domain-specific words."),
            ("RI.3.5", "Use text features and search tools to locate information."),
            ("RI.3.6", "Distinguish own point of view from that of the author."),
            ("RI.3.7", "Use information gained from illustrations and text."),
            ("RI.3.8", "Describe logical connections between sentences and paragraphs."),
            ("RI.3.9", "Compare and contrast important points and details in two texts."),
            ("RI.3.10", "Read and comprehend grade-appropriate informational text."),
        ]
        rf_entries = [
            ("RF.3.3a", "Identify and know meanings of common prefixes and derivational suffixes."),
            ("RF.3.3b", "Decode words with common Latin suffixes."),
            ("RF.3.3c", "Decode multisyllabic words."),
            ("RF.3.4a", "Read text with purpose and understanding."),
            ("RF.3.4b", "Read orally with accuracy, appropriate rate, and expression on successive readings."),
            ("RF.3.4c", "Use context to confirm or self-correct and reread as necessary."),
        ]
        w_entries = [
            ("W.3.1", "Write opinion pieces supporting a point of view with reasons."),
            ("W.3.2", "Write informative/explanatory texts with a topic and supporting facts."),
            ("W.3.3", "Write narratives with coherent event sequences and details."),
            ("W.3.4", "Produce writing appropriate to task and purpose."),
            ("W.3.5", "Develop and strengthen writing by planning, revising, and editing."),
            ("W.3.6", "Use digital tools to produce and publish writing."),
            ("W.3.7", "Conduct short research projects."),
            ("W.3.8", "Gather information from sources and take brief notes."),
            ("W.3.10", "Write routinely over varied time frames."),
        ]
        sl_entries = [
            ("SL.3.1a", "Come prepared and explicitly follow agreed discussion rules."),
            ("SL.3.1b", "Build on others' talk and link comments to evidence."),
            ("SL.3.1c", "Ask for clarification and explain own ideas."),
            ("SL.3.1d", "Review key ideas and conclude discussions."),
            ("SL.3.2", "Determine main ideas and supporting details from text or media."),
            ("SL.3.3", "Ask and answer questions about information from a speaker."),
            ("SL.3.4", "Report on topics or texts with appropriate facts and details."),
            ("SL.3.5", "Create engaging audio or visual displays."),
            ("SL.3.6", "Speak in complete sentences for appropriate detail."),
        ]
        l_entries = [
            ("L.3.1a", "Explain function of nouns, pronouns, verbs, adjectives, and adverbs."),
            ("L.3.1b", "Form and use regular and irregular plural nouns."),
            ("L.3.1c", "Use abstract nouns."),
            ("L.3.1d", "Form and use regular and irregular verbs."),
            ("L.3.1e", "Form and use simple verb tenses."),
            ("L.3.1f", "Ensure subject-verb and pronoun-antecedent agreement."),
            ("L.3.1g", "Form and use comparative and superlative adjectives and adverbs."),
            ("L.3.1h", "Use coordinating and subordinating conjunctions."),
            ("L.3.1i", "Produce simple, compound, and complex sentences."),
            ("L.3.2a", "Capitalize appropriate words."),
            ("L.3.2b", "Use commas in addresses."),
            ("L.3.2c", "Use apostrophes for possessives."),
            ("L.3.2d", "Form and use possessives."),
            ("L.3.2e", "Use conventional spelling for regular and irregular words."),
            ("L.3.2f", "Use spelling patterns and dictionaries."),
            ("L.3.2g", "Consult reference materials."),
            ("L.3.3a", "Choose words and phrases for effect."),
            ("L.3.3b", "Recognize and observe differences between formal and informal language."),
            ("L.3.4a", "Use sentence-level context."),
            ("L.3.4b", "Determine meanings of known root words and affixes."),
            ("L.3.4c", "Use a known root word as a clue."),
            ("L.3.4d", "Use glossaries and dictionaries."),
            ("L.3.5a", "Distinguish literal from nonliteral language."),
            ("L.3.5b", "Identify real-life connections between words and uses."),
            ("L.3.5c", "Distinguish shades of meaning among related words."),
            ("L.3.6", "Use grade-appropriate conversational and domain-specific words."),
        ]

    add_strand(rows, grade, "Reading Literature",
               [(entry(*item)) for item in rl_entries])
    add_strand(rows, grade, "Reading Informational Text",
               [(entry(*item)) for item in ri_entries])
    add_strand(rows, grade, "Reading Foundational Skills",
               [(entry(*item)) for item in rf_entries])
    add_strand(rows, grade, "Writing",
               [(entry(*item)) for item in w_entries])
    add_strand(rows, grade, "Speaking and Listening",
               [(entry(*item)) for item in sl_entries])
    add_strand(rows, grade, "Language",
               [(entry(*item)) for item in l_entries])


# Map lesson evidence directly from the curriculum modules.
lesson_matches = {}
for world in WORLDS:
    for lesson_index, lesson in enumerate(world.lessons):
        lesson_matches.setdefault(world.grade, [])
        lesson_matches[world.grade].append({
            "title": lesson.title,
            "skill": lesson.skill,
            "lesson_index": lesson_index,
        })

manual_partial = {
    "RL.K.1", "RL.K.2", "RL.K.3", "RL.K.6", "RI.K.5", "RI.K.6",
    "RF.K.1a", "RF.K.1b", "RF.K.1c", "RF.K.1d", "RF.K.2a",
    "RF.K.2b", "RF.K.2c", "RF.K.2d", "RF.K.2e", "RF.K.3a",
    "RF.K.3b", "RF.K.3c", "RF.K.3d", "RF.K.4",
    "RL.1.1", "RL.1.2", "RI.1.1", "RI.1.2",
    "RF.1.1a", "RF.1.2a", "RF.1.2b", "RF.1.2c", "RF.1.2d",
    "RF.1.3a", "RF.1.3b", "RF.1.3c", "RF.1.3d", "RF.1.3e",
    "RF.1.3f", "RF.1.3g", "RF.1.4a", "RF.1.4b",
}

# Explicit allowlist for evidence. A lesson ID alone is not sufficient.
# Each entry names only the dimensions directly supported by its description.
# Candidate evidence remains unclaimed until an educator approves it.
EXPLICIT_LESSON_EVIDENCE = {
    "RF.K.1d": ("Kindergarten", "Letter names",
                "direct instruction and choice-based independent letter-name assessment",
                ("direct_instruction", "independent_demonstration", "assessment_evidence")),
    "RL.K.1": ("Kindergarten", "Read short passages",
                "guided and independent key-detail questions",
                ("guided_practice", "independent_demonstration", "assessment_evidence")),
    "RL.K.2": ("Kindergarten", "Read short passages",
                "guided sequencing and retelling prompts",
                ("guided_practice",)),
    "RL.K.3": ("Kindergarten", "Read short passages",
                "character, setting, and event questions",
                ("assessment_evidence",)),
    "RI.K.1": ("Kindergarten", "Read short passages",
                "guided and independent informational detail questions",
                ("guided_practice", "independent_demonstration", "assessment_evidence")),
    "RI.K.2": ("Kindergarten", "Read short passages",
                "main-topic and supporting-detail questions",
                ("assessment_evidence",)),
    "RL.1.1": ("1", "Story details and retelling",
                "guided and independent story-detail questions",
                ("guided_practice", "independent_demonstration", "assessment_evidence")),
    "RL.1.2": ("1", "Story details and retelling",
                "direct retelling instruction and independent sequence questions",
                ("direct_instruction", "independent_demonstration", "assessment_evidence")),
    "RI.1.1": ("1", "Informational details",
                "guided and independent informational detail questions",
                ("guided_practice", "independent_demonstration", "assessment_evidence")),
    "RI.1.2": ("1", "Informational details",
                "main-topic and supporting-detail questions",
                ("assessment_evidence",)),
    "RL.2.1": ("2", "Read for meaning",
                "guided and independent passage-detail questions",
                ("guided_practice", "independent_demonstration", "assessment_evidence")),
    "RL.2.2": ("2", "Informational texts",
                "main-topic and detail questions",
                ("assessment_evidence",)),
    "RI.2.2": ("2", "Informational texts",
                "main-topic, detail, and vocabulary-in-context questions",
                ("assessment_evidence",)),
    "RL.3.2": ("3", "Retell a story",
                "direct retelling instruction and independent sequence questions",
                ("direct_instruction", "independent_demonstration", "assessment_evidence")),
    "RL.3.3": ("3", "Story clues",
                "character and inference questions",
                ("assessment_evidence",)),
    "RI.3.2": ("3", "Informational texts",
                "main-idea, detail, and vocabulary-in-context questions",
                ("assessment_evidence",)),
}

# Change a standard's value only after an educator reviews its listed evidence.
EDUCATOR_REVIEW_STATUS = {
    standard_id: "pending" for standard_id in EXPLICIT_LESSON_EVIDENCE
}

DIMENSIONS = (
    "direct_instruction",
    "guided_practice",
    "independent_demonstration",
    "assessment_evidence",
)

standards = []
for row in rows:
    explicit = EXPLICIT_LESSON_EVIDENCE.get(row["id"])
    evidence = []
    if explicit:
        _, lesson_title, evidence_description, evidence_dimensions = explicit
        grade_filename = {
            "K": "kindergarten",
            "1": "grade1",
            "2": "grade2",
            "3": "grade3",
        }[row["grade"]]
        evidence.append({
            "source": f"curriculum/{grade_filename}.py:{lesson_title}",
            "evidence_type": "lesson",
            "description": evidence_description,
            "evidence_dimensions": list(evidence_dimensions),
            "educator_review": EDUCATOR_REVIEW_STATUS[row["id"]],
        })
    approved_dimensions = {
        dimension
        for item in evidence
        if item["educator_review"] == "approved"
        for dimension in item["evidence_dimensions"]
    }
    coverage_flags = {
        dimension: dimension in approved_dimensions
        for dimension in DIMENSIONS
    }
    if approved_dimensions:
        status = "complete" if all(coverage_flags.values()) else "partial"
        gap = ("Some directly relevant evidence has educator approval, but "
               "grade-level breadth and/or remaining evidence dimensions are incomplete.")
    elif evidence:
        status = "unreviewed"
        gap = ("Candidate evidence is listed, but educator review is pending; "
               "no coverage dimensions are yet claimed.")
    else:
        status = "missing"
        gap = "No directly targeted lesson or assessment evidence was found in the starter curriculum."
    standards.append({
        **row,
        "coverage": {
            "status": status,
            **coverage_flags,
            "evidence": evidence,
            "gap": gap,
        },
    })

artifact = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "schema_version": "1.0",
    "scope": "National Common Core English Language Arts, Kindergarten through Grade 3",
    "source": "http://www.corestandards.org/ELA-Literacy/",
    "description": "Machine-validated curriculum gap matrix. Descriptions are abbreviated planning summaries, not reproduced full standard text.",
    "standards": standards,
}

output = Path(__file__).resolve().parents[1] / "standards" / "ccss_ela_k3.json"
output.write_text(json.dumps(artifact, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"Wrote {len(standards)} standards to {output}")
