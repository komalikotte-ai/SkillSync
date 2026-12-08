"""Text decoding helpers for uploaded job-description files."""

from fastapi import HTTPException


def decode_job_description_text(file_bytes: bytes) -> str:
    """Decode UTF-8 text and UTF-16 text files identified by their BOM."""
    if file_bytes.startswith((b"\xff\xfe\x00\x00", b"\x00\x00\xfe\xff")):
        encoding = "utf-32"
    elif file_bytes.startswith((b"\xff\xfe", b"\xfe\xff")):
        encoding = "utf-16"
    else:
        encoding = "utf-8-sig"
    try:
        return file_bytes.decode(encoding)
    except UnicodeDecodeError as exc:
        raise HTTPException(
            status_code=400,
            detail=(
                "Could not read TXT file. Please use UTF-8, UTF-16, or UTF-32 text."
            )
        ) from exc
