"""PDF, DOCX and job-description text extraction services."""

import re
import unicodedata
from io import BytesIO
from zipfile import BadZipFile, ZipFile

import pymupdf
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
from docx.oxml.text.paragraph import CT_P
from docx.oxml.table import CT_Tbl
from docx.opc.exceptions import PackageNotFoundError
from fastapi import HTTPException, UploadFile

from app.core.config import MAX_UPLOAD_BYTES, MAX_PDF_PAGES, MAX_DOCX_UNCOMPRESSED_BYTES
from app.services.upload_validation import read_upload_limited
from app.services.text_decoding import decode_job_description_text


def normalize_extracted_text(text: str) -> str:
    """Normalize whitespace and common Unicode artifacts."""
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

    text = "\n".join(normalized_lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()



# Keep the existing private name available for internal callers.
_normalize_extracted_text = normalize_extracted_text


def extract_pdf_text(pdf_bytes: bytes) -> str:
    """Extract readable, ordered and normalized text from PDF bytes."""
    try:
        with pymupdf.open(stream=pdf_bytes, filetype="pdf") as document:
            if document.needs_pass:
                raise HTTPException(
                    status_code=400,
                    detail="This PDF is password-protected. Please upload an unlocked PDF."
                )
            if document.page_count == 0:
                raise HTTPException(
                    status_code=400,
                    detail="The PDF does not contain any pages."
                )
            if document.page_count > MAX_PDF_PAGES:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        "PDF exceeds the maximum supported page count of "
                        f"{MAX_PDF_PAGES}. Please upload a shorter document."
                    )
                )

            page_text = []
            for page in document:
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

    text = normalize_extracted_text("\n\n--- PAGE BREAK ---\n\n".join(page_text))
    if not text:
        raise HTTPException(
            status_code=400,
            detail=(
                "No selectable text was found in the PDF. "
                "Scanned PDFs may require OCR."
            )
        )
    return text


def _paragraph_text(paragraph: Paragraph) -> str:
    """Return paragraph text including visible text inside hyperlinks."""
    return "".join(node.text or "" for node in paragraph._p.xpath(".//w:t"))


def _append_container_text(container, extracted_blocks: list[str]) -> None:
    """Append paragraph and table text from a DOCX header or footer."""
    for paragraph in container.paragraphs:
        text = _paragraph_text(paragraph)
        if text.strip():
            extracted_blocks.append(text)

    for table in container.tables:
        for row in table.rows:
            cell_texts = [
                cell.text.strip()
                for cell in row.cells
                if cell.text.strip()
            ]
            if cell_texts:
                extracted_blocks.append(" | ".join(cell_texts))


def extract_docx_text(docx_bytes: bytes) -> str:
    """Extract paragraphs and table content from DOCX bytes."""
    try:
        with ZipFile(BytesIO(docx_bytes)) as package:
            uncompressed_size = sum(
                item.file_size for item in package.infolist()
            )
        if uncompressed_size > MAX_DOCX_UNCOMPRESSED_BYTES:
            raise HTTPException(
                status_code=400,
                detail=(
                    "DOCX archive expands beyond the maximum supported size "
                    f"of {MAX_DOCX_UNCOMPRESSED_BYTES} bytes."
                )
            )

        document = Document(BytesIO(docx_bytes))
        extracted_blocks = []

        for element in document.element.body.iterchildren():
            if isinstance(element, CT_P):
                paragraph = Paragraph(element, document)
                paragraph_text = _paragraph_text(paragraph)
                if paragraph_text.strip():
                    extracted_blocks.append(paragraph_text)
            elif isinstance(element, CT_Tbl):
                table = Table(element, document)
                for row in table.rows:
                    cell_texts = [
                        cell.text.strip()
                        for cell in row.cells
                        if cell.text.strip()
                    ]
                    if cell_texts:
                        extracted_blocks.append(" | ".join(cell_texts))

        # Contact details and other resume content are often placed in headers
        # or footers instead of the main document body. Avoid re-reading
        # inherited parts for sections linked to their predecessor.
        for section in document.sections:
            for part in (section.header, section.footer):
                if not part.is_linked_to_previous:
                    _append_container_text(part, extracted_blocks)

    except (
        BadZipFile,
        PackageNotFoundError,
        KeyError,
        ValueError,
        OSError,
    ) as exc:
        raise HTTPException(
            status_code=400,
            detail="Unable to read the DOCX. Please upload a valid DOCX file."
        ) from exc

    text = _normalize_extracted_text("\n\n".join(extracted_blocks))
    if not text:
        raise HTTPException(
            status_code=400,
            detail="No readable text was found in the DOCX file."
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

    file_bytes = await read_upload_limited(
        jd_file,
        max_bytes=MAX_UPLOAD_BYTES,
        error_detail=(
            "Job description file must be smaller than "
            f"{MAX_UPLOAD_BYTES / (1024 * 1024):g} MB."
        ),
    )
    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="The job description file is empty."
        )

    if filename.endswith(".pdf"):
        if not file_bytes.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="The uploaded job description is not a valid PDF."
            )
        text = extract_pdf_text(file_bytes)
    else:
        text = decode_job_description_text(file_bytes)

    if not text.strip():
        raise HTTPException(
            status_code=400,
            detail="No text was found in the job description file."
        )
    return text.strip()
