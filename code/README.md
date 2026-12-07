# MedExplain AI

AI-powered medical report interpretation system.

## Prerequisites
- Python 3.10+
- Node.js 18+
- A Google Gemini API key ([get one here](https://aistudio.google.com/app/apikey))

---

## Quick Start

### 1. Clone & Setup

```bash
cd d:/edu/finalyr/naveen
```

### 2. Backend Setup

```powershell
cd backend

# Create & activate virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Add your API key
# Open backend/.env and replace: GEMINI_API_KEY=your_gemini_api_key_here

# Start the backend server
uvicorn main:app --reload --port 8000
```

Backend runs at: **http://localhost:8000**
API docs at: **http://localhost:8000/docs**

### 3. Frontend Setup

```powershell
cd frontend
npm install
npm run dev
```

Frontend runs at: **http://localhost:5173**

---

## Project Structure

```
naveen/
├── backend/
│   ├── agents/
│   │   ├── parser_agent.py        # PDF text extraction (PyMuPDF)
│   │   ├── ocr_agent.py           # OCR for images/scanned PDFs (EasyOCR)
│   │   ├── medical_entity_agent.py # Entity detection + prompt enrichment
│   │   ├── simplification_agent.py # Text cleaning + normalisation
│   │   ├── safety_agent.py        # Anti-hallucination validation
│   │   └── response_agent.py      # Pipeline orchestrator
│   ├── services/
│   │   ├── gemini_service.py      # Gemini 2.5 Flash API client
│   │   └── file_service.py        # File validation + temp storage
│   ├── prompts/
│   │   └── medical_prompt.py      # System prompt for Gemini
│   ├── routes/
│   │   ├── health.py              # GET /api/health
│   │   ├── upload.py              # POST /api/upload
│   │   └── analyze.py             # POST /api/analyze
│   ├── utils/
│   │   ├── file_utils.py          # MIME/size validation helpers
│   │   └── json_utils.py          # JSON extraction from AI responses
│   ├── .env                       # ← Add your GEMINI_API_KEY here
│   ├── main.py                    # FastAPI entry point
│   └── requirements.txt
│
└── frontend/
    └── src/
        ├── context/
        │   └── ReportContext.jsx  # Global state
        ├── hooks/
        │   ├── useFileUpload.js   # Upload + drag-drop logic
        │   └── useAnalysis.js     # AI analysis workflow
        ├── services/
        │   └── api.js             # Axios client
        ├── components/            # All reusable UI components
        ├── pages/
        │   ├── LandingPage.jsx
        │   ├── UploadPage.jsx
        │   └── ResultsPage.jsx
        ├── App.jsx
        └── main.jsx
```

---

## Supported File Types

| Type | Extension | Notes |
|------|-----------|-------|
| PDF  | `.pdf`    | Native text extraction; falls back to OCR if scanned |
| JPEG | `.jpg`, `.jpeg` | OCR via EasyOCR |
| PNG  | `.png`    | OCR via EasyOCR |

Max file size: **20MB**

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET    | `/api/health`  | Health check |
| POST   | `/api/upload`  | Upload medical report |
| POST   | `/api/analyze` | Run AI analysis on uploaded file |

Interactive API docs: http://localhost:8000/docs

---

## Notes

- **EasyOCR** downloads its language model (~100MB) on first use.
- Temp files are automatically deleted after analysis.
- The AI never diagnoses — it only explains what's in the report.
