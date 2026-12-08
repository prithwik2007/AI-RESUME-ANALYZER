import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from main import app


def pdf_resume():
    stream = b"BT /F1 12 Tf 20 150 Td (Built a dashboard) Tj ET"
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] "
        b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length %d >>\nstream\n%s\nendstream" % (len(stream), stream),
    ]
    pdf = bytearray(b"%PDF-1.4\n")
    offsets = []
    for number, obj in enumerate(objects, 1):
        offsets.append(len(pdf))
        pdf.extend(b"%d 0 obj\n%s\nendobj\n" % (number, obj))
    xref = len(pdf)
    pdf.extend(b"xref\n0 6\n0000000000 65535 f \n")
    for offset in offsets:
        pdf.extend(b"%010d 00000 n \n" % offset)
    pdf.extend(b"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % xref)
    return bytes(pdf)


class PdfUploadTests(unittest.TestCase):
    def test_pdf_text_reaches_analysis(self):
        with TestClient(app) as client, patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}):
            with patch("gemini_service.genai.Client") as provider:
                response = provider.return_value.__enter__.return_value.models.generate_content
                response.return_value.text = (
                    '{"analysis":{"score":72,"strengths":["Shows project experience"],'
                    '"improvements":[],"suggested_skills":[],"ats_suggestions":[],'
                    '"project_suggestions":[]},"interview_questions":{"technical":[],'
                    '"behavioral":[],"project_based":[],"scenario_based":[]}}'
                )
                result = client.post("/api/analyze", files={"file": ("resume.pdf", pdf_resume())})

        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json()["analysis"]["score"], 72)
        self.assertEqual(response.call_args.kwargs["contents"], "Built a dashboard")


class ScannedPdfTests(unittest.TestCase):
    def test_scanned_pdf_reaches_gemini_and_unreadable_scan_is_rejected(self):
        from io import BytesIO

        from PIL import Image

        buffer = BytesIO()
        Image.new("RGB", (100, 100), "white").save(buffer, format="PDF")
        scanned_pdf = buffer.getvalue()

        with TestClient(app) as client, patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}):
            with patch("gemini_service.genai.Client") as provider:
                generate = provider.return_value.__enter__.return_value.models.generate_content
                generate.return_value.text = '{"report":null}'
                response = client.post("/api/analyze", files={"file": ("scan.pdf", scanned_pdf)})

        self.assertEqual(response.status_code, 422)
        self.assertIn("clearer scan", response.json()["detail"])
        self.assertEqual(generate.call_args.kwargs["contents"].inline_data.data, scanned_pdf)
        self.assertEqual(generate.call_args.kwargs["contents"].inline_data.mime_type, "application/pdf")
