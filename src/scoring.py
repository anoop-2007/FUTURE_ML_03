"""
scoring.py
----------
Core scoring & ranking logic.

We combine TWO complementary signals into one explainable final score:

1. SKILL OVERLAP SCORE (weight 60%)
   - Direct, human-readable comparison: what fraction of the job's
     required skills does the candidate actually have?
   - This is the number a recruiter cares about most, and it's
     trivially explainable ("8 of 10 required skills found").

2. TEXT SIMILARITY SCORE (weight 40%)
   - TF-IDF + cosine similarity between the full resume text and the
     job description. Captures broader contextual relevance beyond
     the fixed skill taxonomy (e.g. domain phrasing, responsibilities,
     experience descriptions) that a fixed skill list might miss.

Final score = 0.6 * skill_overlap + 0.4 * text_similarity, scaled 0-100.

This hybrid approach is intentional: pure keyword matching misses
context, and pure TF-IDF similarity is a black box recruiters can't
interpret. Combining both gives a score that is both more robust AND
explainable -- which the task explicitly calls for.
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .preprocessing import preprocess
from .skill_extractor import extract_skills, extract_skill_set

SKILL_WEIGHT = 0.6
SIMILARITY_WEIGHT = 0.4


def compute_skill_overlap(resume_skills: set, jd_skills: set) -> dict:
    """
    Compare candidate skills against job-required skills.
    Returns matched skills, missing skills, extra skills, and a 0-1 score.
    """
    if not jd_skills:
        return {
            "matched": sorted(resume_skills),
            "missing": [],
            "extra": sorted(resume_skills),
            "overlap_score": 0.0,
        }

    matched = jd_skills & resume_skills
    missing = jd_skills - resume_skills
    extra = resume_skills - jd_skills

    overlap_score = len(matched) / len(jd_skills)

    return {
        "matched": sorted(matched),
        "missing": sorted(missing),
        "extra": sorted(extra),
        "overlap_score": round(overlap_score, 4),
    }


def compute_text_similarity(resume_text: str, jd_text: str) -> float:
    """
    TF-IDF cosine similarity between resume and job description text.
    Returns a 0-1 score.
    """
    if not resume_text.strip() or not jd_text.strip():
        return 0.0

    vectorizer = TfidfVectorizer(stop_words="english")
    try:
        tfidf_matrix = vectorizer.fit_transform([resume_text, jd_text])
    except ValueError:
        # happens if vocabulary is empty after stopword removal
        return 0.0

    sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
    return round(float(sim), 4)


def score_resume(resume_raw_text: str, jd_raw_text: str, candidate_name: str = "Candidate") -> dict:
    """
    Full pipeline for ONE resume against ONE job description.
    Returns a structured, explainable result dict.
    """
    resume_proc = preprocess(resume_raw_text)
    jd_proc = preprocess(jd_raw_text)

    resume_skills_detail = extract_skills(resume_proc["cleaned_text"])
    jd_skills_detail = extract_skills(jd_proc["cleaned_text"])

    resume_skill_set = {s["skill"] for s in resume_skills_detail}
    jd_skill_set = {s["skill"] for s in jd_skills_detail}

    overlap = compute_skill_overlap(resume_skill_set, jd_skill_set)
    text_sim = compute_text_similarity(resume_proc["cleaned_text"], jd_proc["cleaned_text"])

    final_score = (SKILL_WEIGHT * overlap["overlap_score"]) + (SIMILARITY_WEIGHT * text_sim)
    final_score_pct = round(final_score * 100, 2)

    return {
        "candidate": candidate_name,
        "final_score": final_score_pct,
        "skill_match_pct": round(overlap["overlap_score"] * 100, 2),
        "text_similarity_pct": round(text_sim * 100, 2),
        "matched_skills": overlap["matched"],
        "missing_skills": overlap["missing"],
        "extra_skills": overlap["extra"],
        "total_required_skills": len(jd_skill_set),
        "total_matched_skills": len(overlap["matched"]),
    }


def rank_candidates(resumes: dict, jd_text: str) -> list:
    """
    Score and rank multiple resumes against a single job description.

    resumes: dict of {candidate_name: resume_text}
    Returns a list of result dicts sorted by final_score descending,
    with a 'rank' field added.
    """
    results = [
        score_resume(text, jd_text, candidate_name=name)
        for name, text in resumes.items()
    ]
    results.sort(key=lambda r: r["final_score"], reverse=True)

    for i, r in enumerate(results, start=1):
        r["rank"] = i

    return results
