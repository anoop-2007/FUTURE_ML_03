import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.skill_extractor import extract_skills, extract_skill_set, group_by_category
from src.preprocessing import clean_text


def test_extract_skills_finds_known_skill():
    text = clean_text("Proficient in Python and SQL")
    skills = extract_skill_set(text)
    assert "python" in skills
    assert "sql" in skills


def test_extract_skills_no_false_positive_single_letter():
    # "r" should NOT match inside "art" or "marketing"
    text = clean_text("I work in art and marketing")
    skills = extract_skill_set(text)
    assert "r" not in skills


def test_extract_skills_multiword_phrase():
    text = clean_text("Strong background in machine learning and deep learning")
    skills = extract_skill_set(text)
    assert "machine learning" in skills
    assert "deep learning" in skills


def test_extract_skills_merges_synonyms():
    text = clean_text("Experience with NLP and natural language processing")
    skills = extract_skills(text)
    # nlp and natural language processing should merge into ONE entry
    canonical_names = [s["skill"] for s in skills]
    assert canonical_names.count("natural language processing") == 1
    assert "nlp" not in canonical_names


def test_extract_skills_returns_occurrence_count():
    text = clean_text("Python python PYTHON")
    skills = extract_skills(text)
    python_entry = next(s for s in skills if s["skill"] == "python")
    assert python_entry["occurrences"] == 3


def test_group_by_category():
    text = clean_text("Python, AWS, communication, leadership")
    skills = extract_skills(text)
    grouped = group_by_category(skills)
    assert "programming_languages" in grouped
    assert "soft_skills" in grouped
    assert "python" in grouped["programming_languages"]


def test_extract_skills_empty_text():
    assert extract_skills("") == []
