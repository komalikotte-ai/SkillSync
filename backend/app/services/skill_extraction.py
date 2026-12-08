"""Categorized skill dictionary and skill extraction service."""

import re
from collections import OrderedDict


SKILL_CATEGORIES = {
    "programming_languages": [
        "Python", "Java", "JavaScript", "TypeScript",
        "C", "C++", "C#", "SQL", "PHP", "Ruby", "Go",
        "Rust", "Kotlin", "Swift", "Scala", "Dart", "R", "MATLAB",
    ],
    "web_development": [
        "HTML", "CSS", "React", "Angular", "Vue.js",
        "Node.js", "Express.js", "FastAPI", "Flask",
        "Django", "REST API", "GraphQL", "Next.js", "Svelte",
        "Spring Boot", ".NET", "ASP.NET Core", "Tailwind CSS", "Bootstrap",
    ],
    "data_science_ai": [
        "Machine Learning", "Deep Learning",
        "Artificial Intelligence", "Data Analysis",
        "Data Science", "Pandas", "NumPy",
        "Scikit-learn", "TensorFlow", "PyTorch",
        "NLP", "Natural Language Processing",
        "Computer Vision", "Statistics", "Generative AI",
        "Large Language Models", "Retrieval-Augmented Generation",
        "OpenCV", "MLflow",
    ],
    "databases": [
        "MongoDB", "MySQL", "PostgreSQL",
        "SQLite", "Redis", "Firebase", "Oracle", "SQL Server",
        "DynamoDB", "Elasticsearch",
    ],
    "cloud_devops": [
        "AWS", "Azure", "Google Cloud", "Docker",
        "Kubernetes", "Linux", "Git", "GitHub",
        "CI/CD", "MLOps", "Terraform", "Jenkins", "GitLab",
        "GitHub Actions", "Google Cloud Platform",
    ],
    "data_engineering": [
        "Apache Kafka", "Apache Airflow", "Snowflake", "dbt",
        "ETL", "Data Warehousing",
    ],
    "mobile_development": [
        "React Native", "Flutter", "Android", "iOS",
        "SwiftUI", "Jetpack Compose",
    ],
    "tools_analytics": [
        "Power BI", "Excel", "Tableau",
        "Streamlit", "Selenium", "Jira", "Jupyter", "Apache Spark",
        "Databricks", "Postman", "Figma",
    ],
    "core_concepts": [
        "Data Structures", "Algorithms",
        "Object-Oriented Programming",
        "Operating Systems", "Computer Networks",
        "Agile",
    ],
    "soft_skills": [
        "Communication", "Problem Solving",
        "Teamwork", "Leadership", "Time Management",
        "Critical Thinking", "Adaptability",
        "Collaboration",
    ],
}


SKILL_ALIASES = {
    "JS": "JavaScript",
    "TS": "TypeScript",
    "ML": "Machine Learning",
    "AI": "Artificial Intelligence",
    "NLP": "NLP",
    "OOP": "Object-Oriented Programming",
    "PowerBI": "Power BI",
    "Postgres": "PostgreSQL",
    "NodeJS": "Node.js",
    "Node JS": "Node.js",
    "ReactJS": "React",
    "React JS": "React",
    "C Sharp": "C#",
    "C-Sharp": "C#",
    "C Plus Plus": "C++",
    "Dot Net": "C#",
    "MS SQL": "SQL Server",
    "Microsoft SQL Server": "SQL Server",
    "GenAI": "Generative AI",
    "LLM": "Large Language Models",
    "LLMs": "Large Language Models",
    "RAG": "Retrieval-Augmented Generation",
    "GCP": "Google Cloud Platform",
    "GitHub Actions": "GitHub Actions",
    "Amazon Web Services": "AWS",
    "K8s": "Kubernetes",
    "Postgre SQL": "PostgreSQL",
    "Scikit Learn": "Scikit-learn",
    "Tensor Flow": "TensorFlow",
    "Py Torch": "PyTorch",
    "MS Excel": "Excel",
    "Power-BI": "Power BI",
    "React.js": "React",
    "Vue JS": "Vue.js",
    "Kafka": "Apache Kafka",
    "Airflow": "Apache Airflow",
    "ReactNative": "React Native",
}


def _build_skill_pattern(skill: str) -> re.Pattern:
    """Build a case-insensitive pattern with safe word boundaries."""
    return re.compile(
        r"(?<!\w)" + re.escape(skill) + r"(?!\w)",
        re.IGNORECASE,
    )


def extract_categorized_skills(text: str) -> dict[str, list[str]]:
    """Extract detected skills grouped by category."""
    if not isinstance(text, str) or not text.strip():
        return {category: [] for category in SKILL_CATEGORIES}

    normalized_text = text.casefold()
    results = {}

    for category, skills in SKILL_CATEGORIES.items():
        found = []
        for skill_name in skills:
            if _build_skill_pattern(skill_name).search(normalized_text):
                found.append(skill_name)
        results[category] = found

    # Add aliases to the returned data, never to the global dictionary.
    for alias, canonical in SKILL_ALIASES.items():
        if _build_skill_pattern(alias).search(normalized_text):
            for category, category_skills in SKILL_CATEGORIES.items():
                if canonical in category_skills and canonical not in results[category]:
                    results[category].append(canonical)

    return results


def extract_skills(text: str) -> list[str]:
    """Return a flat, duplicate-free list of detected skills."""
    categorized = extract_categorized_skills(text)
    return list(OrderedDict.fromkeys(
        skill_name
        for skills in categorized.values()
        for skill_name in skills
    ))
