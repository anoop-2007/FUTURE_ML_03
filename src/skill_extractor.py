"""
skill_extractor.py
-------------------
Extracts known skills from cleaned text using phrase matching against
SKILLS_DB. Multi-word skills (e.g. "machine learning") are matched as
phrases; single-word skills are matched as whole tokens to avoid
partial-match false positives (e.g. "r" inside "art").
"""

import re
from .skills_db import get_all_skills, get_category, normalize_skill


def _build_pattern(skill: str) -> re.Pattern:
    """
    Build a regex pattern for a skill phrase that matches on word
    boundaries, but is tolerant of symbols like '+', '#', '.' that
    appear inside skill names (c++, c#, node.js).
    """
    escaped = re.escape(skill)
    return re.compile(rf"(?<![a-z0-9]){escaped}(?![a-z0-9])", re.IGNORECASE)


_SKILL_PATTERNS = {skill: _build_pattern(skill) for skill in get_all_skills()}


def extract_skills(cleaned_text: str) -> list:
    """
    Scan cleaned_text for every skill in the taxonomy.
    Synonymous skills (e.g. "nlp" / "natural language processing") are
    merged into a single canonical entry so counts aren't inflated.
    Returns a sorted list of dicts: {skill, category, occurrences}.
    """
    merged = {}
    for skill, pattern in _SKILL_PATTERNS.items():
        matches = pattern.findall(cleaned_text)
        if matches:
            canonical = normalize_skill(skill)
            if canonical not in merged:
                merged[canonical] = {
                    "skill": canonical,
                    "category": get_category(canonical),
                    "occurrences": 0,
                }
            merged[canonical]["occurrences"] += len(matches)

    found = list(merged.values())
    found.sort(key=lambda x: (-x["occurrences"], x["skill"]))
    return found


def extract_skill_set(cleaned_text: str) -> set:
    """Convenience wrapper returning just the set of skill names found."""
    return {item["skill"] for item in extract_skills(cleaned_text)}


def group_by_category(skills: list) -> dict:
    """Group an extract_skills() result list by category for reporting."""
    grouped = {}
    for item in skills:
        grouped.setdefault(item["category"], []).append(item["skill"])
    return grouped
