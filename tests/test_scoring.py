import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.scoring import (
    compute_skill_overlap,
    compute_text_similarity,
    score_resume,
    rank_candidates,
)


def test_compute_skill_overlap_full_match():
    jd_skills = {"python", "sql", "aws"}
    resume_skills = {"python", "sql", "aws", "docker"}
    result = compute_skill_overlap(resume_skills, jd_skills)
    assert result["overlap_score"] == 1.0
    assert result["missing"] == []
    assert result["extra"] == ["docker"]


def test_compute_skill_overlap_partial_match():
    jd_skills = {"python", "sql", "aws", "docker"}
    resume_skills = {"python", "sql"}
    result = compute_skill_overlap(resume_skills, jd_skills)
    assert result["overlap_score"] == 0.5
    assert set(result["missing"]) == {"aws", "docker"}


def test_compute_skill_overlap_no_required_skills():
    result = compute_skill_overlap({"python"}, set())
    assert result["overlap_score"] == 0.0


def test_compute_text_similarity_identical_text():
    sim = compute_text_similarity("python developer with sql skills", "python developer with sql skills")
    assert sim > 0.99


def test_compute_text_similarity_unrelated_text():
    sim = compute_text_similarity(
        "experienced chef specializing in italian cuisine",
        "senior software engineer python backend systems"
    )
    assert sim < 0.3


def test_compute_text_similarity_empty_input():
    assert compute_text_similarity("", "python developer") == 0.0
    assert compute_text_similarity("python developer", "") == 0.0


def test_score_resume_structure():
    resume = "Python developer with experience in SQL and AWS"
    jd = "Looking for a Python developer with SQL and AWS experience"
    result = score_resume(resume, jd, candidate_name="Test Candidate")

    assert result["candidate"] == "Test Candidate"
    assert 0 <= result["final_score"] <= 100
    assert "matched_skills" in result
    assert "missing_skills" in result


def test_score_resume_strong_match_scores_higher_than_weak():
    jd = "Looking for a Python developer with SQL, AWS, and machine learning experience"
    strong_resume = "Python developer with SQL, AWS, and machine learning experience"
    weak_resume = "Marketing executive with SEO and content writing experience"

    strong_result = score_resume(strong_resume, jd, "Strong Candidate")
    weak_result = score_resume(weak_resume, jd, "Weak Candidate")

    assert strong_result["final_score"] > weak_result["final_score"]


def test_rank_candidates_sorted_descending():
    jd = "Looking for a Python developer with SQL and machine learning skills"
    resumes = {
        "A": "Python SQL machine learning expert",
        "B": "Marketing and sales professional",
        "C": "Python developer with some SQL",
    }
    ranked = rank_candidates(resumes, jd)

    scores = [r["final_score"] for r in ranked]
    assert scores == sorted(scores, reverse=True)
    assert ranked[0]["rank"] == 1
    assert ranked[-1]["rank"] == len(resumes)
