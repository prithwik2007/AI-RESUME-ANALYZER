from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles

from gemini_service import (
    AnalysisFailed,
    AnalysisUnavailable,
    ResumeReport,
    UnreadableResume,
    analyze_resume,
)
from resume_parser import extract_text_from_docx, extract_text_from_pdf

MAX_FILE_BYTES = 10 * 1024 * 1024
MAX_RESUME_CHARS = 40_000
PARSERS = {".pdf": extract_text_from_pdf, ".docx": extract_text_from_docx}

app = FastAPI(title="Resume Analyzer")


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/analyze", response_model=ResumeReport, include_in_schema=False)
@app.post("/api/analyze", response_model=ResumeReport)
def analyze(file: UploadFile = File(...)):
    extension = Path(file.filename or "").suffix.lower()
    parser = PARSERS.get(extension)
    if parser is None:
        raise HTTPException(415, "Upload a PDF or DOCX resume.")

    if file.size is not None and file.size > MAX_FILE_BYTES:
        raise HTTPException(413, "The resume exceeds the 10 MB upload limit.")
    contents = file.file.read(MAX_FILE_BYTES + 1)
    if len(contents) > MAX_FILE_BYTES:
        raise HTTPException(413, "The resume exceeds the 10 MB upload limit.")
    try:
        resume_text = parser(contents)
    except Exception as exc:
        raise HTTPException(422, "The document could not be opened. Check that it is valid and unlocked.") from exc
    if not resume_text and extension != ".pdf":
        raise HTTPException(422, "No readable text was found in the DOCX. Export scanned pages as a PDF and try again.")
    if len(resume_text) > MAX_RESUME_CHARS:
        raise HTTPException(422, "The document is too long. Upload a shorter resume.")

    try:
        return analyze_resume(resume_text or contents)
    except UnreadableResume as exc:
        raise HTTPException(422, "No readable resume text was found in the PDF. Try a clearer scan.") from exc
    except AnalysisUnavailable as exc:
        raise HTTPException(503, str(exc)) from exc
    except AnalysisFailed as exc:
        raise HTTPException(502, str(exc)) from exc


frontend = Path(__file__).resolve().parent.parent / "frontend" / "dist"
if frontend.is_dir():
    app.mount("/", StaticFiles(directory=frontend, html=True), name="frontend")
else:
    app.add_api_route("/", health, include_in_schema=False)
