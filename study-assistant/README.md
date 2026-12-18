# AI-Powered PDF Summarization & Interactive Study Assistant

Upload a PDF and get a summary, ask questions about it (with page citations), take an auto-generated
quiz, and flip through flashcards.

## Features
- **Summaries** – short / medium / long
- **Chat with your PDF** – retrieval (TF-IDF) over page-aware chunks, answers cite pages
- **Quiz** – multiple choice with instant feedback and score
- **Flashcards** – click to flip
- **Two modes** – *LLM mode* (Claude, set `ANTHROPIC_API_KEY`) for best quality, or fully *offline*
  extractive mode that needs no API key.

## Run
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # optionally add ANTHROPIC_API_KEY
python app.py               # http://127.0.0.1:5000
```

## Test
```bash
pytest -q
```

## Layout
```
app.py            Flask routes
study_engine.py   extraction, summarizer, retrieval, quiz, flashcards, LLM wrapper
templates/ static/  front-end
tests/            pytest suite
```

## Notes
- Scanned (image-only) PDFs have no text layer; they need OCR first.
- Documents are held in memory and lost on restart (fine for a study tool; swap `DOCS` for a DB if needed).
- In LLM mode, only the first ~60k characters are sent for summary/quiz/flashcards.
