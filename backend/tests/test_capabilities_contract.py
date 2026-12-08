import unittest

from app.api.routes.system import capabilities
from app.core.config import (
    MAX_UPLOAD_BYTES,
    MAX_RESUME_CHARACTERS,
    MAX_JOB_DESCRIPTION_CHARACTERS,
    MAX_PDF_PAGES,
    MAX_DOCX_UNCOMPRESSED_BYTES,
)


class CapabilitiesContractTests(unittest.TestCase):
    def test_advertises_supported_formats_and_runtime_limits(self):
        result = capabilities()
        self.assertEqual(result["resume_formats"], ["pdf", "docx"])
        self.assertEqual(result["job_description_formats"], ["pdf", "txt"])
        self.assertEqual(result["max_upload_bytes"], MAX_UPLOAD_BYTES)
        self.assertEqual(result["max_resume_characters"], MAX_RESUME_CHARACTERS)
        self.assertEqual(result["max_job_description_characters"], MAX_JOB_DESCRIPTION_CHARACTERS)
        self.assertEqual(result["max_pdf_pages"], MAX_PDF_PAGES)
        self.assertEqual(result["max_docx_uncompressed_bytes"], MAX_DOCX_UNCOMPRESSED_BYTES)

    def test_processing_limits_are_positive(self):
        result = capabilities()
        for field in (
            "max_upload_bytes",
            "max_resume_characters",
            "max_job_description_characters",
            "max_pdf_pages",
            "max_docx_uncompressed_bytes",
        ):
            with self.subTest(field=field):
                self.assertGreater(result[field], 0)


if __name__ == "__main__":
    unittest.main()
