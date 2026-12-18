import os
import uuid
from io import BytesIO

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

import study_engine as eng

load_dotenv()
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024  # 25 MB
DOCS = {}  # in-memory store: doc_id -> Document


def _doc():
    doc = DOCS.get(request.args.get("doc_id") or (request.get_json(silent=True) or {}).get("doc_id"))
    if not doc:
        return None, (jsonify(error="Unknown document. Please upload a PDF first."), 404)
    return doc, None


@app.get("/")
def index():
    return render_template("index.html", llm=eng.llm_available())


@app.post("/api/upload")
def upload():
    f = request.files.get("file")
    if not f or not f.filename.lower().endswith(".pdf"):
        return jsonify(error="Please upload a .pdf file."), 400
    try:
        pages = eng.extract_pages(BytesIO(f.read()))
    except Exception as e:
        return jsonify(error=f"Could not read PDF: {e}"), 400
    doc = eng.Document(f.filename, pages)
    if doc.is_empty:
        return jsonify(error="No extractable text found (scanned PDFs need OCR)."), 422
    doc_id = uuid.uuid4().hex
    DOCS[doc_id] = doc
    return jsonify(doc_id=doc_id, name=doc.name, pages=len(pages),
                   words=len(doc.text.split()), keywords=doc.keywords(10),
                   mode="llm" if eng.llm_available() else "offline")


@app.post("/api/summary")
def summary():
    doc, err = _doc()
    if err:
        return err
    return jsonify(eng.summarize(doc, request.json.get("length", "medium")))


@app.post("/api/ask")
def ask():
    doc, err = _doc()
    if err:
        return err
    q = (request.json.get("question") or "").strip()
    if not q:
        return jsonify(error="Empty question."), 400
    return jsonify(eng.answer(doc, q, request.json.get("history")))


@app.post("/api/quiz")
def quiz():
    doc, err = _doc()
    if err:
        return err
    return jsonify(eng.make_quiz(doc, int(request.json.get("n", 5))))


@app.post("/api/flashcards")
def flashcards():
    doc, err = _doc()
    if err:
        return err
    return jsonify(eng.make_flashcards(doc, int(request.json.get("n", 8))))


if __name__ == "__main__":
    app.run(debug=True, port=int(os.getenv("PORT", 5000)))
