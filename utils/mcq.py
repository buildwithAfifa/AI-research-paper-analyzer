import random
from collections import Counter
from utils.text_utils import split_into_sentences


STOPWORDS = {
    "the", "and", "of", "to", "a", "in", "is", "for", "on",
    "that", "with", "as", "are", "this", "an", "by", "be",
    "or", "from", "at", "it", "we", "our", "their", "was",
    "were", "can", "will", "has", "have", "had", "not",
    "but", "into", "than", "also", "using", "used",
    "paper", "study", "research", "which", "these", "those",
    "there", "such", "been", "its", "may", "more", "most"
}


def _get_top_keywords(text, top_n=20):
    """
    Finds the most frequently occurring meaningful words in the
    paper, the same way the Keywords tab does.
    """

    cleaned = []

    for word in text.lower().split():

        word = word.strip(".,!?()[]{}:;\"'")

        if (
            len(word) > 3
            and word not in STOPWORDS
            and not any(char.isdigit() for char in word)
        ):
            cleaned.append(word)

    counter = Counter(cleaned)

    return [word for word, count in counter.most_common(top_n)]


def generate_mcqs(text, num_questions=10):
    """
    Generates fill-in-the-blank style MCQs based on the paper's own
    content. For each question, a real keyword is blanked out of a
    real sentence from the paper, and the wrong answer options are
    other real keywords from the same paper (not hardcoded words),
    so this works for any academic field.
    """

    sentences = split_into_sentences(text)
    top_keywords = _get_top_keywords(text)

    if not top_keywords:
        return []

    mcqs = []
    used_sentences = set()
    used_keywords = set()

    for keyword in top_keywords:

        if len(mcqs) >= num_questions:
            break

        if keyword in used_keywords:
            continue

        chosen_sentence = None

        for sentence in sentences:

            word_count = len(sentence.split())

            # Skip very short fragments (often headers/titles) and
            # very long run-on sentences.
            if word_count < 12 or word_count > 40:
                continue

            if sentence in used_sentences:
                continue

            if f" {keyword} " in f" {sentence.lower()} ":
                chosen_sentence = sentence
                break

        if not chosen_sentence:
            continue

        # Replace the keyword with a blank, keeping every other
        # word in the sentence exactly as it was written.
        words_in_sentence = chosen_sentence.split()

        question_words = []
        already_replaced = False

        for word in words_in_sentence:

            cleaned_word = word.strip(".,!?()[]{}:;\"'").lower()

            if cleaned_word == keyword and not already_replaced:
                question_words.append("_____")
                already_replaced = True
            else:
                question_words.append(word)

        if not already_replaced:
            continue

        question_text = " ".join(question_words)

        # Build distractors from the paper's OTHER top keywords,
        # never from hardcoded words, so this works for any field.
        distractor_pool = [
            word for word in top_keywords
            if word != keyword and word not in chosen_sentence.lower()
        ]

        if len(distractor_pool) < 3:
            continue

        distractors = random.sample(distractor_pool, 3)

        options = distractors + [keyword]
        random.shuffle(options)

        mcqs.append(
            {
                "question": (
                    "Which word best completes this statement "
                    f"from the paper?\n\n{question_text}"
                ),
                "options": [option.title() for option in options],
                "answer": keyword.title()
            }
        )

        used_sentences.add(chosen_sentence)
        used_keywords.add(keyword)

    return mcqs