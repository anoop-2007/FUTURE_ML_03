"""
explain.py
----------
Converts raw scoring output into plain-English explanations that a
non-technical recruiter or HR manager can read and trust.
"""


def explain_result(result: dict) -> str:
    """
    Build a recruiter-friendly explanation paragraph for a single
    candidate's scoring result (as returned by scoring.score_resume).
    """
    name = result["candidate"]
    score = result["final_score"]
    matched = result["matched_skills"]
    missing = result["missing_skills"]
    total_required = result["total_required_skills"]
    total_matched = result["total_matched_skills"]

    lines = []
    lines.append(f"**{name} — Overall Fit Score: {score}/100**")
    lines.append("")

    if total_required == 0:
        lines.append("No specific skills were detected in the job description, "
                      "so this score is based on overall text relevance only.")
    else:
        lines.append(
            f"Matched **{total_matched} of {total_required}** required skills "
            f"({result['skill_match_pct']}% skill match)."
        )
        lines.append(
            f"Overall resume-to-job text relevance: {result['text_similarity_pct']}%."
        )

    if matched:
        lines.append("")
        lines.append("✅ **Matched skills:** " + ", ".join(matched))

    if missing:
        lines.append("")
        lines.append("⚠️ **Missing / not found on resume:** " + ", ".join(missing))
    elif total_required > 0:
        lines.append("")
        lines.append("✅ No required skills are missing — full skill coverage.")

    if result.get("extra_skills"):
        extra_preview = ", ".join(result["extra_skills"][:8])
        more = "..." if len(result["extra_skills"]) > 8 else ""
        lines.append("")
        lines.append(f"ℹ️ **Additional skills on resume (not required, but relevant):** {extra_preview}{more}")

    return "\n".join(lines)


def explain_ranking(ranked_results: list) -> str:
    """
    Build a short summary explaining why the ranking order is what it is.
    """
    lines = ["## Ranking Summary", ""]
    for r in ranked_results:
        lines.append(
            f"{r['rank']}. **{r['candidate']}** — {r['final_score']}/100 "
            f"({r['total_matched_skills']}/{r['total_required_skills']} skills matched)"
        )
    return "\n".join(lines)


def verdict_label(score: float) -> str:
    """Map a numeric score to a simple human label."""
    if score >= 65:
        return "Strong Match"
    elif score >= 40:
        return "Moderate Match"
    elif score >= 20:
        return "Weak Match"
    else:
        return "Poor Match"
