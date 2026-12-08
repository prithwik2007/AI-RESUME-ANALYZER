# AI Resume Analyzer

Upload a PDF (including scans) or DOCX resume to get an estimated resume score, strengths, practical edits, skills to consider, ATS recommendations, and interview questions grounded in your experience.

## Local setup

Use Python 3.12 and Node.js 24. After cloning, run these commands from the Git repository root in PowerShell.

```powershell
cd AI-RESUME-ANALYZER-master/backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set your [Gemini API key](https://aistudio.google.com/apikey) in `backend/.env` as `GEMINI_API_KEY`. You can set `GEMINI_MODEL` there to a Gemini model that supports structured output and is available to your account. Start the API from `backend`.

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

In a second terminal at the repository root, start the frontend.

```powershell
cd AI-RESUME-ANALYZER-master/frontend
npm.cmd ci
npm.cmd run dev
```

Open http://localhost:5173. Vite proxies API requests to FastAPI on port 8000. On macOS or Linux, use `.venv/bin/python`, `cp`, and `npm` in the corresponding commands.

## Production build

Run `npm ci` and `npm run build` in `frontend`. Start `python -m uvicorn main:app` from `backend` using the configured virtual environment. FastAPI serves the built site at http://127.0.0.1:8000 and the interactive API docs at http://127.0.0.1:8000/docs.

Send a multipart request with a `file` field to `POST /api/analyze`. The response contains `analysis` and `interview_questions` objects. `GET /api/health` checks whether the server is running.

Files are limited to 10 MB and 40,000 extracted characters. The app does not keep an upload history. It sends extracted text to Google Gemini for analysis. If no selectable text is found in a PDF, it sends the PDF itself so Gemini can read the scan. For image-only DOCX files, export the pages as a PDF before uploading. The score estimates clarity, evidence of impact, and ATS readability.

## Checks

- From `backend`, run `python -m unittest -v` with the virtual environment. Tests use synthetic resumes and mock Gemini.
- From `frontend`, run `npm run lint` and `npm run build`.

## Authors

Rithwik and Rahul
