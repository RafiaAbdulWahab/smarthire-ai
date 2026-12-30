# SmartHire AI — Agentic Recruitment & Governance Pipeline

SmartHire AI is a multimodal AI recruitment MVP built with a **Maker-Checker** and **Human-in-the-Loop (HITL)** governance architecture. It screens resumes (PDF & Images) against a target Job Description, stores candidate evaluations in a SQLite System of Record, drafts tailored interview or rejection emails, and waits for explicit human approval before dispatching simulated notification actions.

## Key Features

- **Multimodal Resume Processing:** Extracts text from PDFs (`PyMuPDF`) and processes image resumes via Base64/binary parts (`PNG`, `JPG`, `JPEG`).
- **Cross-Family Model Fallback (Resilience):** Automatically falls back across multiple Google GenAI models (`gemma-4-31b-it` → `gemma-4-26b-a4b-it` → `gemini-3.8-flash` → `gemini-4-hydrogen`) to handle `503` high-demand spikes without crashing.
- **Human-in-the-Loop Governance:** AI (Maker) generates the score, reasoning, and email draft, saving records as `Pending Approval`. Actions only execute after a recruiter clicks **Approve & Send Email** (`POST /candidates/{id}/approve`).
- **System of Record:** Tracks candidate lifecycle, scores, drafts, and approval status (`Pending Approval` → `Sent`) in SQLite via SQLAlchemy.
- **Simulated Notification Layer (Sandbox):** Notification hooks in `actions.py` are intentionally simulated/console-logged so testing with sample or real resumes never sends accidental emails.
- **Automated Evaluation Loop:** Includes `test_eval.py` to benchmark AI screening accuracy against expected Invite/Reject test cases.

## Tech Stack

- **Backend:** Python, FastAPI, Uvicorn
- **Frontend:** Streamlit, Pandas
- **AI / LLM:** Google GenAI SDK (`google-genai`), Gemma 4 & Gemini Flash/Hydrogen models
- **Database:** SQLite, SQLAlchemy
- **Parsing & Validation:** PyMuPDF (`fitz`), Pydantic

## Project Structure

```text
smarthire-ai/
├── actions.py          # Decoupled notification hooks (simulated sandbox)
├── dashboard.py        # Streamlit UI & Human-in-the-Loop approval panel
├── database.py         # SQLAlchemy Candidate model & SQLite setup
├── main.py             # FastAPI backend, fallback loop & approval endpoints
├── schemas.py          # Pydantic request/response schemas
├── test_eval.py        # Automated evaluation test bench
├── requirements.txt    # Python dependencies
├── .gitignore
└── README.md
```

## Setup & Running Locally

### 1. Clone & Activate Virtual Environment
```bash
git clone <your-repo-url>
cd smarthire-ai

python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Create a `.env` file in the root directory:
```env
GEMINI_API_KEY=your_google_ai_studio_api_key
```

### 4. Start the Application (2 Terminals)

**Terminal 1 — FastAPI Backend:**
```bash
uvicorn main:app --reload
```
API docs available at `http://127.0.0.1:8000/docs`

**Terminal 2 — Streamlit Dashboard:**
```bash
streamlit run dashboard.py
```
Dashboard opens at `http://localhost:8501`

### 5. Run Evaluation Tests (Optional — Terminal 3)
With the FastAPI backend running:
```bash
python test_eval.py
```

## API Endpoints

- `POST /analyze-resume` — Evaluates PDF/Image resume against JD and saves draft as `Pending Approval`
- `GET /candidates` — Retrieves all candidate records
- `POST /candidates/{id}/approve` — Executes human-approved action hook and updates status to `Sent`
- `DELETE /candidates/{id}` — Deletes a candidate record by ID