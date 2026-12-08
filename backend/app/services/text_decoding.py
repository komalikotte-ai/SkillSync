"""Text decoding helpers for uploaded job-description files."""

from fastapi import HTTPException


def decode_job_description_text(file_bytes: bytes) -> str:
    """Decode UTF-8 text and UTF-16 text files identified by their BOM."""
    encoding = (
        "utf-16"
        if file_bytes.startswith((b"\xff\xfe", b"\xfe\xff"))
        else "utf-8-sig"
    )
    try:
        return file_bytes.decode(encoding)
    except UnicodeDecodeError as exc:
        raise HTTPException(
            status_code=400,
            detail=(
                "Could not read TXT file. Please use UTF-8 or UTF-16 text."
            )
        ) from exc
