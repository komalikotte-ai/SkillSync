"""Skill dictionary and skill extraction service."""

import re


SKILLS = [
    "Python", "Java", "JavaScript", "TypeScript", "C", "C++", "C#",
    "SQL", "HTML", "CSS", "React", "Node.js", "FastAPI", "Flask",
    "Django", "Machine Learning", "Deep Learning",
    "Artificial Intelligence", "Data Analysis", "Data Science",
    "Pandas", "NumPy", "Scikit-learn", "TensorFlow", "PyTorch",
    "NLP", "Natural Language Processing", "Computer Vision",
    "AWS", "Azure", "Google Cloud", "Docker", "Kubernetes", "Git",
    "GitHub", "REST API", "MongoDB", "MySQL", "PostgreSQL",
    "SQLite", "Communication", "Problem Solving", "Data Structures",
    "Algorithms", "Power BI", "Excel", "Tableau", "Statistics",
    "Linux", "Agile", "Firebase", "Streamlit", "Selenium", "MLOps",
]


def extract_skills(text: str) -> list[str]:
    """Return skills found in the supplied text."""
    found_skills = []

    for skill in SKILLS:
        # Prevent C from matching inside C++ or C#.
        if skill == "C":
            pattern = r"(?<![\w+#])C(?![\w+#])"
        else:
            pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"

        if re.search(pattern, text, re.IGNORECASE):
            found_skills.append(skill)

    return found_skills
