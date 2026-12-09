from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .skill_extractor import extract_skills

def score_resume(resume_text: str, resume_skills: list[str], job: dict) -> dict:
    required = job["required_skills"]
    matched = [s for s in required if s.lower() in {x.lower() for x in resume_skills}]
    missing = [s for s in required if s.lower() not in {x.lower() for x in resume_skills}]
    skill = 100 * len(matched) / max(1, len(required))
    try:
        matrix = TfidfVectorizer(ngram_range=(1, 2), stop_words="english").fit_transform([resume_text, job["description"]])
        semantic = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0] * 100)
    except ValueError: semantic = 0.0
    experience = min(100.0, 100.0 * float(job["experience_years"] or 0) / max(1, int(job["experience_years"] or 0))) if int(job["experience_years"] or 0) == 0 else 0.0
    # Experience evidence is set by caller where a parsed candidate value is available.
    education = 100.0 if not job.get("education") else (100.0 if job["education"].lower() in resume_text.lower() else 0.0)
    preferred = extract_skills(resume_text, job.get("preferred_skills", []))
    score = .4 * skill + .3 * semantic + .2 * experience + .1 * education
    return {"score": round(score, 1), "skill_score": round(skill, 1), "semantic_score": round(semantic, 1), "experience_score": round(experience, 1), "education_score": round(education, 1), "matched_skills": matched, "missing_skills": missing, "preferred_matches": preferred}

def experience_component(candidate_years: float, required_years: int) -> float:
    if required_years <= 0: return 100.0
    return min(100.0, candidate_years / required_years * 100.0)
