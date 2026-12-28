import io
import unittest
from reportlab.pdfgen import canvas

from demo_utils import extract_skills, extract_pdf_text, review, MAX_PDF_BYTES

class ResumeReviewTest(unittest.TestCase):
    def test_exact_skills(self):
        self.assertEqual(extract_skills("JavaScript, GitHub, MySQL, C++, Node.js"), ["c++", "github", "javascript", "mysql", "nodejs"])
    def test_overlap(self):
        result = review("Python SQL Git", "Python Docker SQL")
        self.assertEqual(result["matched"], ["python", "sql"])
        self.assertEqual(result["missing"], ["docker"])
        self.assertEqual(result["skill_coverage"], 66.7)
        self.assertTrue(0 <= result["text_similarity"] <= 100)
    def test_no_known_job_skills(self):
        self.assertIsNone(review("Python", "Customer service")["skill_coverage"])
    def test_empty(self):
        with self.assertRaises(ValueError):
            review("", "Python")
    def test_pdf(self):
        buffer = io.BytesIO()
        pdf = canvas.Canvas(buffer)
        pdf.drawString(30, 700, "Sample resume: Python and SQL.")
        pdf.save()
        self.assertIn("Python and SQL", extract_pdf_text(buffer.getvalue()))
    def test_pdf_limits(self):
        with self.assertRaises(ValueError):
            extract_pdf_text(b"0" * (MAX_PDF_BYTES + 1))
        with self.assertRaises(ValueError):
            extract_pdf_text(b"not a pdf")

if __name__ == "__main__":
    unittest.main()
