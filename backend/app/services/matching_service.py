"""AI resume and job-description matching service."""

from fastapi import HTTPException

from app.core.config import (
    ANALYSIS_CACHE_MAX_ENTRIES,
    ANALYSIS_CACHE_TTL_SECONDS,
)
from app.services.analysis_cache import (
    AnalysisCache,
    build_analysis_cache_key,
)
from app.services.skill_extraction import extract_skills


analysis_cache = AnalysisCache(
    ttl_seconds=ANALYSIS_CACHE_TTL_SECONDS,
    max_entries=ANALYSIS_CACHE_MAX_ENTRIES,
)


def calculate_semantic_similarity(
    model,
    resume_text: str,
    job_text: str
) -> float:
    """Calculate normalized embedding similarity as a percentage."""
    try:
        embeddings = model.encode(
            [resume_text, job_text],
            normalize_embeddings=True
        )

        similarity = float(embeddings[0] @ embeddings[1])

        return round(max(0, min(100, similarity * 100)), 1)

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="AI analysis failed. Please try again."
        )


def generate_suggestions(
    resume_text: str,
    resume_skills: list[str],
    required_skills: list[str],
    missing_skills: list[str]
) -> list[str]:
    """Generate actionable resume improvement suggestions."""
    suggestions = []

    if missing_skills:
        suggestions.append(
            "Review these skills from the job description: "
            + ", ".join(missing_skills)
            + ". Learn the relevant skills and, where you have "
              "genuine experience, highlight them with projects "
              "or practical examples."
        )

    if not resume_skills:
        suggestions.append(
            "Consider adding a clearly labelled skills section "
            "to your resume, listing technologies and skills "
            "you can genuinely demonstrate."
        )

    if not required_skills:
        suggestions.append(
            "No skills from the built-in dictionary were detected "
            "in the job description. Review its requirements "
            "manually because the skill percentage is unavailable."
        )

    if len(resume_text.split()) < 100:
        suggestions.append(
            "The resume contains relatively little extractable text. "
            "Check that education, skills, projects, and experience "
            "are included and that the PDF contains selectable text."
        )

    if required_skills and not missing_skills:
        suggestions.append(
            "All detected job-description skills were also found "
            "in the resume. Review your project descriptions to "
            "show evidence of these skills."
        )

    if not suggestions:
        suggestions.append(
            "Tailor your resume to the job description. Include "
            "relevant projects, responsibilities, and measurable "
            "results that accurately represent your experience."
        )

    return suggestions


def analyze_match(
    model,
    resume_text: str,
    job_text: str
) -> dict:
    """Run semantic matching, skill analysis and scoring.

    Completed results are cached in memory using a digest of the exact input
    text and model identity. The cache is bounded and expires automatically.
    """
    cache_key = build_analysis_cache_key(model, resume_text, job_text)
    cached_result = analysis_cache.get(cache_key)
    if cached_result is not None:
        return cached_result

    semantic_score = calculate_semantic_similarity(
        model,
        resume_text,
        job_text
    )

    resume_skills = extract_skills(resume_text)
    required_skills = extract_skills(job_text)

    matched_skills = [
        skill for skill in required_skills
        if skill in resume_skills
    ]

    missing_skills = [
        skill for skill in required_skills
        if skill not in resume_skills
    ]

    if required_skills:
        skill_match_percentage = round(
            len(matched_skills) / len(required_skills) * 100,
            1
        )

        match_score = round(
            0.6 * semantic_score + 0.4 * skill_match_percentage,
            1
        )

        semantic_weight = 60
        skill_weight = 40
    else:
        skill_match_percentage = None
        match_score = semantic_score
        semantic_weight = 100
        skill_weight = 0

    suggestions = generate_suggestions(
        resume_text,
        resume_skills,
        required_skills,
        missing_skills
    )

    result = {
        "match_score": match_score,
        "semantic_similarity_score": semantic_score,
        "skill_match_percentage": skill_match_percentage,
        "score_breakdown": {
            "semantic_similarity_weight": semantic_weight,
            "skill_match_weight": skill_weight,
            "semantic_similarity_score": semantic_score,
            "skill_match_percentage": skill_match_percentage
        },
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "resume_skills": resume_skills,
        "required_skills": required_skills,
        "suggestions": suggestions
    }
    analysis_cache.set(cache_key, result)
    return result
