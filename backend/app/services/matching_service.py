"""AI resume and job-description matching service."""

import math

from fastapi import HTTPException

from app.core.config import (
    ANALYSIS_CACHE_MAX_ENTRIES,
    ANALYSIS_CACHE_TTL_SECONDS,
)
from app.services.analysis_cache import (
    AnalysisCache,
    build_analysis_cache_key,
)
from app.services.skill_extraction import extract_skills, extract_categorized_skills
from app.services.scoring import calculate_match_score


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

        if len(embeddings) != 2:
            raise ValueError("embedding model must return two vectors")
        similarity = float(embeddings[0] @ embeddings[1])
        if not math.isfinite(similarity):
            raise ValueError("embedding similarity must be finite")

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
    missing_skills: list[str],
    categorized_missing_skills: dict[str, list[str]] | None = None,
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

    category_gaps = [
        f"{category.replace('_', ' ').title()}: {', '.join(skills[:4])}"
        for category, skills in (categorized_missing_skills or {}).items()
        if skills
    ]
    if category_gaps:
        suggestions.append(
            "Prioritize these skill groups: " + "; ".join(category_gaps[:3]) + "."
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
    if not isinstance(resume_text, str) or not resume_text.strip():
        raise HTTPException(status_code=400, detail="Resume text must not be empty.")
    if not isinstance(job_text, str) or not job_text.strip():
        raise HTTPException(status_code=400, detail="Job description text must not be empty.")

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
    categorized_resume_skills = extract_categorized_skills(resume_text)
    categorized_required_skills = extract_categorized_skills(job_text)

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
    else:
        skill_match_percentage = None

    categorized_matched_skills = {
        category: [skill for skill in skills if skill in categorized_resume_skills.get(category, [])]
        for category, skills in categorized_required_skills.items()
    }
    categorized_missing_skills = {
        category: [skill for skill in skills if skill not in categorized_resume_skills.get(category, [])]
        for category, skills in categorized_required_skills.items()
    }

    score = calculate_match_score(
        semantic_score,
        skill_match_percentage,
    )

    suggestions = generate_suggestions(
        resume_text,
        resume_skills,
        required_skills,
        missing_skills,
        categorized_missing_skills,
    )

    result = {
        "match_score": score["match_score"],
        "semantic_similarity_score": semantic_score,
        "skill_match_percentage": skill_match_percentage,
        "score_breakdown": {
            "semantic_similarity_weight": score["semantic_similarity_weight"],
            "skill_match_weight": score["skill_match_weight"],
            "semantic_similarity_score": semantic_score,
            "skill_match_percentage": skill_match_percentage
        },
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "resume_skills": resume_skills,
        "required_skills": required_skills,
        "categorized_resume_skills": categorized_resume_skills,
        "categorized_required_skills": categorized_required_skills,
        "categorized_matched_skills": categorized_matched_skills,
        "categorized_missing_skills": categorized_missing_skills,
        "suggestions": suggestions
    }
    analysis_cache.set(cache_key, result)
    return result
