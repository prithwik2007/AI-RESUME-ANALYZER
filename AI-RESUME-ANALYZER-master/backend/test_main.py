import unittest
from io import BytesIO
from unittest.mock import patch

from docx import Document
from fastapi.testclient import TestClient

from gemini_service import AnalysisFailed, ResumeReport
from main import app


def docx_resume(text):
    document = Document()
    document.add_paragraph(text)
    if text:
        document.add_table(rows=1, cols=1).cell(0, 0).text = "Python"
    contents = BytesIO()
    document.save(contents)
    return contents.getvalue()


class AnalyzeTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def upload(self, name, contents):
        return self.client.post("/api/analyze", files={"file": (name, contents)})

    def test_docx_returns_feedback_and_interview_questions(self):
        report = ResumeReport.model_validate({
            "analysis": {
                "score": 80,
                "strengths": ["Shows project experience"],
                "improvements": [],
                "suggested_skills": [],
                "ats_suggestions": [],
                "project_suggestions": [],
            },
            "interview_questions": {
                "technical": ["How did you test the service?"],
                "behavioral": [],
                "project_based": [],
                "scenario_based": [],
            },
        })
        with patch("main.analyze_resume", return_value=report) as analyze:
            response = self.upload("Resume.DOCX", docx_resume("Built an API"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), report.model_dump())
        analyze.assert_called_once_with("Built an API\nPython")

    def test_invalid_uploads(self):
        cases = [
            ("resume.txt", b"resume", 415),
            ("resume.pdf", b"invalid PDF", 422),
            ("resume.docx", docx_resume(""), 422),
            ("resume.pdf", b"x" * (10 * 1024 * 1024 + 1), 413),
        ]
        with patch("main.analyze_resume") as analyze:
            for name, contents, status in cases:
                with self.subTest(name=name, status=status):
                    self.assertEqual(self.upload(name, contents).status_code, status)
            analyze.assert_not_called()

    def test_missing_key_returns_service_unavailable(self):
        with patch.dict("os.environ", {"GEMINI_API_KEY": ""}):
            self.assertEqual(self.upload("resume.docx", docx_resume("Built an API")).status_code, 503)

    def test_provider_failure_returns_bad_gateway(self):
        with patch("main.analyze_resume", side_effect=AnalysisFailed("Try again.")):
            response = self.upload("resume.docx", docx_resume("Built an API"))
        self.assertEqual(response.status_code, 502)
        self.assertEqual(response.json(), {"detail": "Try again."})
