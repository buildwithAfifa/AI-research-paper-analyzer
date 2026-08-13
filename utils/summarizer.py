import re
import streamlit as st
from transformers import pipeline


@st.cache_resource(show_spinner=False)
def load_summarizer():
    """
    Loads a small pretrained summarization model once and caches it
    so it isn't reloaded every time Streamlit reruns the app.
    """
    return pipeline(
        "summarization",
        model="sshleifer/distilbart-cnn-12-6"
    )


# Common section headings found in most academic papers, regardless
# of field. These are only used to LOCATE sections in the paper, not
# to label anything in the final output.
SECTION_HEADINGS = [
    "abstract",
    "introduction",
    "background",
    "literature review",
    "related work",
    "materials and methods",
    "methodology",
    "methods",
    "results and discussion",
    "results",
    "discussion",
    "conclusion",
    "conclusions",
    "summary and conclusions",
    "acknowledgements",
    "references"
]


def _find_section(text, heading_names):
    """
    Looks for one of the given heading names in the paper and returns
    the text that follows it, up until the next known section heading.
    Returns None if the heading isn't found.
    """

    lower_text = text.lower()

    for heading in heading_names:

        pattern = r"\b" + re.escape(heading) + r"\b"
        match = re.search(pattern, lower_text)

        if not match:
            continue

        start = match.end()
        end = len(text)

        for other in SECTION_HEADINGS:

            if other in heading_names:
                continue

            other_match = re.search(
                r"\b" + re.escape(other) + r"\b",
                lower_text[start:]
            )

            if other_match:
                candidate_end = start + other_match.start()

                if candidate_end < end:
                    end = candidate_end

        section_text = text[start:end].strip()

        if len(section_text.split()) > 20:
            return section_text

    return None


def extract_core_sections(text):
    """
    Tries to pull out the paper's Abstract and Conclusion sections.
    These two sections best capture a paper's actual purpose and
    findings, regardless of academic field, so feeding just these to
    the AI model produces a much more focused summary than feeding
    the whole paper (which is mostly background/methodology detail).

    Returns None if neither section could be found, so the caller can
    fall back to summarizing the full paper instead.
    """

    abstract = _find_section(text, ["abstract"])

    conclusion = _find_section(
        text,
        ["conclusion", "conclusions", "summary and conclusions"]
    )

    parts = [part for part in [abstract, conclusion] if part]

    if not parts:
        return None

    return " ".join(parts)


def chunk_text(text, max_words=450):
    """
    Splits text into word-based chunks, since the model can only
    read a limited amount of text at once.
    """
    words = text.split()
    chunks = []

    for i in range(0, len(words), max_words):
        chunk = " ".join(words[i:i + max_words])
        chunks.append(chunk)

    return chunks


def _summarize_chunks(summarizer, chunks):
    """
    Summarizes each chunk individually and returns the list of
    chunk-level summaries.
    """

    chunk_summaries = []

    for chunk in chunks:

        word_count = len(chunk.split())

        if word_count < 40:
            continue

        max_len = min(120, max(30, word_count // 2))
        min_len = max(15, max_len // 3)

        try:
            result = summarizer(
                chunk,
                max_length=max_len,
                min_length=min_len,
                do_sample=False,
                truncation=True
            )
            chunk_summaries.append(result[0]["summary_text"])
        except Exception:
            continue

    return chunk_summaries


def summarize(text):
    """
    Generates one coherent AI summary for the given paper text.

    Preferred path: if the paper's Abstract and Conclusion sections
    can be found, summarize those directly, since they already
    contain the paper's actual purpose and findings.

    Fallback path: if those sections can't be found (some papers use
    non-standard formatting), summarize the full paper using the
    chunk-then-combine approach instead.
    """

    summarizer = load_summarizer()

    text = text.strip()

    if not text:
        return "Summary not available."

    core_text = extract_core_sections(text)

    if core_text and len(core_text.split()) > 60:
        source_text = core_text
    else:
        source_text = text

    chunks = chunk_text(source_text)

    # Limit how many chunks we process so it stays reasonably fast
    # on a normal laptop, even for very long papers.
    chunks = chunks[:8]

    chunk_summaries = _summarize_chunks(summarizer, chunks)

    if not chunk_summaries:
        return "Summary not available."

    combined = " ".join(chunk_summaries)

    if len(chunk_summaries) == 1:
        return combined.strip()

    combined_word_count = len(combined.split())

    final_max_len = min(180, max(60, combined_word_count // 2))
    final_min_len = max(40, final_max_len - 60)

    try:
        final_result = summarizer(
            combined,
            max_length=final_max_len,
            min_length=final_min_len,
            do_sample=False,
            truncation=True
        )
        return final_result[0]["summary_text"].strip()
    except Exception:
        return combined.strip()