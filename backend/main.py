"""SkillSync FastAPI application entry point."""

from fastapi import UploadFile, File, Form, HTTPException
from sentence_transformers import SentenceTransformer

from app.core.application import create_app
from app.core.config import (
    MODEL_NAME,
    MAX_UPLOAD_BYTES,
    MAX_RESUME_CHARACTERS,
    MAX_JOB_DESCRIPTION_CHARACTERS,
)
from app.services.text_extraction import (
    extract_pdf_text,
    read_job_description_file,
)
from app.services.matching_service import analyze_match


app = create_app()

print("Loading SkillSync AI model...")
model = SentenceTransformer(MODEL_NAME)
print("SkillSync AI model loaded successfully!")


@app.get("/")
def home():
    return {
        "message": "Welcome to SkillSync AI Resume Matcher",
        "status": "running",
        "version": app.version,
        "features": [
            "Resume PDF upload",
            "Job description PDF upload",
            "Job description TXT upload",
            "Job description text entry",
            "AI semantic similarity",
            "Skill match percentage",
            "Skill gap analysis",
            "Personalized improvement suggestions",
            "Transparent score breakdown",
        ]
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "application": "SkillSync",
        "model": MODEL_NAME
    }


@app.post("/analyze")
async def analyze_resume(
    resume: UploadFile = File(...),
    job_description: str = Form(""),
    jd_file: UploadFile | None = File(None)
):
    """Analyze a resume against a job description."""

    # Validate resume file.
    if (
        not resume.filename
        or not resume.filename.lower().endswith(".pdf")
    ):
        raise HTTPException(
            status_code=400,
            detail="Please upload your resume as a PDF file."
        )

    resume_bytes = await resume.read()

    if not resume_bytes:
        raise HTTPException(
            status_code=400,
            detail="The resume file is empty."
        )

    if len(resume_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=400,
            detail=(
                "Resume must be smaller than "
                f"{MAX_UPLOAD_BYTES / (1024 * 1024):g} MB."
            )
        )

    if not resume_bytes.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="The uploaded resume is not a valid PDF."
        )

    resume_text = extract_pdf_text(resume_bytes)
    resume_text = resume_text[:MAX_RESUME_CHARACTERS]

    # Read job description from file or text.
    if jd_file is not None and jd_file.filename:
        job_text = await read_job_description_file(jd_file)
        jd_source = "file"
    elif job_description.strip():
        job_text = job_description.strip()
        jd_source = "text"
    else:
        raise HTTPException(
            status_code=400,
            detail=(
                "Please upload a job description PDF/TXT "
                "or enter the job description text."
            )
        )

    if len(job_text) > MAX_JOB_DESCRIPTION_CHARACTERS:
        raise HTTPException(
            status_code=400,
            detail=(
                "Job description must be under "
                f"{MAX_JOB_DESCRIPTION_CHARACTERS:,} characters."
            )
        )

    # Delegate matching logic to the matching service.
    analysis = analyze_match(model, resume_text, job_text)

    return {
        "filename": resume.filename,
        "job_description_source": jd_source,
        **analysis,
        "resume_characters_analyzed": len(resume_text),
        "note": (
            "The match score combines semantic text similarity "
            "and detected skill coverage when skills are found. "
            "It is an estimated matching indicator, not a hiring "
            "probability or a guarantee of job suitability."
        )
    }
