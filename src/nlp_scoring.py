"""
Module 3: Natural Language Processing (NLP)
-----------------------------------------------
Skill extraction, resume-vs-job-description similarity, and a resume quality score.

These aren't ML-model predictions -- they're classic NLP text-representation
techniques (keyword matching + TF-IDF cosine similarity), which is exactly
what Module 3 covers before LLMs are introduced in Module 4.
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SKILL_BANK = [
    "python", "java", "c++", "javascript", "sql", "machine learning", "deep learning",
    "nlp", "tensorflow", "pytorch", "pandas", "numpy", "scikit-learn", "react", "node.js",
    "html", "css", "typescript", "mongodb", "docker", "kubernetes", "aws", "azure", "git",
    "excel", "power bi", "tableau", "communication", "leadership", "project management",
    "recruitment", "onboarding", "payroll", "employee relations", "talent acquisition",
    "stakeholder management", "agile", "jira", "requirements gathering", "data analysis",
]


def extract_skills(text: str):
    """Simple, explainable keyword-based skill extraction."""
    text_lower = text.lower()
    found = [skill for skill in SKILL_BANK if skill in text_lower]
    return sorted(set(found))


def resume_jd_similarity(resume_text: str, job_description: str) -> float:
    """TF-IDF cosine similarity between a resume and a job description."""
    vectorizer = TfidfVectorizer(stop_words="english")
    vectors = vectorizer.fit_transform([resume_text, job_description])
    sim = cosine_similarity(vectors[0], vectors[1])[0][0]
    return float(sim)


def resume_quality_score(resume_text: str, skills_found=None) -> float:
    """
    A simple heuristic score (0-1) combining:
    - resume length (reasonably detailed, not too thin)
    - skill diversity (how many recognizable skills are mentioned)
    """
    skills_found = skills_found if skills_found is not None else extract_skills(resume_text)
    word_count = len(resume_text.split())
    length_score = min(word_count / 300, 1.0)
    skill_score = min(len(skills_found) / 10, 1.0)
    score = 0.5 * length_score + 0.5 * skill_score
    return round(score, 3)
