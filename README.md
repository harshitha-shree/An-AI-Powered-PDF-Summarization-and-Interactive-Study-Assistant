# AI-Powered PDF Summarization & Interactive Study Assistant

An AI-powered web application that converts PDF documents into easy-to-understand study materials. Users can upload lecture notes, research papers, textbooks, and other text-based PDFs to generate summaries, ask questions, take quizzes, and practice using interactive flashcards.

The application supports two modes: **Offline Mode**, which works without an API key, and **LLM Mode**, which uses Claude AI to generate more detailed and natural responses.

---

## Features

### 1. PDF Upload and Analysis
- Upload text-based PDF documents.
- Extract text and identify page numbers.
- Display document details, including page count and word count.
- Automatically extract important keywords.

### 2. Smart Summarization
- Generate summaries in three different lengths:
  - Short Summary
  - Medium Summary
  - Long Summary
- Include relevant page references.
- Understand important concepts from lengthy documents.

### 3. Interactive PDF Chat
- Ask questions based on the uploaded PDF.
- Receive answers using document content.
- Display page references for answers.
- Retrieve relevant information without manually searching through the PDF.

### 4. Automatic Quiz Generation
- Generate questions from uploaded documents.
- Support multiple-choice questions in LLM mode.
- Provide instant feedback.
- Display correct answers and explanations.
- Maintain a running quiz score.

### 5. Interactive Flashcards
- Automatically generate flashcards from PDF content.
- Display questions on the front and answers on the back.
- Flip cards to reveal answers.
- Help students revise important concepts.

---

## Application Modes

The application supports two operating modes.

### Offline Mode (Default)

- Works without an internet connection or API key.
- Uses TF-IDF keyword scoring for extractive summarization.
- Uses retrieval-based techniques for answering questions.
- Generates fill-in-the-blank quizzes.
- Provides basic flashcards using extracted document content.

### LLM Mode

- Uses Claude AI through the Anthropic API.
- Generates more natural and detailed summaries.
- Provides contextual answers to user questions.
- Creates well-structured multiple-choice quizzes.
- Generates meaningful question-and-answer flashcards.

**Automatic Fallback:** If an API request fails, the application automatically switches to offline processing.

The application header displays the currently active mode.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| pypdf | PDF text extraction |
| Anthropic SDK | Claude AI integration |
| HTML5 | Frontend structure |
| CSS3 | Application styling |
| JavaScript | Frontend interactions |
| TF-IDF | Keyword extraction and summarization |
| pytest | Application testing |

---

## Project Structure

```text
study-assistant/
│
├── app.py
│   └── Flask application and API routes
│
├── study_engine.py
│   └── PDF extraction, summarization,
│       question answering, quiz and flashcards
│
├── templates/
│   └── index.html
│       └── Main application interface
│
├── static/
│   ├── app.js
│   │   └── Frontend functionality
│   │
│   └── style.css
│       └── Application styling and dark mode
│
├── tests/
│   └── test_engine.py
│       └── Automated test cases
│
├── requirements.txt
│   └── Project dependencies
│
├── .env.example
│   └── Environment variable template
│
└── README.md
    └── Project documentation
```

---

## Getting Started

Follow these instructions to run the project on your local machine.

### 1. Prerequisites

Install the following:

- Python 3.9 or above
- pip package manager
- Code editor (VS Code recommended)

### 2. Clone or Download the Project

Open your terminal and navigate to the project directory.

```bash
cd study-assistant
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the virtual environment.

**Windows:**
```bash
.venv\Scripts\activate
```

**Linux / macOS:**
```bash
source .venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Claude AI (Optional)

To enable LLM mode, create a `.env` file using the example configuration.

**Windows:**
```bash
copy .env.example .env
```

Add your Anthropic API key:

```env
ANTHROPIC_API_KEY=your_key_here
CLAUDE_MODEL=claude-sonnet-5-5
```

If you do not configure an API key, the application runs in Offline Mode.

### 6. Run the Application

```bash
python app.py
```

Open your browser and visit:

http://127.0.0.1:5000

The application is now ready to use.

---

##  How to Use

1. **Upload PDF:** Select a text-based PDF document and click Analyze.
2. **Generate Summary:** Open the Summary tab and select Short, Medium, or Long.
3. **Ask Questions:** Navigate to the Ask Questions tab and enter your questions.
4. **Take a Quiz:** Generate questions and select the correct answers to receive instant feedback.
5. **Practice Flashcards:** Generate flashcards and click on each card to reveal the answer.

---

## API Documentation

The application provides REST API endpoints that return JSON responses.

| HTTP Method | Endpoint | Description |
|---|---|---|
| POST | `/api/upload` | Upload and analyze a PDF |
| POST | `/api/summary` | Generate a document summary |
| POST | `/api/ask` | Ask questions about the PDF |
| POST | `/api/quiz` | Generate quiz questions |
| POST | `/api/flashcards` | Generate flashcards |

### API Request Examples

**1. Upload PDF**

```bash
curl -F "file=@notes.pdf" http://127.0.0.1:5000/api/upload
```

**2. Generate Summary**

```bash
curl -X POST http://127.0.0.1:5000/api/summary \
-H "Content-Type: application/json" \
-d '{"doc_id":"YOUR_DOCUMENT_ID","length":"short"}'
```

**3. Ask Questions**

```json
{
  "doc_id": "YOUR_DOCUMENT_ID",
  "question": "What are the main concepts discussed?"
}
```

**4. Generate Quiz**

```json
{
  "doc_id": "YOUR_DOCUMENT_ID",
  "n": 10
}
```

**5. Generate Flashcards**

```json
{
  "doc_id": "YOUR_DOCUMENT_ID",
  "n": 10
}
```

---

##  Testing

The project includes automated tests using pytest.

Run the following command:

```bash
pytest -q
```

This executes the test cases available in the `tests/` directory.

---

## Configuration

| Environment Variable | Default Value | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | Empty | Enables Claude AI integration |
| `CLAUDE_MODEL` | `claude-sonnet-5-5` | Specifies the Claude model |
| `PORT` | `5000` | Application server port |

To run the application on another port:

```bash
PORT=5001 python app.py
```

---

## ⚠️ Limitations

- **Scanned PDFs:** Image-only PDFs are not supported directly. OCR processing is required before uploading.
- **Temporary Storage:** Uploaded documents are stored in memory and are removed when the server restarts.
- **File Size:** The maximum supported upload size is 25 MB.
- **LLM Processing:** Only the first approximately 60,000 characters are sent for LLM processing.
- **Offline Quality:** Offline summaries and quizzes may be less detailed than AI-generated results.
- **Development Server:** The application uses Flask's development server and is not configured for production deployment.

---

## 🔮 Future Enhancements

- Add OCR support for scanned PDF documents.
- Implement permanent document storage using SQLite.
- Support multiple PDF uploads and document libraries.
- Improve question answering using embedding-based retrieval.
- Allow users to download summaries in PDF and Markdown formats.
- Export flashcards to Anki.
- Add streaming responses for interactive PDF chat.
- Introduce user authentication and personalized study history.

---

## 🎯 Project Objective

The main objective of this project is to simplify the learning process by transforming lengthy PDF documents into interactive and easy-to-understand study materials.

It helps students save time, understand complex topics, revise important concepts, and prepare for examinations through AI-powered learning tools.

---

## 📜 License

This project is licensed under the **MIT License**. You are free to use, modify, and distribute the project according to the license terms.

---

**Developed as an AI-powered learning assistant to make studying smarter, easier, and more interactive.**
