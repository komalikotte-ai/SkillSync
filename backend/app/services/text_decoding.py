"""Text decoding helpers for uploaded job-description files."""

from fastapi import HTTPException


def decode_job_description_text(file_bytes: bytes) -> str:
    """Decode supported text encodings and reject binary-like content."""
    if file_bytes.startswith((b"\xff\xfe\x00\x00", b"\x00\x00\xfe\xff")):
        encoding = "utf-32"
    elif file_bytes.startswith((b"\xff\xfe", b"\xfe\xff")):
        encoding = "utf-16"
    else:
        encoding = "utf-8-sig"

    try:
        decoded = file_bytes.decode(encoding)
    except UnicodeDecodeError as exc:
        # Older Windows editors commonly save text as Windows-1252 without
        # adding a byte-order mark. Preserve those Western European names.
        if encoding == "utf-8-sig":
            decoded = file_bytes.decode("cp1252")
        else:
            raise HTTPException(
                status_code=400,
                detail="Could not read TXT file. Please use UTF-8, UTF-16, or UTF-32 text.",
            ) from exc

    control_count = sum(
        1 for char in decoded
        if ord(char) < 32 and char not in "\t\n\r\f"
    )
    if decoded and control_count / len(decoded) > 0.01:
        raise HTTPException(
            status_code=400,
            detail="Could not read TXT file. Please upload a valid text document.",
        )
    return decoded
