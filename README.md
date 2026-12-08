# SkillSync — AI Resume & Job Matcher

SkillSync compares a resume with a job description and helps candidates inspect relevant skills, skill gaps, and possible improvements. It is a decision-support tool: the match score is not a probability of getting hired.

## Current capabilities
- Upload a resume as PDF or DOCX.
- Provide a job description as pasted text or an uploaded PDF/TXT file.
- Extract selectable PDF text and DOCX body, table, header, and footer content.
- Compare resume and job-description meaning with Sentence Transformers.
- Identify matched and missing skills using a categorized skill dictionary.
- Calculate a transparent score from semantic similarity and detected skill coverage.
- Extract likely work-history entries and generate improvement suggestions.
- Apply upload, document-page, DOCX archive-expansion, and text-length limits.

Scanned PDFs without selectable text are rejected with a message explaining that OCR may be required. OCR is not currently included.

## Technology stack
**Frontend:** React, Vite, JavaScript, CSS, Lucide React, Node's built-in test runner.
**Backend:** Python, FastAPI, Sentence Transformers, PyMuPDF, python-docx, Pydantic.

## Project structure
```text
SkillSync/
├── backend/
│   ├── app/
│   │   ├── api/routes/       # Analysis and system endpoints
│   │   ├── core/             # App factory, configuration, request IDs
│   │   ├── schemas/          # Request and response models
│   │   └── services/         # Extraction, matching, scoring, and caching
│   ├── tests/
│   ├── main.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   └── package.json
└── README.md
```

## Run locally
### 1. Clone the repository
```bash
git clone https://github.com/komalikotte-ai/SkillSync.git
cd SkillSync
```

### 2. Start the backend
Windows PowerShell:
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn main:app --reload
```
The API is available at http://127.0.0.1:8000; interactive API documentation is at http://127.0.0.1:8000/docs.

### 3. Start the frontend
Open a second terminal:
```powershell
cd frontend
npm install
npm run dev
```
Open the local URL printed by Vite.

## Configuration
Copy backend/.env.example to backend/.env and adjust values when needed. Important backend settings include:

| Variable | Default | Purpose |
|---|---:|---|
| SKILLSYNC_MODEL_NAME | all-MiniLM-L6-v2 | Sentence Transformer model |
| SKILLSYNC_ALLOWED_ORIGINS | local Vite origins | Comma-separated CORS allowlist |
| SKILLSYNC_MAX_UPLOAD_BYTES | 5242880 | Maximum uploaded file size |
| SKILLSYNC_MAX_RESUME_CHARACTERS | 50000 | Maximum resume text analyzed |
| SKILLSYNC_MAX_JOB_DESCRIPTION_CHARACTERS | 30000 | Maximum job-description text |
| SKILLSYNC_MAX_PDF_PAGES | 100 | Maximum PDF page count |
| SKILLSYNC_MAX_DOCX_UNCOMPRESSED_BYTES | 20971520 | Maximum expanded DOCX archive size |
| SKILLSYNC_ANALYSIS_CACHE_TTL_SECONDS | 300 | In-memory analysis cache lifetime; 0 disables caching |

The frontend reads VITE_API_URL at build time. Copy frontend/.env.example to frontend/.env.local and set the backend base URL if it differs from the local default. Never put secrets in VITE_* variables because they are exposed in the browser bundle.

## Tests and checks
Backend:
```powershell
cd backend
python -m unittest discover -s tests -v
```
Frontend:
```powershell
cd frontend
npm test
npm run lint
npm run build
```
GitHub Actions runs backend unit tests and frontend tests, lint, and production build for pull requests and pushes to main and develop.

## How the score works
The default score combines semantic similarity (60%) and detected required-skill coverage (40%). If no required skills are detected in the job description, the score falls back to semantic similarity. Skill detection is dictionary-based, so it can miss synonyms or context; review the extracted skills rather than treating them as a complete assessment.

## Disclaimer
SkillSync is a career-support tool. Its output is informational, can contain extraction or matching errors, and should not be treated as a guarantee of interview selection or employment.
