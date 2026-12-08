"""Regression tests for visible hyperlink text in DOCX resumes."""

import unittest
from io import BytesIO
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from app.services.text_extraction import extract_docx_text


class DOCXHyperlinkExtractionTests(unittest.TestCase):
    def test_extracts_visible_hyperlink_text(self):
        document = Document()
        paragraph = document.add_paragraph("Portfolio: ")
        relationship_id = paragraph.part.relate_to(
            "https://example.com/portfolio", RT.HYPERLINK, is_external=True
        )
        hyperlink = OxmlElement("w:hyperlink")
        hyperlink.set(qn("r:id"), relationship_id)
        run = OxmlElement("w:r")
        text = OxmlElement("w:t")
        text.text = "Project Portfolio"
        run.append(text)
        hyperlink.append(run)
        paragraph._p.append(hyperlink)
        buffer = BytesIO()
        document.save(buffer)
        extracted = extract_docx_text(buffer.getvalue())
        self.assertIn("Portfolio:", extracted)
        self.assertIn("Project Portfolio", extracted)


if __name__ == "__main__":
    unittest.main()
