import io, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ.pop("ANTHROPIC_API_KEY", None)
import study_engine as eng
from app import app

TEXT = ("Photosynthesis is the process by which plants convert sunlight into chemical energy. "
        "Chlorophyll in the chloroplasts absorbs light energy during photosynthesis. "
        "The light reactions produce ATP and NADPH inside the thylakoid membranes of chloroplasts. "
        "The Calvin cycle uses ATP and NADPH to fix carbon dioxide into glucose in the stroma. "
        "Plants release oxygen as a by-product of the light reactions of photosynthesis. "
        "Cellular respiration in mitochondria later releases the stored energy from glucose.")

def doc(): return eng.Document("t.pdf", [TEXT, TEXT.replace("Plants", "Algae")])

def test_summary(): assert "(p." in eng.summarize(doc(), "short")["summary"]
def test_answer():
    r = eng.answer(doc(), "Where does the Calvin cycle happen?")
    assert "stroma" in r["answer"]
def test_quiz():
    qs = eng.make_quiz(doc(), 3)["questions"]
    assert qs and all(q["options"][q["answer_index"]] for q in qs)
def test_cards(): assert eng.make_flashcards(doc(), 3)["cards"]

def test_api_roundtrip():
    c = app.test_client()
    assert c.post("/api/upload", data={}).status_code == 400
    assert c.post("/api/summary", json={"doc_id": "x"}).status_code == 404
