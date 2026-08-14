# 📄 AI Research Paper Analyzer

Upload any academic research paper (PDF) and get an AI-generated summary, keyword extraction, flashcards, and quiz questions — works across fields (AI/ML, healthcare, food science, agriculture, engineering, etc.), not hardcoded to any topic.

🔗 **Live demo:** https://afifaz-ai-research-paper-analyzer.streamlit.app/

## Features
- 📊 Dashboard — page/word/character count, reading time
- 📝 AI-generated summary (local pretrained model, no external API)
- 🔍 In-paper keyword search
- 🏷️ Top keywords
- 🧠 Auto-generated flashcards
- ✅ Auto-generated MCQs
- 📖 Full extracted text

## Tech Stack
Python · Streamlit · PyMuPDF · Hugging Face Transformers + PyTorch (DistilBART)

## Run locally
```bash
git clone https://github.com/buildwithAfifa/AI-research-paper-analyzer.git
cd AI-research-paper-analyzer
pip install -r requirements.txt
streamlit run app.py
```

## Known Limitations
- Text-based PDFs only (no OCR for scanned papers)
- Best results on papers with a clear Abstract/Conclusion section
- Small local model, so summaries stay close to original wording

---
Built by Afifa