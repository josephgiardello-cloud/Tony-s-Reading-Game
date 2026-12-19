"""Generate the machine-validated K-3 Common Core ELA standards artifact."""
import json
from pathlib import Path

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
    entry("L.K.5b", "Relate frequently occurring verbs and adjectives to their opposites."),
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
            ("W.2.5", "Focus on a topic and strengthen writing with support."),
            ("W.2.6", "Use digital tools to produce and publish writing."),
            ("W.2.7", "Participate in shared research and writing projects."),
            ("W.2.8", "Recall information or gather information from sources."),
        ]
        sl_entries = [
            ("SL.2.1a", "Follow agreed-upon rules for discussions."),
            ("SL.2.1b", "Build on others' talk and link comments to remarks."),
            ("SL.2.1c", "Seek clarification and further explanation in discussions."),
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
            ("L.2.2d", "Generalize learned spelling patterns when spelling words."),
            ("L.2.2e", "Consult reference materials, including dictionaries and glossaries."),
            ("L.2.3a", "Compare formal and informal uses of English."),
            ("L.2.4a", "Use sentence-level context as a clue."),
            ("L.2.4b", "Determine the meaning of a word formed with a known prefix and known word."),
            ("L.2.4c", "Use a known root as a clue to an unknown word with the same root."),
            ("L.2.4d", "Use meanings of individual words to predict compound-word meaning."),
            ("L.2.4e", "Use glossaries and beginning dictionaries to determine or clarify meaning."),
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
            ("RF.3.3d", "Read grade-appropriate irregularly spelled words."),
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
            ("SL.3.1a", "Prepare for discussions and draw on preparation and known information."),
            ("SL.3.1b", "Follow agreed-upon rules for discussions."),
            ("SL.3.1c", "Ask questions to check understanding, stay on topic, and link comments to others' remarks."),
            ("SL.3.1d", "Explain own ideas and understanding in light of discussion."),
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
            ("L.3.2c", "Use commas and quotation marks in dialogue."),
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


def evidence(lesson_title, description, *dimensions, source=None,
             evidence_type="lesson"):
    return {
        "lesson_title": lesson_title,
        "description": description,
        "dimensions": list(dimensions),
        "source": source,
        "evidence_type": evidence_type,
    }


INSTRUCTIONAL_CHECK = (
    "direct_instruction",
    "guided_practice",
    "independent_demonstration",
    "assessment_evidence",
)
QUESTION_CHECK = (
    "guided_practice",
    "independent_demonstration",
    "assessment_evidence",
)

# Only named lessons in the original grade modules are listed here. Descriptions
# cite the actual prompts or tasks; lesson skill tags are not used as evidence.
# These are candidate mappings only and remain pending educator review.
EXPLICIT_LESSON_EVIDENCE = {
    "RL.K.1": [
        evidence("Read short passages",
                 "Choice questions ask who is in Mia's story, what the cat did, and what the dog did.",
                 *QUESTION_CHECK),
    ],
    "RL.K.2": [
        evidence("Read short passages",
                 "Questions ask what happened first and next in Mia's ball story and what happened after rain in The Rainy Picnic.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RL.K.3": [
        evidence("Read short passages",
                 "Questions ask who is in Mia's story, where it happens, and what happens first.",
                 *QUESTION_CHECK),
    ],
    "RI.K.1": [
        evidence("Read short passages",
                 "Informational-passage questions ask what a seed needs, what a rabbit's shelter is, and where a root grows.",
                 *QUESTION_CHECK),
    ],
    "RI.K.2": [
        evidence("Read short passages",
                 "Questions ask what the butterfly-growth passage is mostly about and what a seed needs to grow.",
                 *QUESTION_CHECK),
    ],
    "RI.K.3": [
        evidence("Read short passages",
                 "Informational questions ask what comes after a caterpillar and what grows from a seed, making sequence relationships observable.",
                 *QUESTION_CHECK),
    ],
    "RF.K.1a": [
        evidence("Print concepts",
                 "Questions ask where to start an English line and where to look after reaching its end.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.K.1c": [
        evidence("Print concepts",
                 "The teaching text says spaces mark word boundaries; questions ask learners to count words in printed sentences.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.K.1d": [
        evidence("Letter names",
                 "Choice questions name uppercase letters and ask for their lowercase matches, including A/a through Z/z.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.K.2a": [
        evidence("Rhyming pairs",
                 "Choice and say-or-type prompts ask learners to identify or produce rhymes for pig, top, hen, map, and other words.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.K.2b": [
        evidence("Clap word beats",
                 "Questions ask learners to count syllable beats in words including banana, picnic, and butterfly.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.K.2c": [
        evidence("Start and ending",
                 "Questions ask learners to blend and split onsets and rimes, such as /m/ + /ap/ and map into m + ap.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.K.2d": [
        evidence("First and last sounds",
                 "Questions ask learners to identify initial and final phonemes in CVC words such as sun, map, and pet.",
                 *INSTRUCTIONAL_CHECK),
        evidence("Hear the middle vowel",
                 "Questions ask learners to identify and compare the medial short vowel in CVC words.",
                 *INSTRUCTIONAL_CHECK),
        evidence("Sound boxes",
                 "Interactive sound-box items require a phoneme-by-phoneme sequence for CVC words such as cat, pet, and rug.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.K.2e": [
        evidence("Change the sounds",
                 "Teaching text describes sound changes; printed-choice questions ask learners to select outcomes such as map to tap and pet to pen, but do not capture oral production.",
                 "direct_instruction", "guided_practice"),
    ],
    "RF.K.3a": [
        evidence("Letter sounds",
                 "Questions ask learners to match initial and final sounds in printed words such as map, sun, and top to letters; an adult can model the sounds.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.K.3b": [
        evidence("Hear the middle vowel",
                 "Questions identify words with short a, e, i, o, and u and compare medial vowel sounds.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.K.3c": [
        evidence("Kindergarten high-frequency words",
                 "Choice questions ask learners to recognize specific high-frequency words in isolation and in short sentences.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.K.4": [
        evidence("Read short passages",
                 "Learners are asked to read short connected passages and answer who, what, where, and sequence questions; the lesson explicitly says it does not check spoken-word accuracy.",
                 "direct_instruction", "independent_demonstration", "assessment_evidence"),
    ],
    "L.K.2b": [
        evidence("Print concepts",
                 "A question asks which end mark closes a question, with ? as the answer.",
                 *QUESTION_CHECK),
    ],
    "L.K.2c": [
        evidence("Type short words",
                 "Typed prompts give CVC phonemes and ask learners to enter a letter for each sound, as in /m/ /a/ /p/.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "L.K.2d": [
        evidence("Type short words",
                 "Typed spelling prompts require encoding simple CVC words from their phoneme sequences.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RL.1.1": [
        evidence("Story details and retelling",
                 "Questions ask what Jo found, who she showed it to, and where she found the mitten.",
                 *QUESTION_CHECK),
    ],
    "RL.1.2": [
        evidence("Story details and retelling",
                 "Questions ask what happened first, which choice retells the story, and what lesson Ava's story supports.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RL.1.3": [
        evidence("Story details and retelling",
                 "Questions identify Jo and her brother, the snow-covered path and gate, and events involving the lost mitten.",
                 *QUESTION_CHECK),
    ],
    "RI.1.1": [
        evidence("Informational details",
                 "Questions ask for explicit passage details, including what earthworm tunnels bring to roots and what an owl eats.",
                 *QUESTION_CHECK),
    ],
    "RI.1.2": [
        evidence("Informational details",
                 "Questions ask what passages about earthworms, owls, and squirrels are mostly about.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RI.1.3": [
        evidence("Informational details",
                 "Questions connect details and events, such as how owl eyes help it hunt and what happens to a seed's root.",
                 *QUESTION_CHECK),
    ],
    "RI.1.4": [
        evidence("Informational details",
                 "A question asks what the unfamiliar word migrate means in a passage about birds moving with the seasons.",
                 *QUESTION_CHECK),
    ],
    "RI.1.9": [
        evidence("Informational details",
                 "A paired-text question asks how owls and squirrels differ, using the Owls at Night and Squirrels in the Day passages.",
                 *QUESTION_CHECK),
    ],
    "RF.1.1a": [
        evidence("Print concepts and sentences",
                 "The lesson teaches sentence features and asks learners to identify a capitalized sentence and its end punctuation.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.1.2b": [
        evidence("Consonant blends",
                 "Teaching text illustrates blending /s/ /t/ /o/ /p/; written choices and typed spelling items do not capture oral production of one-syllable words.",
                 "direct_instruction", "guided_practice"),
    ],
    "RF.1.2d": [
        evidence("Segment spoken sounds",
                 "Interactive sound-box questions require segmenting one-syllable words such as cat, fish, stop, and plant into phonemes.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.1.3a": [
        evidence("Read digraph words",
                 "Questions identify ch and sh at word beginnings and endings; spelling items require ch or sh for one sound.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.1.3b": [
        evidence("Type short vowels",
                 "Typed prompts give short-vowel phonemes and require spelling and reading back one-syllable CVC words such as pin, hot, and cup.",
                 *INSTRUCTIONAL_CHECK),
        evidence("Read beginning blends",
                 "Passage questions identify one-syllable words beginning with blends such as fr, gr, fl, and cr.",
                 *QUESTION_CHECK),
    ],
    "RF.1.3c": [
        evidence("Silent e",
                 "Questions identify and spell one-syllable final-e words such as cake, pine, hope, and game.",
                 *INSTRUCTIONAL_CHECK),
        evidence("Common vowel teams",
                 "Questions sort or spell words with ai, ay, ee, ea, and oa vowel teams.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.1.3e": [
        evidence("Two-syllable words",
                 "Questions ask learners to identify two-syllable words and select printed splits of sunset and other longer words.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.1.3f": [
        evidence("Inflectional endings",
                 "Questions distinguish -s, -ed, and -ing forms by number or action time and ask learners to spell -ed and -ing forms.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.1.3g": [
        evidence("Sight words",
                 "The lesson distinguishes common from automatically irregular words, names said and was as surprising spellings, and asks learners to recognize them.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.1.4a": [
        evidence("Story details and retelling",
                 "The lesson asks learners to read short stories for key events, retell them in order, and answer text questions.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "L.1.2b": [
        evidence("Print concepts and sentences",
                 "Questions distinguish the ? for a question from the . that ends a statement.",
                 *QUESTION_CHECK),
    ],
    "L.1.2d": [
        evidence("Common vowel teams",
                 "Typed items require conventional spelling of taught common patterns, including day, team, boat, week, and soap.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "L.1.2e": [
        evidence("Type the sounds",
                 "Typed responses spell words from provided phoneme sequences, including stop, flag, clap, and swim.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RL.2.1": [
        evidence("Read a small story",
                 "Questions ask who, what, where, why, and how details in the story A Brave Little Kite, including why Lena avoided pulling the kite.",
                 *QUESTION_CHECK),
    ],
    "RL.2.2": [
        evidence("Read a small story",
                 "The literary text A Brave Little Kite includes the question 'What lesson does the ending support?' with the answer 'Teamwork helps.'",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RL.2.3": [
        evidence("Read a small story",
                 "Questions ask what challenge Lena faced and how she responded by asking Leo for help.",
                 *QUESTION_CHECK),
    ],
    "RL.2.4": [
        evidence("Read a small story",
                 "Questions on the poem Rain, Rain ask which words show the rain becomes calm and what makes a tapping sound.",
                 *QUESTION_CHECK),
    ],
    "RI.2.1": [
        evidence("Informational texts",
                 "Questions ask for details in informational passages, including what the sun warms and why monarchs migrate.",
                 *QUESTION_CHECK),
    ],
    "RI.2.2": [
        evidence("Informational texts",
                 "Questions ask for the main topic of multiparagraph texts, including Water on the Move and Plants in a Dry Place.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RI.2.3": [
        evidence("Informational texts",
                 "Questions connect events and ideas, including how cooling water vapor forms clouds and why cactus roots are wide.",
                 *QUESTION_CHECK),
    ],
    "RI.2.4": [
        evidence("Informational texts",
                 "Questions ask learners to determine meanings of cycle, habitat, and migrate from informational passage context.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RI.2.5": [
        evidence("Informational texts",
                 "Questions about A City Map ask what explains map symbols and what helps readers find directions.",
                 *QUESTION_CHECK),
    ],
    "RI.2.9": [
        evidence("Informational texts",
                 "A paired-text question asks how Water on the Move and Plants in a Dry Place are related.",
                 *QUESTION_CHECK),
    ],
    "RF.2.3a": [
        evidence("Silent-e review",
                 "Questions identify and spell regularly patterned one-syllable final-e words such as cape, kite, hope, and home.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.2.3b": [
        evidence("Long a teams",
                 "Questions identify and sort ai and ay words for long a.",
                 *INSTRUCTIONAL_CHECK),
        evidence("Long e and o teams",
                 "Questions identify ee, ea, oa, and ow spellings and distinguish the sounds they represent.",
                 *INSTRUCTIONAL_CHECK),
        evidence("Complex vowel teams",
                 "Questions sort oi, oy, and ou and use these teams in spelling and word recognition.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.2.3c": [
        evidence("Two-syllable decoding",
                 "Learners divide and blend words such as robot and music and identify open and closed syllable parts.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.2.3d": [
        evidence("Prefixes and suffixes",
                 "Questions ask what re-, pre-, un-, -ful, and -less mean in familiar base words.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.2.4a": [
        evidence("Read for meaning",
                 "The lesson asks learners to read short connected passages and answer checked detail and why questions.",
                 "direct_instruction", "independent_demonstration", "assessment_evidence"),
    ],
    "L.2.4a": [
        evidence("Informational texts",
                 "Questions ask what cycle, habitat, and migrate mean using clues in nearby informational sentences.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "L.2.4b": [
        evidence("Prefixes and suffixes",
                 "Questions use the parts re-, pre-, un-, -ful, and -less to determine meanings of whole words.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RL.3.1": [
        evidence("Constructed reading responses",
                 "The prompt 'Summarize Lin's problem and solution' requires a text-based response about the bridge problem, change, and result.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RL.3.2": [
        evidence("Retell a story",
                 "Questions ask learners to retell story events and identify the lesson in stories about practice and revision.",
                 *INSTRUCTIONAL_CHECK),
        evidence("Constructed reading responses",
                 "The prompt 'Explain the theme of Lin's story' requires the lesson, Lin's actions, and the result.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RL.3.3": [
        evidence("Story clues",
                 "Passage questions ask what problem Lin faces and which change helps her bridge hold weight.",
                 *QUESTION_CHECK),
    ],
    "RI.3.1": [
        evidence("Constructed reading responses",
                 "The prompt 'Explain how plate movement may cause an earthquake' requires details from the informational passage.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RI.3.2": [
        evidence("Informational texts",
                 "Questions ask for main ideas and supporting details in texts about tree rings, bees, evaporation, beavers, and river restoration.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RI.3.3": [
        evidence("Informational texts",
                 "Questions ask how a beaver dam creates a pond and how river changes slow erosion, connecting cause and effect.",
                 *QUESTION_CHECK),
    ],
    "RI.3.4": [
        evidence("Informational texts",
                 "Questions ask what camouflage, nocturnal, and other topic words mean in their passage context.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RI.3.8": [
        evidence("Constructed reading responses",
                 "The beaver-habitat response requires linking slower water to ponds and ponds to animal food or shelter.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RI.3.9": [
        evidence("Informational texts",
                 "A paired-text question compares Beavers Change a Wetland with Restoring a River and asks how both change water flow.",
                 *QUESTION_CHECK),
    ],
    "RF.3.3a": [
        evidence("Prefixes and suffixes",
                 "Questions identify base words and determine how re-, un-, -ful, -less, and inflectional endings change words.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.3.3b": [
        evidence("Latin-derived suffixes",
                 "Questions identify -tion, -ment, and -able and ask what -able means in readable and washable.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.3.3c": [
        evidence("Multisyllabic decoding",
                 "Questions divide sunset, napkin, and picnic, classify syllables in robot and music, and identify vowel-based decoding steps.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.3.3d": [
        evidence("High-frequency and irregular words",
                 "The lesson teaches that ough has different sounds in though, through, thought, and enough; scored sentence choices ask learners to recognize these words.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "RF.3.4a": [
        evidence("Meaning from stories",
                 "Learners read short passages and answer questions requiring passage details and simple inferences.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "W.3.4": [
        evidence("Constructed reading responses",
                 "Learners type short text-based answers to explicit prompts; the river-retelling item requires two sentences. The rubric checks selected content, not general writing quality.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "L.3.2e": [
        evidence("Spell multisyllabic words",
                 "Typed spelling items check conventional spellings of compounds and inflected forms such as sunset, raincoat, bedtime, helped, and jumping.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "L.3.4a": [
        evidence("Informational texts",
                 "Questions ask for meanings of words such as camouflage and nocturnal using nearby passage information.",
                 *INSTRUCTIONAL_CHECK),
    ],
    "L.3.4b": [
        evidence("Prefixes and suffixes",
                 "Questions combine familiar base words with prefixes and suffixes to determine meanings such as replay, unkind, helpful, and careless.",
                 *INSTRUCTIONAL_CHECK),
    ],
}


def supplemental_evidence(filename, title, instruction, scored_items,
                           adult_observation, independent=False,
                           scored_for_standard=True):
    source = f"curriculum/{filename}:{title}"
    scored_dimensions = (
        ["assessment_evidence"] if scored_for_standard else ["guided_practice"]
    )
    if independent and scored_for_standard:
        scored_dimensions.insert(0, "independent_demonstration")
    return [
        evidence(
            title,
            f"Instruction: {instruction}",
            "direct_instruction",
            "guided_practice",
            source=source,
        ),
        evidence(
            title,
            f"Scored app items: {scored_items}",
            *scored_dimensions,
            source=source,
            evidence_type="assessment",
        ),
        evidence(
            title,
            "Adult observation cue: "
            f"{adult_observation} This is an unrecorded adult-practice "
            "opportunity; the app stores no observation result.",
            "guided_practice",
            source=source,
            evidence_type="observation",
        ),
    ]


EXPLICIT_LESSON_EVIDENCE["RF.K.3a"].extend(supplemental_evidence(
    "supplemental_k1.json",
    "First Sounds and Letters",
    "models m with the first sound in moon, then practices matching first sounds to letters.",
    "eight scored letter-choice questions cover first sounds in sun, map, top, bed, fish, nose, log, and red; a ninth typed item asks for map.",
    "listen as the child says a word and its first sound, then names the matching letter.",
))
EXPLICIT_LESSON_EVIDENCE["RI.K.1"].extend(supplemental_evidence(
    "supplemental_k1.json",
    "Find a Text Detail",
    "models locating an answer in a read-aloud text, then practices another answer together.",
    "eight scored choices ask about details in short printed statements, including what hatches, where a frog swims, and what a plant needs.",
    "notice whether the child points to or tells a text detail and answers a follow-up.",
))
EXPLICIT_LESSON_EVIDENCE["W.K.2"] = supplemental_evidence(
    "supplemental_k1.json",
    "Tell About a Topic",
    "models naming a topic and fact and plans drawing, writing, or dictating a fact on paper with an adult.",
    "eight scored choices identify a topic, label, or relevant detail; they support planning but do not assess the child's actual drawing, dictation, or writing.",
    "look at the child's paper for a topic and fact and invite another detail.",
    scored_for_standard=False,
)
EXPLICIT_LESSON_EVIDENCE["SL.K.1b"] = supplemental_evidence(
    "supplemental_k1.json",
    "Keep a Conversation Going",
    "models a reply and plans several real conversational turns with an adult or peer.",
    "eight scored choices select a possible on-topic reply or follow-up question; they do not capture spoken conversation or multiple real exchanges.",
    "listen to real talk across turns and notice replies to a partner's ideas.",
    scored_for_standard=False,
)
EXPLICIT_LESSON_EVIDENCE["RF.1.3a"].extend(supplemental_evidence(
    "supplemental_k1.json",
    "Two Letters, One Starting Sound",
    "models sh in ship and reads words with sh, ch, and th.",
    "eight scored choices identify or complete sh, ch, and th words, and a ninth typed item spells ship.",
    "listen as the child reads words with the letter pairs and identifies their sounds.",
    independent=True,
))
EXPLICIT_LESSON_EVIDENCE["RI.1.1"].extend(supplemental_evidence(
    "supplemental_k1.json",
    "Ask About Text Details",
    "models finding words that answer questions about text and answers one question together.",
    "eight scored choices ask for explicit details in short text passages, such as what moves clouds, what a stool lacks, and what mittens cover.",
    "ask the child to point out or explain supporting words and ask a question of their own.",
    independent=True,
))
EXPLICIT_LESSON_EVIDENCE["W.1.3"] = supplemental_evidence(
    "supplemental_k1.json",
    "Plan and Write Events in Order",
    "models planning two events on paper and asks the child to write an ordered sequence with a detail and ending.",
    "eight scored choices identify event order, time words, details, and possible endings; they support planning but do not score the child's paper narrative.",
    "read the child's paper for event order, a detail, a time word, and an ending.",
    scored_for_standard=False,
)
EXPLICIT_LESSON_EVIDENCE["SL.1.1b"] = supplemental_evidence(
    "supplemental_k1.json",
    "Listen and Build on an Idea",
    "models a connected reply and plans real conversation with an adult or peer.",
    "eight scored choices select replies or questions that connect to a partner's idea; they do not record spoken responses or actual turn-taking.",
    "listen to real talk and notice responses across turns.",
    scored_for_standard=False,
)
EXPLICIT_LESSON_EVIDENCE["RL.2.1"].extend(supplemental_evidence(
    "supplemental_grade23.json",
    "Find Story Details",
    "models asking who, what, where, when, why, and how and looking back in the story.",
    "11 scored choices ask for explicit story or poem details, including four questions on Rain, Rain and who, what, where, when, why, and how facts.",
    "ask the child to point out story words that support an answer.",
))
EXPLICIT_LESSON_EVIDENCE["L.2.4a"].extend(supplemental_evidence(
    "supplemental_grade23.json",
    "Use Sentence Clues",
    "models using nearby words in a sentence to determine an unfamiliar word's meaning.",
    "eight scored choices ask for context-based meanings of parched, timid, huge, slick, mended, dozed, narrow, and exhausted.",
    "ask the child which nearby words helped explain the meaning.",
))
EXPLICIT_LESSON_EVIDENCE["W.2.1"] = supplemental_evidence(
    "supplemental_grade23.json",
    "Plan an Opinion",
    "models writing an opinion, reasons, and a closing on paper; the choices are stated to support, not replace, writing.",
    "eight scored choices identify an opinion, reasons, details, a topic introduction, and a closing; they assess planning choices, not a written opinion piece.",
    "read the child's paper for an opinion, connected reasons, and a closing.",
    scored_for_standard=False,
)
EXPLICIT_LESSON_EVIDENCE["SL.2.1b"] = supplemental_evidence(
    "supplemental_grade23.json",
    "Build on a Partner's Idea",
    "models taking turns and responding to a partner during real discussion.",
    "eight scored choices select responses that connect to a partner's idea; the lesson explicitly says they do not replace oral discussion.",
    "join or listen to discussion and notice turn-taking and links to a partner's ideas.",
    scored_for_standard=False,
)
EXPLICIT_LESSON_EVIDENCE["RL.3.1"].extend(supplemental_evidence(
    "supplemental_grade23.json",
    "Support an Answer with Details",
    "models answering story questions with details the text gives and explaining which detail supports the answer.",
    "eight scored choices ask about explicit details in a poem and short story-like passages, including where a mouse was and why Jun used a plank.",
    "ask the child to name or point to a supporting detail.",
))
EXPLICIT_LESSON_EVIDENCE["L.3.4a"].extend(supplemental_evidence(
    "supplemental_grade23.json",
    "Solve Words in Context",
    "models using surrounding sentence clues to determine unfamiliar word meanings.",
    "eight scored choices ask for meanings of gather, fragile, steep, crowded, reluctant, arranged, shallow, and scent in context.",
    "ask the child to explain which sentence words support the chosen meaning.",
))
EXPLICIT_LESSON_EVIDENCE["W.3.2"] = supplemental_evidence(
    "supplemental_grade23.json",
    "Plan an Informational Piece",
    "models writing a plant report with an introduction, grouped accurate facts, details, and a conclusion.",
    "eight scored choices identify topic sentences, relevant facts, organization, supporting details, conclusions, and checking a source; they do not assess the child's written report.",
    "read the child's paper for a clear topic, grouped accurate facts, details, and a conclusion.",
    scored_for_standard=False,
)
EXPLICIT_LESSON_EVIDENCE["SL.3.1c"] = supplemental_evidence(
    "supplemental_grade23.json",
    "Ask and Explain in Discussion",
    "models checking an unclear point and asking a partner a focused clarification question.",
    "four scored choices ask how to clarify an idea, such as asking what 'cozy' means or where more light is needed; they do not capture spoken discussion.",
    "join or listen to discussion and notice whether the child asks for clarification.",
    scored_for_standard=False,
)
EXPLICIT_LESSON_EVIDENCE["SL.3.1d"] = supplemental_evidence(
    "supplemental_grade23.json",
    "Ask and Explain in Discussion",
    "models explaining an idea in response to a partner's question.",
    "four scored choices select explanations for ideas, such as why a low shelf helps or a basket keeps books near; they do not capture spoken discussion.",
    "join or listen to discussion and notice whether the child explains an idea.",
    scored_for_standard=False,
)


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
    explicit = EXPLICIT_LESSON_EVIDENCE.get(row["id"], ())
    evidence = []
    for candidate in explicit:
        lesson_title = candidate["lesson_title"]
        evidence_description = candidate["description"]
        evidence_dimensions = candidate["dimensions"]
        grade_filename = {
            "K": "kindergarten",
            "1": "grade1",
            "2": "grade2",
            "3": "grade3",
        }[row["grade"]]
        evidence.append({
            "source": candidate["source"] or (
                f"curriculum/{grade_filename}.py:{lesson_title}"
            ),
            "evidence_type": candidate["evidence_type"],
            "description": evidence_description,
            "evidence_dimensions": evidence_dimensions,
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
        gap = ("No candidate evidence is currently mapped; this does not establish "
               "that no relevant activity exists.")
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
