
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from modules.skill_extractor import skill_analysis


def calculate_match(resume_text, job_description):

    analysis = skill_analysis(
        resume_text,
        job_description
    )

    job_skills = analysis["job_skills"]
    matched_skills = analysis["matched"]

    if job_skills:
        skill_score = (
            len(matched_skills) / len(job_skills)
        ) * 100
    else:
        skill_score = 0.0

    documents = [
        resume_text,
        job_description
    ]

    try:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2)
        )

        matrix = vectorizer.fit_transform(documents)

        similarity = cosine_similarity(
            matrix[0:1],
            matrix[1:2]
        )[0][0] * 100

    except ValueError:
        similarity = 0.0

    final_score = (
        0.65 * skill_score +
        0.35 * similarity
    )

    final_score = round(
        min(max(final_score, 0), 100), 2
    )

    return {
        **analysis,
        "skill_score": round(skill_score, 2),
        "similarity": round(similarity, 2),
        "match_score": final_score
    }
