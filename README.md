# 🧠 Resume / Candidate Screening System

An NLP-powered system that automatically **reads, scores, and ranks resumes**
against a job description — built to mirror how real HR-tech / ATS tools work,
on a smaller, beginner-friendly scale.

> Hiring teams receive hundreds of resumes per role. Manually reading every one
> is slow, inconsistent, and error-prone. This system shortlists candidates,
> matches skills to job requirements, and flags missing skills — automatically.

---

## ✨ What It Does

- ✅ Cleans & preprocesses raw resume / job description text
- ✅ Extracts skills using an NLP skill taxonomy (100+ skills across 12 categories)
- ✅ Parses job descriptions to identify required skills
- ✅ Scores resume-to-role fit using a **hybrid skill-overlap + TF-IDF similarity** model
- ✅ Ranks candidates by overall fit
- ✅ Identifies **missing skills** per candidate
- ✅ Explains every score in **plain English** for non-technical recruiters

---

## 📁 Project Structure

```
resume-screening-system/
├── src/                          # Core, reusable Python package (no notebook-only code)
│   ├── __init__.py
│   ├── skills_db.py               # Curated skill taxonomy + synonym normalization
│   ├── preprocessing.py           # Text cleaning & tokenization
│   ├── skill_extractor.py         # NLP-based skill extraction
│   ├── scoring.py                 # Skill overlap + TF-IDF similarity scoring & ranking
│   └── explain.py                 # Human-readable explanations for recruiters
├── notebooks/
│   └── Resume_Screening_System.ipynb   # End-to-end demo with visualizations
├── data/                          # Sample resumes + job description (swap with real data)
├── outputs/                       # Generated charts & ranking CSV
├── tests/                         # Unit tests (pytest)
├── requirements.txt
└── README.md
```

---

## 🚀 Quickstart

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Download NLTK data (one-time)
python -c "import nltk; nltk.download('punkt_tab'); nltk.download('stopwords')"

# 3. Run the demo notebook
jupyter notebook notebooks/Resume_Screening_System.ipynb

# 4. Run tests
pytest tests/ -v
```

### Use it in your own code

```python
from src.scoring import rank_candidates
from src.explain import explain_result

resumes = {
    "Candidate A": "...resume text...",
    "Candidate B": "...resume text...",
}
jd_text = "...job description text..."

ranked = rank_candidates(resumes, jd_text)

for result in ranked:
    print(explain_result(result))
```

---

## 🧮 How Scoring Works

Every candidate gets a **hybrid score out of 100**, combining two signals:

| Signal | Weight | What it measures |
|---|---|---|
| **Skill Overlap** | 60% | % of the job's required skills explicitly found on the resume |
| **TF-IDF Text Similarity** | 40% | Overall contextual relevance between resume and job description text |

```
final_score = 0.6 × skill_overlap_score + 0.4 × tfidf_cosine_similarity
```

**Why a hybrid model instead of one signal alone?**
- Pure keyword matching misses context — e.g. years of experience, project
  descriptions, domain phrasing.
- Pure text similarity (TF-IDF) is a "black box" — a recruiter can't see
  *why* two pieces of text are similar.
- Combining both gives a score that is **accurate AND explainable** — every
  point of the skill-overlap component can be traced to literal text matches.

### Why candidates rank higher or lower
A candidate ranks higher when they:
1. Have a larger fraction of the job's required skills explicitly stated on
   their resume (highest-weighted factor), **and**
2. Their resume's overall language/content closely mirrors the language used
   in the job description (responsibilities, domain terms, tools).

### What skills are "missing"
For every candidate, the system computes:
`missing_skills = required_skills (from JD) − skills_found_on_resume`

This is shown explicitly in both the notebook and the `explain_result()`
output, so a recruiter immediately sees the skill gap.

---

## 🏷️ Skill Extraction Approach

Skills are extracted via **phrase-matching against a curated taxonomy**
(`src/skills_db.py`), covering: programming languages, web development, data
science/ML, databases, cloud/DevOps, project management, business analytics,
soft skills, design, mobile dev, testing/QA, and marketing.

**Why a curated taxonomy instead of a generic NLP model (e.g. spaCy NER)?**
- **Explainability**: every match is a literal, traceable occurrence in the
  text — important since this tool is meant to be trusted by recruiters and
  HR managers, not just engineers.
- **Reliability**: no risk of a generic named-entity model mislabeling a
  skill as a person/organization, or missing domain-specific terms.
- **Easy to extend**: adding a new skill is a one-line addition to
  `skills_db.py` — no retraining needed.

Synonymous skills (e.g. `"NLP"` and `"natural language processing"`,
`"AWS"` and `"Amazon Web Services"`) are automatically merged so candidates
aren't penalized or over-credited for wording differences.

---

## 📊 Example Output

Running the included sample data (3 resumes vs. a Data Scientist job
description) produces:

| Rank | Candidate | Score | Skill Match | Verdict |
|---|---|---|---|---|
| 1 | Rahul Verma | 68.5 | 21/25 (84%) | Strong Match |
| 2 | Priya Sharma | 25.7 | 8/25 (32%) | Weak Match |
| 3 | Ananya Kapoor | 6.9 | 2/25 (8%) | Poor Match |

Plus a **skill coverage matrix** (green = has skill, red = missing) and a
ranked bar chart — both generated in the notebook and saved to `outputs/`.

---

## 📚 Using Real Datasets

This project ships with small sample resumes for demonstration. To use real
data, swap in any of these (as suggested in the original task brief):

- [Resume Dataset (Kaggle)](https://www.kaggle.com/datasets/snehaanbhawal/resume-dataset)
- [Resume Entities & Job Roles Dataset](https://www.kaggle.com/datasets/ravindrasinghrana/job-description-dataset)
- [Job Descriptions Dataset (Monster.com)](https://www.kaggle.com/datasets/PromptCloudHQ/us-jobs-on-monstercom)

Load resumes into a `{name: resume_text}` dict and a job description into a
string — the `src/` package handles the rest. See Section 10 of the
notebook for a copy-paste example.

---

## 🛠️ Tech Stack

- **Python** — core language
- **NLTK** — tokenization & stopword removal
- **scikit-learn** — TF-IDF vectorization & cosine similarity
- **pandas / numpy** — data handling
- **matplotlib** — visualizations
- **pytest** — unit testing
- **Jupyter Notebook** — interactive demo

---

## ✅ Bonus Features Implemented

- **Skill weighting hook**: `compute_skill_overlap()` in `scoring.py` is
  structured so it can be extended to accept per-skill weights (e.g.
  must-have vs. nice-to-have skills) with minimal changes.
- **Visual candidate comparison**: ranked bar chart + skill coverage heatmap
  (Sections 6 & 8 of the notebook).

---

## 🧪 Testing

24 unit tests cover preprocessing, skill extraction, and scoring logic:

```bash
pytest tests/ -v
```

---

## 📄 License

MIT — free to use, modify, and extend.
