"""Resume analysis API routes."""

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Response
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
from app.services.experience_extraction import extract_work_experience
from app.services.text_extraction import (
    extract_pdf_text,
    extract_docx_text,
    read_job_description_file,
    normalize_extracted_text,
)
from app.services.matching_service import analyze_match
from app.services.upload_validation import read_upload_limited


router = APIRouter(tags=["Resume Analysis"])


print("Loading SkillSync AI model...")
model = SentenceTransformer(MODEL_NAME)
print("SkillSync AI model loaded successfully!")


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_resume(
    response: Response,
    resume: UploadFile = File(...),
    job_description: str = Form(""),
    jd_file: UploadFile | None = File(None)
):
    """Analyze a PDF or DOCX resume against a job description."""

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

    filename = (resume.filename or "").lower()
    if not filename.endswith((".pdf", ".docx")):
        raise HTTPException(
            status_code=400,
            detail="Please upload your resume as a PDF or DOCX file."
        )

    resume_bytes = await read_upload_limited(
        resume,
        max_bytes=MAX_UPLOAD_BYTES,
        error_detail=(
            "Resume must be smaller than "
            f"{MAX_UPLOAD_BYTES / (1024 * 1024):g} MB."
        ),
    )
    if not resume_bytes:
        raise HTTPException(
            status_code=400,
            detail="The resume file is empty."
        )

    if filename.endswith(".pdf"):
        if not resume_bytes.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="The uploaded resume is not a valid PDF."
            )
        resume_text = extract_pdf_text(resume_bytes)
    else:
        resume_text = extract_docx_text(resume_bytes)

    resume_characters_available = len(resume_text)
    resume_text_truncated = resume_characters_available > MAX_RESUME_CHARACTERS
    resume_text = resume_text[:MAX_RESUME_CHARACTERS]

    if jd_file is not None and jd_file.filename:
        job_text = await read_job_description_file(jd_file)
        jd_source = "file"
    elif job_description.strip():
        job_text = normalize_extracted_text(job_description)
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

    analysis = analyze_match(model, resume_text, job_text)
    work_experience = extract_work_experience(resume_text)

    # Resume contents and derived analysis are sensitive personal data.
    response.headers["Cache-Control"] = "no-store, private"
    response.headers["Pragma"] = "no-cache"

    return {
        "filename": resume.filename,
        "job_description_source": jd_source,
        **analysis,
        "work_experience": work_experience,
        "resume_characters_analyzed": len(resume_text),
        "resume_characters_available": resume_characters_available,
        "resume_text_truncated": resume_text_truncated,
        "job_description_characters_analyzed": len(job_text),
        "note": (
            "The match score combines semantic text similarity "
            "and detected skill coverage when skills are found. "
            "It is an estimated matching indicator, not a hiring "
            "probability or a guarantee of job suitability."
        )
    }
