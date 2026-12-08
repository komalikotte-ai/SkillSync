"""PDF and job-description text extraction services."""

import re
import unicodedata

import pymupdf
from fastapi import HTTPException, UploadFile

from app.core.config import MAX_UPLOAD_BYTES


def _normalize_extracted_text(text: str) -> str:
    """Clean common whitespace and Unicode artifacts in extracted PDF text."""
    text = unicodedata.normalize("NFKC", text)

    text = (
        text
        .replace("\x00", "")
        .replace("\u00ad", "")
        .replace("\u200b", "")
        .replace("\ufeff", "")
    )

    normalized_lines = []

    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        line = line.replace("\t", " ")
        line = re.sub(r" +", " ", line).strip()
        normalized_lines.append(line)

    # Keep paragraph separation, but remove excessive blank lines.
    text = "\n".join(normalized_lines)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def extract_pdf_text(pdf_bytes: bytes) -> str:
    """Extract readable, ordered and normalized text from PDF bytes."""
    try:
        with pymupdf.open(stream=pdf_bytes, filetype="pdf") as document:
            if document.needs_pass:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        "This PDF is password-protected. "
                        "Please upload an unlocked PDF."
                    )
                )

            if document.page_count == 0:
                raise HTTPException(
                    status_code=400,
                    detail="The PDF does not contain any pages."
                )

            page_text = []

            for page in document:
                # Sorting improves reading order when PDF text objects
                # were stored in a different order from their page layout.
                extracted = page.get_text("text", sort=True)

                if extracted.strip():
                    page_text.append(extracted)

    except HTTPException:
        raise
    except (
        pymupdf.FileDataError,
        pymupdf.EmptyFileError,
        RuntimeError,
        ValueError,
    ) as exc:
        raise HTTPException(
            status_code=400,
            detail="Unable to read the PDF. Please upload a valid PDF."
        ) from exc

    text = _normalize_extracted_text("\n\n".join(page_text))

    if not text:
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
        except UnicodeDecodeError as exc:
            raise HTTPException(
                status_code=400,
                detail="Could not read TXT file. Please use UTF-8 text."
            ) from exc

    if not text.strip():
        raise HTTPException(
            status_code=400,
            detail="No text was found in the job description file."
        )

    return text.strip()
