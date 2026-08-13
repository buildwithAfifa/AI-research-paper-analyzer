import re


def split_into_sentences(text):
    """
    A simple sentence splitter that's a bit smarter than just
    splitting on every ".", so it doesn't break sentences apart at
    single-letter abbreviations like "J. Griffith".
    """

    text = text.replace("\n", " ")

    # Temporarily hide periods that come right after a single
    # capital letter (common in author initials), so they don't get
    # treated as the end of a sentence.
    text = re.sub(r"\b([A-Z])\.\s", r"\1__DOT__ ", text)

    raw_sentences = re.split(r"(?<=[.!?])\s+", text)

    sentences = [
        sentence.replace("__DOT__", ".").strip()
        for sentence in raw_sentences
        if sentence.strip()
    ]

    return sentences