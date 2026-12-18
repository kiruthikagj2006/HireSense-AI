
import re

SKILL_DATABASE = {
    "Python": ["python"],
    "Java": ["java"],
    "C++": ["c++"],
    "C": ["c programming", "c language"],
    "SQL": ["sql", "mysql", "postgresql"],
    "Machine Learning": [
        "machine learning", "scikit-learn", "sklearn"
    ],
    "Deep Learning": [
        "deep learning", "neural networks", "cnn", "rnn"
    ],
    "Artificial Intelligence": [
        "artificial intelligence", " ai "
    ],
    "Data Analysis": [
        "data analysis", "data analytics"
    ],
    "Data Science": ["data science"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "Matplotlib": ["matplotlib"],
    "Power BI": ["power bi"],
    "Tableau": ["tableau"],
    "Excel": ["excel", "microsoft excel"],
    "NLP": [
        "natural language processing", "nlp"
    ],
    "TensorFlow": ["tensorflow"],
    "PyTorch": ["pytorch"],
    "Flask": ["flask"],
    "Django": ["django"],
    "Streamlit": ["streamlit"],
    "HTML": ["html"],
    "CSS": ["css"],
    "JavaScript": ["javascript"],
    "React": ["react"],
    "Git": ["git", "github"],
    "AWS": ["aws", "amazon web services"],
    "Azure": ["azure"],
    "Docker": ["docker"],
    "Kubernetes": ["kubernetes"],
    "Statistics": ["statistics", "statistical analysis"],
    "Communication": ["communication skills"],
    "Problem Solving": ["problem solving"],
    "Leadership": ["leadership"],
}


def extract_skills(text):
    text_lower = " " + text.lower() + " "
    found_skills = []

    for skill, keywords in SKILL_DATABASE.items():
        for keyword in keywords:
            pattern = r"(?<!\w)" + re.escape(keyword.strip()) + r"(?!\w)"

            if re.search(pattern, text_lower):
                found_skills.append(skill)
                break

    return sorted(set(found_skills))


def skill_analysis(resume_text, job_description):
    resume_skills = extract_skills(resume_text)
    job_skills = extract_skills(job_description)

    matched = sorted(set(resume_skills) & set(job_skills))
    missing = sorted(set(job_skills) - set(resume_skills))

    return {
        "resume_skills": resume_skills,
        "job_skills": job_skills,
        "matched": matched,
        "missing": missing,
    }
