"""PDF and job-description text extraction services."""

import fitz
from fastapi import HTTPException, UploadFile

from app.core.config import MAX_UPLOAD_BYTES


def extract_pdf_text(pdf_bytes: bytes) -> str:
    """Extract selectable text from PDF bytes."""
    try:
        with fitz.open(stream=pdf_bytes, filetype="pdf") as document:
            text = "\n".join(page.get_text() for page in document)
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to read the PDF. Please upload a valid PDF."
        )

    if not text.strip():
        raise HTTPException(
            status_code=400,
            detail=(
                "No selectable text was found in the PDF. "
                "Scanned PDFs may require OCR."
            )
        )

    return text


async def read_job_description_file(jd_file: UploadFile) -> str:
    """Read a PDF or UTF-8 TXT job-description file."""
    filename = (jd_file.filename or "").lower()

    if not filename.endswith((".pdf", ".txt")):
        raise HTTPException(
            status_code=400,
            detail="Job description must be a PDF or TXT file."
        )

    file_bytes = await jd_file.read()

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="The job description file is empty."
        )

    if len(file_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=400,
            detail=(
                "Job description file must be smaller than "
                f"{MAX_UPLOAD_BYTES / (1024 * 1024):g} MB."
            )
        )

    if filename.endswith(".pdf"):
        if not file_bytes.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="The uploaded job description is not a valid PDF."
            )
        text = extract_pdf_text(file_bytes)
    else:
        try:
            text = file_bytes.decode("utf-8-sig")
        except UnicodeDecodeError:
            raise HTTPException(
                status_code=400,
                detail="Could not read TXT file. Please use UTF-8 text."
            )

    if not text.strip():
        raise HTTPException(
            status_code=400,
            detail="No text was found in the job description file."
        )

    return text.strip()
