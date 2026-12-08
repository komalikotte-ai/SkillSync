"""Upload helpers that enforce limits before buffering entire files."""

from fastapi import HTTPException, UploadFile


async def read_upload_limited(
    upload: UploadFile,
    *,
    max_bytes: int,
    error_detail: str,
) -> bytes:
    """Read at most max_bytes plus one sentinel byte from an upload.

    Reading one extra byte is enough to reject oversized uploads without
    loading an arbitrarily large file into application memory.
    """
    if max_bytes < 1:
        raise ValueError("max_bytes must be greater than zero")

    content = await upload.read(max_bytes + 1)
    if len(content) > max_bytes:
        raise HTTPException(status_code=400, detail=error_detail)
    return content
