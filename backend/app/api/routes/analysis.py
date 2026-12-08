"""Resume analysis API routes."""

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from pydantic import ValidationError
from sentence_transformers import SentenceTransformer

from app.core.config import (
    MODEL_NAME,
    MAX_UPLOAD_BYTES,
    MAX_RESUME_CHARACTERS,
    MAX_JOB_DESCRIPTION_CHARACTERS,
)

from app.schemas.analysis import AnalysisRequest
from app.schemas.analysis_response import AnalysisResponse

from app.services.text_extraction import (
    extract_pdf_text,
    read_job_description_file,
)

from app.services.matching_service import analyze_match
from app.services.experience_extraction import extract_work_experience


router = APIRouter(tags=["Resume Analysis"])


print("Loading SkillSync AI model...")
model = SentenceTransformer(MODEL_NAME)
print("SkillSync AI model loaded successfully!")


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_resume(
    resume: UploadFile = File(...),
    job_description: str = Form(""),
    jd_file: UploadFile | None = File(None)
):
    """Analyze a resume against a job description."""

    # Validate the text-based job description.
    try:
        validated_request = AnalysisRequest(
            job_description=job_description
        )
        job_description = validated_request.job_description

    except ValidationError as exc:
        raise HTTPException(
            status_code=422,
            detail=(
                "Job description text exceeds the allowed "
                "length or is invalid."
            )
        ) from exc

    # Validate resume filename.
    if (
        not resume.filename
        or not resume.filename.lower().endswith(".pdf")
    ):
        raise HTTPException(
            status_code=400,
            detail="Please upload your resume as a PDF file."
        )

    # Read resume.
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

    # Extract resume text.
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

    # Delegate AI matching to the matching service.
    analysis = analyze_match(
        model,
        resume_text,
        job_text
    )

    work_experience = extract_work_experience(resume_text)

    # Preserve the existing frontend response structure.
    return {
        "filename": resume.filename,
        "job_description_source": jd_source,
        **analysis,
        "work_experience": work_experience,
        "resume_characters_analyzed": len(resume_text),
        "note": (
            "The match score combines semantic text similarity "
            "and detected skill coverage when skills are found. "
            "It is an estimated matching indicator, not a hiring "
            "probability or a guarantee of job suitability."
        )
    }
