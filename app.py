import streamlit as st
import fitz
from collections import Counter
from utils.mcq import generate_mcqs
from utils.summarizer import summarize
from utils.text_utils import split_into_sentences

st.set_page_config(
    page_title="Research Paper Analysis Tool",
    page_icon="📄",
    layout="wide"
)

st.title("📄 Research Paper Analysis Tool")

st.caption(
    "Upload any academic research paper (PDF) and get an AI-generated "
    "summary, keyword extraction, flashcards, and quiz questions — "
    "works across fields like AI/ML, healthcare, food science, "
    "agriculture, and more."
)

with st.sidebar:

    st.header("ℹ️ About this app")

    st.write(
        "This tool analyzes any academic research paper PDF using "
        "a local AI summarization model, no external API required."
    )

    st.markdown(
        """
        **How to use:**
        1. Upload a research paper (PDF)
        2. Explore the tabs:
           - 📊 Dashboard — quick stats
           - 📝 Summary — AI-generated summary
           - 🔍 Search — find a keyword in the paper
           - 🏷️ Keywords — most frequent terms
           - 🧠 Flashcards — key terms & definitions
           - ✅ MCQs — auto-generated quiz
           - 📖 Paper — full extracted text
        """
    )

    st.caption(
        "Note: works best on text-based PDFs. Scanned/image-only "
        "PDFs cannot be read."
    )

uploaded_file = st.file_uploader(
    "Upload a Research Paper",
    type=["pdf"]
)

if uploaded_file:

    st.success(f"Uploaded: {uploaded_file.name}")

    pdf = fitz.open(
        stream=uploaded_file.read(),
        filetype="pdf"
    )

    text = ""

    for page in pdf:
        text += page.get_text()

    pages = len(pdf)
    words = len(text.split())
    characters = len(text)
    reading_time = max(1, words // 200)

    stopwords = {
        "the","and","of","to","a","in","is","for","on",
        "that","with","as","are","this","an","by","be",
        "or","from","at","it","we","our","their","was",
        "were","can","will","has","have","had","not",
        "but","into","than","also","using","used",
        "paper","study","research"
    }

    cleaned = []

    for word in text.lower().split():

        word = word.strip(".,!?()[]{}:;\"'")

        if (
            len(word) > 3
            and word not in stopwords
            and not any(char.isdigit() for char in word)
        ):
            cleaned.append(word)

    counter = Counter(cleaned)

    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(
        [
            "📊 Dashboard",
            "📝 Summary",
            "🔍 Search",
            "🏷️ Keywords",
            "🧠 Flashcards",
            "✅ MCQs",
            "📖 Paper"
        ]
    )

    with tab1:

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Pages", pages)
        c2.metric("Words", words)
        c3.metric("Characters", characters)
        c4.metric("Reading Time", f"{reading_time} min")

    with tab2:

        st.subheader("📝 Paper Summary")

        with st.spinner("Generating AI summary... (first run can take a minute)"):
            summary = summarize(text)

        if summary.strip():

            st.info(summary)

        else:

            st.info("Summary not available.")

    with tab3:

        st.subheader("🔍 Search Inside Paper")

        keyword = st.text_input("Enter keyword")

        if keyword:

            if keyword.lower() in text.lower():

                st.success("Keyword Found")

                index = text.lower().find(keyword.lower())

                start = max(0, index - 200)
                end = min(len(text), index + 500)

                st.write(text[start:end])

            else:

                st.error("Keyword Not Found")

    with tab4:

        st.subheader("🏷️ Top Keywords")

        for word, count in counter.most_common(10):
            st.write(f"**{word}** : {count}")

    with tab5:

        st.subheader("🧠 Study Flashcards")

        top_keywords = [
            word for word, count in counter.most_common(20)
        ]

        flashcards = []

        used_sentences = set()

        sentences = split_into_sentences(text)

        for keyword in top_keywords:

            if len(flashcards) >= 10:
                break

            best_sentence = None

            for sentence in sentences:

                word_count = len(sentence.split())

                # Skip very short fragments (often headers/titles)
                # and very long run-on sentences.
                if word_count < 10 or word_count > 40:
                    continue

                if sentence in used_sentences:
                    continue

                if keyword.lower() in sentence.lower():
                    best_sentence = sentence
                    break

            if best_sentence:

                flashcards.append(
                    {
                        "term": keyword.title(),
                        "definition": best_sentence
                    }
                )

                used_sentences.add(best_sentence)

        if flashcards:

            for i, card in enumerate(flashcards, start=1):

                with st.expander(f"📘 Flashcard {i}"):

                    st.markdown(
                        f"### {card['term']}"
                    )

                    st.write(
                        card["definition"]
                    )

        else:

            st.info(
                "No flashcards could be generated."
            )

    with tab6:

        st.subheader("✅ MCQ Generator")

        mcqs = generate_mcqs(text)

        for i, mcq in enumerate(mcqs, start=1):

            with st.expander(f"MCQ {i}"):

                st.write(mcq["question"])

                for option in mcq["options"]:
                    st.write(f"• {option}")

                st.success(
                    f"Correct Answer: {mcq['answer']}"
                )

    with tab7:

        st.subheader("📖 Full Paper")

        st.text_area(
            "",
            text,
            height=500
        )

else:

    st.info(
        "👆 Upload a PDF research paper above to get started."
    )