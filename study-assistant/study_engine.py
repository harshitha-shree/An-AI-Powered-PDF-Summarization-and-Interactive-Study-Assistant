"""Core logic: PDF text extraction, summarization, retrieval Q&A, quizzes, flashcards.

Two modes:
  * LLM mode  - used when ANTHROPIC_API_KEY is set (better quality).
  * Offline   - pure-Python extractive methods (TF-IDF); no network needed.
"""
import json
import math
import os
import random
import re
from collections import Counter

from pypdf import PdfReader

STOP = set("""a about above after again against all also am an and any are as at be because been before being below
between both but by can could did do does doing down during each few for from further had has have having he her
here hers him his how i if in into is it its itself just me more most my no nor not now of off on once only or other
our out over own same she should so some such than that the their them then there these they this those through to
too under until up very was we were what when where which while who whom why will with would you your also may
might shall using used use one two however thus therefore et al fig figure table""".split())


# ----------------------------------------------------------------- text utils
def tokenize(text):
    return [w for w in re.findall(r"[a-z][a-z\-']{2,}", text.lower()) if w not in STOP]


def split_sentences(text):
    text = re.sub(r"\s+", " ", text).strip()
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])", text)
    out = []
    for p in parts:
        words = p.split()
        # PDFs sometimes lack punctuation: break very long runs into ~30-word pieces
        for i in range(0, len(words), 30) if len(words) > 60 else [0]:
            piece = " ".join(words[i:i + 30]) if len(words) > 60 else p.strip()
            if piece:
                out.append(piece)
    return out


def extract_pages(file_obj):
    reader = PdfReader(file_obj)
    return [(page.extract_text() or "") for page in reader.pages]


# ------------------------------------------------------------------- Document
class Document:
    def __init__(self, name, pages):
        self.name = name
        self.pages = pages
        self.sentences = []  # (text, page_no)
        for i, p in enumerate(pages, 1):
            for s in split_sentences(p):
                self.sentences.append((s, i))
        self.text = "\n\n".join(pages)
        self.word_freq = Counter(t for s, _ in self.sentences for t in tokenize(s))
        self.chunks = self._make_chunks(window=4, stride=2)
        df = Counter()
        for c in self.chunks:
            df.update(set(c["tokens"]))
        n = max(len(self.chunks), 1)
        self.idf = {t: math.log((n + 1) / (d + 0.5)) + 1 for t, d in df.items()}
        for c in self.chunks:
            c["vec"] = self._vec(c["tokens"])

    @property
    def is_empty(self):
        return len(self.text.strip()) < 50

    def _make_chunks(self, window, stride):
        chunks = []
        for i in range(0, max(len(self.sentences), 1), stride):
            group = self.sentences[i:i + window]
            if not group:
                break
            text = " ".join(s for s, _ in group)
            chunks.append({"text": text, "page": group[0][1], "tokens": tokenize(text)})
        return chunks

    def _vec(self, tokens):
        tf = Counter(tokens)
        v = {t: (1 + math.log(c)) * self.idf.get(t, 1.0) for t, c in tf.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {t: x / norm for t, x in v.items()}

    def retrieve(self, query, k=4):
        q = self._vec(tokenize(query))
        scored = []
        for c in self.chunks:
            score = sum(w * c["vec"].get(t, 0) for t, w in q.items())
            if score > 0:
                scored.append((score, c))
        scored.sort(key=lambda x: -x[0])
        return [c for _, c in scored[:k]]

    def keywords(self, n=12):
        return [w for w, _ in self.word_freq.most_common(n * 3)
                if len(w) > 4][:n]

    def ranked_sentences(self):
        """Sentences scored by normalised keyword frequency, best first."""
        if not self.word_freq:
            return []
        top = self.word_freq.most_common(1)[0][1]
        out = []
        for idx, (s, page) in enumerate(self.sentences):
            toks = tokenize(s)
            words = s.split()
            if not 8 <= len(words) <= 45 or not toks:
                continue
            score = sum(self.word_freq[t] / top for t in toks) / math.sqrt(len(toks))
            out.append((score, idx, s, page))
        out.sort(key=lambda x: -x[0])
        return out


# ------------------------------------------------------------------------ LLM
def llm_available():
    return bool(os.getenv("ANTHROPIC_API_KEY"))


def _llm(system, prompt, max_tokens=2000):
    import anthropic
    client = anthropic.Anthropic()
    msg = client.messages.create(
        model=os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5"),
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": prompt}],
    )
    return "".join(b.text for b in msg.content if b.type == "text")


def _llm_json(system, prompt, max_tokens=3000):
    raw = _llm(system + " Respond with valid JSON only, no markdown fences.", prompt, max_tokens)
    raw = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.M).strip()
    return json.loads(raw)


MAX_CHARS = 60000


def _doc_context(doc):
    return doc.text[:MAX_CHARS]


# -------------------------------------------------------------------- summary
LENGTHS = {"short": 3, "medium": 6, "long": 12}


def summarize(doc, length="medium"):
    n = LENGTHS.get(length, 6)
    if llm_available():
        try:
            words = {"short": "about 80", "medium": "about 200", "long": "about 450"}[length if length in LENGTHS else "medium"]
            text = _llm(
                "You summarize study material for students. Be accurate; do not invent facts.",
                f"Summarize this document in {words} words, then list 5-8 key takeaways as bullet points "
                f"starting with '- '.\n\nDOCUMENT:\n{_doc_context(doc)}",
            )
            return {"mode": "llm", "summary": text}
        except Exception as e:  # fall back gracefully
            return {"mode": "offline", "summary": _extractive(doc, n), "warning": f"LLM failed: {e}"}
    return {"mode": "offline", "summary": _extractive(doc, n)}


def _extractive(doc, n):
    ranked = doc.ranked_sentences()[:n]
    ranked.sort(key=lambda x: x[1])  # restore document order
    return "\n".join(f"- {s} (p.{p})" for _, _, s, p in ranked) or "Not enough text to summarize."


# ------------------------------------------------------------------------ Q&A
def answer(doc, question, history=None):
    hits = doc.retrieve(question, k=4)
    sources = sorted({c["page"] for c in hits})
    if llm_available() and hits:
        try:
            ctx = "\n\n".join(f"[Page {c['page']}] {c['text']}" for c in hits)
            convo = "\n".join(f"{m['role']}: {m['content']}" for m in (history or [])[-6:])
            text = _llm(
                "You are a study assistant. Answer ONLY from the provided excerpts and cite pages like (p.3). "
                "If the answer is not in the excerpts, say so.",
                f"EXCERPTS:\n{ctx}\n\nCONVERSATION:\n{convo}\n\nQUESTION: {question}",
                1200,
            )
            return {"mode": "llm", "answer": text, "pages": sources}
        except Exception as e:
            pass
    if not hits:
        return {"mode": "offline", "answer": "I couldn't find anything about that in the document.", "pages": []}
    q = set(tokenize(question))
    best = []
    for c in hits[:2]:
        for s in split_sentences(c["text"]):
            overlap = len(q & set(tokenize(s)))
            best.append((overlap, s, c["page"]))
    best.sort(key=lambda x: -x[0])
    lines = [f"{s} (p.{p})" for _, s, p in best[:3]]
    return {"mode": "offline", "answer": " ".join(lines), "pages": sources}


# ----------------------------------------------------------------------- quiz
def make_quiz(doc, n=5):
    if llm_available():
        try:
            data = _llm_json(
                "You write fair multiple-choice questions from study material.",
                f"Write {n} multiple-choice questions from the document. JSON format: "
                '{"questions":[{"question":str,"options":[4 strings],"answer_index":int,"explanation":str}]}'
                f"\n\nDOCUMENT:\n{_doc_context(doc)}",
            )
            return {"mode": "llm", "questions": data["questions"][:n]}
        except Exception:
            pass
    return {"mode": "offline", "questions": _cloze_quiz(doc, n)}


def _cloze_quiz(doc, n):
    pool = doc.keywords(30)
    ranked = doc.ranked_sentences()[: n * 4]
    rng = random.Random(len(doc.text))
    questions, used = [], set()
    for _, _, s, page in ranked:
        cands = [w for w in pool if re.search(rf"\b{re.escape(w)}\b", s, re.I)]
        if not cands or len(questions) >= n:
            continue
        target = max(cands, key=len)
        if target in used:
            continue
        used.add(target)
        blank = re.sub(rf"\b{re.escape(target)}\b", "_____", s, count=1, flags=re.I)
        distractors = rng.sample([w for w in pool if w != target], k=min(3, len(pool) - 1))
        options = distractors + [target]
        rng.shuffle(options)
        questions.append({
            "question": f"Fill in the blank: {blank}",
            "options": options,
            "answer_index": options.index(target),
            "explanation": f"From page {page}: {s}",
        })
    return questions


# ------------------------------------------------------------------ flashcards
def make_flashcards(doc, n=8):
    if llm_available():
        try:
            data = _llm_json(
                "You create concise study flashcards.",
                f"Create {n} flashcards covering the most important concepts. JSON: "
                '{"cards":[{"front":str,"back":str}]}' f"\n\nDOCUMENT:\n{_doc_context(doc)}",
            )
            return {"mode": "llm", "cards": data["cards"][:n]}
        except Exception:
            pass
    cards, seen = [], set()
    for term in doc.keywords(n * 3):
        for _, _, s, page in doc.ranked_sentences():
            if re.search(rf"\b{re.escape(term)}\b", s, re.I) and s not in seen:
                seen.add(s)
                cards.append({"front": f"Explain: {term.title()}", "back": f"{s} (p.{page})"})
                break
        if len(cards) >= n:
            break
    return {"mode": "offline", "cards": cards}
