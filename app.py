"""
app.py
------
Streamlit web app for the Resume / Candidate Screening System.

Lets a recruiter:
  1. Paste / upload a job description
  2. Paste / upload one or more resumes
  3. Get an instant ranked shortlist with explainable scores,
     matched skills, missing skills, and visual comparisons.

Run locally:
    streamlit run app.py

Deploy free on Streamlit Community Cloud by pointing it at this file
in your GitHub repo.
"""

import streamlit as st
import pandas as pd

# Ensure NLTK data is available (Streamlit Cloud has no pre-downloaded data)
import nltk
for resource in ["punkt_tab", "stopwords"]:
    try:
        nltk.data.find(f"tokenizers/{resource}" if resource == "punkt_tab" else f"corpora/{resource}")
    except LookupError:
        nltk.download(resource, quiet=True)

from src.scoring import rank_candidates
from src.explain import explain_result, verdict_label
from src.skill_extractor import extract_skills
from src.preprocessing import preprocess

st.set_page_config(
    page_title="Resume Screening & Ranking System",
    page_icon="🧠",
    layout="wide",
)

# ---------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------
with st.sidebar:
    st.title("🧠 Resume Screener")
    st.markdown(
        "An NLP-powered system that **screens, scores, and ranks resumes** "
        "against a job description — instantly, and explainably."
    )
    st.markdown("---")
    st.markdown(
        "**How scoring works**\n\n"
        "`final_score = 60% skill overlap + 40% TF-IDF text similarity`\n\n"
        "Built with curated skill-taxonomy matching (explainable) + "
        "scikit-learn cosine similarity (contextual relevance)."
    )
    st.markdown("---")
    st.markdown("[View source on GitHub](https://github.com/anoop-2007/FUTURE_ML_03)")

st.title("📋 Resume / Candidate Screening System")
st.caption(
    "Paste a job description and one or more resumes below. "
    "Get a ranked shortlist with matched skills, missing skills, "
    "and a plain-English explanation for every candidate."
)

# ---------------------------------------------------------------
# Input section
# ---------------------------------------------------------------
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("1️⃣ Job Description")
    jd_input_method = st.radio(
        "Input method", ["Paste text", "Upload .txt file"],
        horizontal=True, key="jd_method"
    )
    if jd_input_method == "Paste text":
        jd_text = st.text_area(
            "Paste the job description here",
            height=260,
            placeholder="e.g. We are looking for a Data Scientist with experience in "
                        "Python, SQL, machine learning, and AWS...",
        )
    else:
        jd_file = st.file_uploader("Upload job description (.txt)", type=["txt"])
        jd_text = jd_file.read().decode("utf-8") if jd_file else ""

with col2:
    st.subheader("2️⃣ Resumes")
    resume_input_method = st.radio(
        "Input method", ["Upload .txt files", "Paste manually"],
        horizontal=True, key="resume_method"
    )

    resumes = {}
    if resume_input_method == "Upload .txt files":
        resume_files = st.file_uploader(
            "Upload one or more resumes (.txt)",
            type=["txt"], accept_multiple_files=True
        )
        for f in resume_files or []:
            name = f.name.rsplit(".", 1)[0].replace("_", " ").replace("-", " ").title()
            resumes[name] = f.read().decode("utf-8")
    else:
        num_resumes = st.number_input(
            "How many resumes do you want to paste?", min_value=1, max_value=10, value=2
        )
        for i in range(int(num_resumes)):
            with st.expander(f"Resume {i + 1}", expanded=(i == 0)):
                name = st.text_input(f"Candidate name", value=f"Candidate {i + 1}", key=f"name_{i}")
                text = st.text_area(f"Resume text", height=150, key=f"resume_{i}")
                if text.strip():
                    resumes[name] = text

st.markdown("---")

# ---------------------------------------------------------------
# Run screening
# ---------------------------------------------------------------
run_clicked = st.button("🔍 Screen & Rank Candidates", type="primary", use_container_width=True)

if run_clicked:
    if not jd_text.strip():
        st.error("Please provide a job description before screening.")
    elif not resumes:
        st.error("Please provide at least one resume before screening.")
    else:
        with st.spinner("Cleaning text, extracting skills, and scoring candidates..."):
            ranked = rank_candidates(resumes, jd_text)
            jd_clean = preprocess(jd_text)["cleaned_text"]
            jd_skills = extract_skills(jd_clean)

        st.success(f"Screened {len(ranked)} candidate(s) against {len(jd_skills)} required skills.")

        # -- Required skills detected in JD --
        with st.expander(f"📌 Required skills detected in job description ({len(jd_skills)})"):
            st.write(", ".join(s["skill"] for s in jd_skills) or "No skills detected.")

        st.markdown("## 🏆 Ranking")

        # -- Ranking table --
        df = pd.DataFrame(ranked)[[
            "rank", "candidate", "final_score", "skill_match_pct",
            "text_similarity_pct", "total_matched_skills", "total_required_skills"
        ]].copy()
        df["verdict"] = df["final_score"].apply(verdict_label)
        df.columns = [
            "Rank", "Candidate", "Score (/100)", "Skill Match %",
            "Text Similarity %", "Matched", "Required", "Verdict"
        ]
        st.dataframe(df, use_container_width=True, hide_index=True)

        # -- Bar chart --
        st.bar_chart(
            data=df.set_index("Candidate")["Score (/100)"],
            use_container_width=True,
            color="#2E7D32",
        )

        # -- Skill coverage heatmap (as a styled dataframe) --
        st.markdown("## 🧩 Skill Coverage Matrix")
        all_required = sorted({s["skill"] for s in jd_skills})
        if all_required:
            matrix_rows = {}
            for r in ranked:
                matrix_rows[r["candidate"]] = [
                    "✅" if skill in r["matched_skills"] else "❌"
                    for skill in all_required
                ]
            matrix_df = pd.DataFrame(matrix_rows, index=all_required).T
            st.dataframe(matrix_df, use_container_width=True)
        else:
            st.info("No required skills were detected in the job description to build a coverage matrix.")

        # -- Per-candidate explanations --
        st.markdown("## 🗣️ Candidate-by-Candidate Explanation")
        for r in ranked:
            verdict = verdict_label(r["final_score"])
            badge_color = {
                "Strong Match": "🟢", "Moderate Match": "🟡",
                "Weak Match": "🟠", "Poor Match": "🔴"
            }.get(verdict, "⚪")

            with st.expander(f"{badge_color} #{r['rank']} — {r['candidate']} ({r['final_score']}/100, {verdict})"):
                st.markdown(explain_result(r))

        # -- Download results --
        st.markdown("---")
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "⬇️ Download ranking as CSV",
            data=csv,
            file_name="ranking_results.csv",
            mime="text/csv",
        )

else:
    st.info(
        "👆 Add a job description and at least one resume, then click "
        "**Screen & Rank Candidates** to see results."
    )

    with st.expander("💡 Try it with sample data"):
        st.markdown(
            "Sample resumes and a job description are included in the "
            "`data/` folder of this project (Rahul Verma, Priya Sharma, "
            "Ananya Kapoor vs. a Data Scientist role) — copy their text "
            "in to try the system instantly."
        )
