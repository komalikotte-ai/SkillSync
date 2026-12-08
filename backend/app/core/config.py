
"""Central configuration for the SkillSync backend."""

import os

APP_NAME = os.getenv(
    "SKILLSYNC_APP_NAME",
    "SkillSync AI Resume Matcher"
)

APP_DESCRIPTION = os.getenv(
    "SKILLSYNC_APP_DESCRIPTION",
    "AI-powered resume and job description matching"
)

APP_VERSION = os.getenv("SKILLSYNC_APP_VERSION", "2.0.0")

SEMANTIC_SIMILARITY_WEIGHT = int(
    os.getenv("SKILLSYNC_SEMANTIC_SIMILARITY_WEIGHT", "60")
)
if not 0 <= SEMANTIC_SIMILARITY_WEIGHT <= 100:
    raise ValueError(
        "SKILLSYNC_SEMANTIC_SIMILARITY_WEIGHT must be between 0 and 100"
    )

MODEL_NAME = os.getenv(
    "SKILLSYNC_MODEL_NAME",
    "all-MiniLM-L6-v2"
)

DEFAULT_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:5174",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:5174",
]

ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "SKILLSYNC_ALLOWED_ORIGINS",
        ",".join(DEFAULT_ALLOWED_ORIGINS)
    ).split(",")
    if origin.strip()
]

MAX_UPLOAD_BYTES = int(
    os.getenv("SKILLSYNC_MAX_UPLOAD_BYTES", str(5 * 1024 * 1024))
)

MAX_RESUME_CHARACTERS = int(
    os.getenv("SKILLSYNC_MAX_RESUME_CHARACTERS", "50000")
)

MAX_JOB_DESCRIPTION_CHARACTERS = int(
    os.getenv("SKILLSYNC_MAX_JOB_DESCRIPTION_CHARACTERS", "30000")
)

ANALYSIS_CACHE_TTL_SECONDS = max(
    0,
    int(os.getenv("SKILLSYNC_ANALYSIS_CACHE_TTL_SECONDS", "300"))
)

ANALYSIS_CACHE_MAX_ENTRIES = max(
    1,
    int(os.getenv("SKILLSYNC_ANALYSIS_CACHE_MAX_ENTRIES", "128"))
)

MAX_PDF_PAGES = max(
    1,
    int(os.getenv("SKILLSYNC_MAX_PDF_PAGES", "100"))
)

MAX_DOCX_UNCOMPRESSED_BYTES = max(
    1,
    int(os.getenv("SKILLSYNC_MAX_DOCX_UNCOMPRESSED_BYTES", str(20 * 1024 * 1024)))
)

# Fail fast for invalid deployment settings instead of accepting limits that
# make document processing impossible or unintentionally disable protections.
for setting_name, setting_value in {
    "SKILLSYNC_MAX_UPLOAD_BYTES": MAX_UPLOAD_BYTES,
    "SKILLSYNC_MAX_RESUME_CHARACTERS": MAX_RESUME_CHARACTERS,
    "SKILLSYNC_MAX_JOB_DESCRIPTION_CHARACTERS": MAX_JOB_DESCRIPTION_CHARACTERS,
    "SKILLSYNC_MAX_PDF_PAGES": MAX_PDF_PAGES,
    "SKILLSYNC_MAX_DOCX_UNCOMPRESSED_BYTES": MAX_DOCX_UNCOMPRESSED_BYTES,
}.items():
    if setting_value < 1:
        raise ValueError(f"{setting_name} must be greater than zero")
