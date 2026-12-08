import unittest
from io import BytesIO

from docx import Document

from app.services.text_extraction import extract_docx_text


class DocxHeaderFooterExtractionTests(unittest.TestCase):
    def test_extracts_header_and_footer_text(self):
        document = Document()
        document.add_paragraph("Main resume content")
        document.sections[0].header.paragraphs[0].text = "Candidate contact header"
        document.sections[0].footer.paragraphs[0].text = "Portfolio footer"
        output = BytesIO()
        document.save(output)

        result = extract_docx_text(output.getvalue())
        self.assertIn("Main resume content", result)
        self.assertIn("Candidate contact header", result)
        self.assertIn("Portfolio footer", result)

    def test_extracts_table_content_from_docx(self):
        document = Document()
        table = document.add_table(rows=1, cols=2)
        table.cell(0, 0).text = "Python"
        table.cell(0, 1).text = "FastAPI"
        output = BytesIO()
        document.save(output)

        result = extract_docx_text(output.getvalue())
        self.assertIn("Python | FastAPI", result)


if __name__ == "__main__":
    unittest.main()
