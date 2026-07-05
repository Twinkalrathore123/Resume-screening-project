"""
Module 1: Data Handling & Preprocessing
-----------------------------------------
Generates a synthetic resume dataset across 5 job categories.

Why synthetic data? So the whole pipeline (data -> ML -> NLP -> RAG -> backend)
runs end-to-end out of the box without needing to download an external dataset.

For a real project, swap this out for a real dataset (e.g. Kaggle's "Resume Dataset")
and point train_model.py at that CSV instead -- as long as it has the same two
columns: `resume_text` and `category`.
"""

import random
import os
import pandas as pd

random.seed(42)

CATEGORY_SKILLS = {
    "Data Scientist": ["python", "machine learning", "pandas", "numpy", "tensorflow",
                        "sql", "statistics", "deep learning", "nlp", "scikit-learn"],
    "Web Developer": ["javascript", "react", "html", "css", "node.js",
                       "rest api", "mongodb", "typescript", "git", "webpack"],
    "HR": ["recruitment", "onboarding", "employee relations", "payroll", "hr policies",
           "talent acquisition", "performance management", "labor law",
           "compensation", "benefits administration"],
    "Business Analyst": ["requirements gathering", "sql", "excel", "stakeholder management",
                          "data analysis", "business process", "agile", "jira",
                          "power bi", "reporting"],
    "Software Engineer": ["java", "c++", "data structures", "algorithms", "system design",
                           "git", "oop", "spring boot", "microservices", "docker"],
}

TEMPLATES = [
    "Experienced {category} professional with {years} years of experience. "
    "Skilled in {skills}. Successfully delivered projects involving {focus_skills}. "
    "Strong background in {extra_skill} and a track record of collaborating with "
    "cross-functional teams.",

    "{category} with a solid foundation in {skills}. Hands-on expertise in "
    "{focus_skills}, with additional exposure to {extra_skill}. Passionate about "
    "solving real-world problems through structured, data-driven approaches.",

    "Detail-oriented {category} holding {years} years of hands-on experience in "
    "{skills}. Proven ability in {focus_skills} and a working knowledge of "
    "{extra_skill}. Known for clear communication and reliable delivery.",
]


def generate_resume(category: str) -> str:
    skills = CATEGORY_SKILLS[category]
    chosen = random.sample(skills, k=min(6, len(skills)))
    focus = random.sample(chosen, k=2)
    extra = random.choice(skills)
    years = random.randint(1, 10)
    template = random.choice(TEMPLATES)
    return template.format(
        category=category,
        years=years,
        skills=", ".join(chosen),
        focus_skills=" and ".join(focus),
        extra_skill=extra,
    )


def main():
    rows = []
    for category in CATEGORY_SKILLS:
        for _ in range(40):  # 40 resumes per category -> 200 total
            rows.append({"resume_text": generate_resume(category), "category": category})

    df = pd.DataFrame(rows).sample(frac=1, random_state=42).reset_index(drop=True)
    out_path = os.path.join(os.path.dirname(__file__), "resumes.csv")
    df.to_csv(out_path, index=False)
    print(f"Generated {len(df)} synthetic resumes across {len(CATEGORY_SKILLS)} categories.")
    print(f"Saved to: {out_path}")


if __name__ == "__main__":
    main()
