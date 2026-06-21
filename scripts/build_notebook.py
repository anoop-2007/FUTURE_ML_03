"""
Generates notebooks/Resume_Screening_System.ipynb using nbformat.
Run this once to (re)build the notebook from cell definitions below.
"""
import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []

def md(text):
    cells.append(nbf.v4.new_markdown_cell(text))

def code(text):
    cells.append(nbf.v4.new_code_cell(text))

# ---------------------------------------------------------------
md("""# 🧠 Resume / Candidate Screening System

An ML-powered system that automatically **screens, scores, and ranks resumes**
against a job description using NLP-based skill extraction and TF-IDF text
similarity.

**Built for:** HR-tech / recruitment use cases — explainable, beginner-friendly,
and production-structured.

---

### What this notebook does
1. Loads resume & job description text
2. Cleans and preprocesses the text
3. Extracts skills using a curated NLP skill taxonomy
4. Compares resumes against the job description (skill overlap + TF-IDF similarity)
5. Ranks candidates by overall fit
6. Explains *why* each candidate scored the way they did, and what skills are missing

All core logic lives in the `src/` package so it's reusable, testable, and not
locked inside notebook cells.
""")

# ---------------------------------------------------------------
md("## 1. Setup")

code("""import sys
sys.path.insert(0, '..')  # so we can import the src/ package

import pandas as pd
from src.preprocessing import preprocess
from src.skill_extractor import extract_skills, group_by_category
from src.scoring import score_resume, rank_candidates, compute_skill_overlap, compute_text_similarity
from src.explain import explain_result, explain_ranking, verdict_label

pd.set_option('display.max_colwidth', 80)
print("Modules loaded successfully ✅")""")

# ---------------------------------------------------------------
md("""## 2. Load the Data

We use sample resumes + a job description stored in `../data/`.

> 💡 You can swap these for any real dataset — e.g. the
> [Kaggle Resume Dataset](https://www.kaggle.com/datasets/snehaanbhawal/resume-dataset)
> or [Job Description Dataset](https://www.kaggle.com/datasets/PromptCloudHQ/us-jobs-on-monstercom).
> Just load the text into the same `resumes` dict / `jd_text` string format used below.
""")

code("""with open('../data/job_description.txt', 'r') as f:
    jd_text = f.read()

resume_files = {
    "Rahul Verma": "../data/resume_rahul_verma.txt",
    "Priya Sharma": "../data/resume_priya_sharma.txt",
    "Ananya Kapoor": "../data/resume_ananya_kapoor.txt",
}

resumes = {}
for name, path in resume_files.items():
    with open(path, 'r') as f:
        resumes[name] = f.read()

print(f"Loaded job description ({len(jd_text.split())} words)")
print(f"Loaded {len(resumes)} resumes: {list(resumes.keys())}")""")

code("""print(jd_text[:600] + "...")""")

# ---------------------------------------------------------------
md("""## 3. Text Cleaning & Preprocessing

Raw resume text is messy — inconsistent casing, URLs, emails, phone numbers,
extra whitespace. We normalize all of that before doing any analysis.""")

code("""sample_proc = preprocess(resumes["Rahul Verma"])

print("Token count:", sample_proc['token_count'])
print("\\nFirst 200 chars of cleaned text:\\n")
print(sample_proc['cleaned_text'][:200])
print("\\nFirst 25 tokens:\\n")
print(sample_proc['tokens'][:25])""")

# ---------------------------------------------------------------
md("""## 4. Skill Extraction (NLP)

We extract skills using a curated taxonomy of 100+ technical and soft skills,
organized by category (programming, ML/data science, cloud/devops, soft
skills, etc). Phrase-matching is done with word-boundary-aware regex so
`"r"` doesn't falsely match inside `"art"`, while multi-word terms like
`"machine learning"` are matched as whole phrases.

This approach is the same one used in real ATS / recruiting tools: it's
**fast, deterministic, and fully explainable** — every match can be traced
back to a literal occurrence in the text.""")

code("""jd_clean = preprocess(jd_text)['cleaned_text']
jd_skills = extract_skills(jd_clean)

print(f"Found {len(jd_skills)} required skills in the job description:\\n")
for s in jd_skills:
    print(f"  • {s['skill']:30s} [{s['category']}]")""")

code("""# Skill extraction for one resume, grouped by category
rahul_clean = preprocess(resumes["Rahul Verma"])['cleaned_text']
rahul_skills = extract_skills(rahul_clean)

grouped = group_by_category(rahul_skills)
for category, skills in grouped.items():
    print(f"\\n{category.upper().replace('_', ' ')}:")
    print("  " + ", ".join(skills))""")

# ---------------------------------------------------------------
md("""## 5. Resume-to-Job Scoring

Each candidate gets a **hybrid score** combining two signals:

| Signal | Weight | What it captures |
|---|---|---|
| **Skill Overlap** | 60% | % of required skills explicitly found on the resume |
| **TF-IDF Text Similarity** | 40% | Overall contextual relevance of resume text vs. job description |

This hybrid approach avoids two common failure modes:
- Pure keyword matching → misses context & phrasing differences
- Pure text similarity → is a "black box," hard for recruiters to trust

Combining both gives a score that is **robust AND explainable**.""")

code("""result = score_resume(resumes["Rahul Verma"], jd_text, candidate_name="Rahul Verma")

for k, v in result.items():
    if isinstance(v, list):
        print(f"{k}: {', '.join(v) if v else '(none)'}")
    else:
        print(f"{k}: {v}")""")

# ---------------------------------------------------------------
md("## 6. Rank All Candidates")

code("""ranked = rank_candidates(resumes, jd_text)

df = pd.DataFrame(ranked)[[
    'rank', 'candidate', 'final_score', 'skill_match_pct',
    'text_similarity_pct', 'total_matched_skills', 'total_required_skills'
]]
df['verdict'] = df['final_score'].apply(verdict_label)
df""")

code("""import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(7, 4))
colors = ['#2E7D32' if s >= 50 else '#C62828' for s in df['final_score']]
ax.barh(df['candidate'], df['final_score'], color=colors)
ax.set_xlabel('Overall Fit Score (0-100)')
ax.set_title('Candidate Ranking — Data Scientist Role')
ax.set_xlim(0, 100)
for i, v in enumerate(df['final_score']):
    ax.text(v + 1, i, f"{v}", va='center')
plt.tight_layout()
plt.savefig('../outputs/ranking_chart.png', dpi=120)
plt.show()""")

# ---------------------------------------------------------------
md("""## 7. Explainability — Why Did Each Candidate Score This Way?

This is the most important part for a **non-technical recruiter or HR
manager**: a plain-English breakdown of matched skills, missing skills, and
the overall verdict for every candidate.""")

code("""for r in ranked:
    print(explain_result(r))
    print("\\n" + "="*80 + "\\n")""")

code("""print(explain_ranking(ranked))""")

# ---------------------------------------------------------------
md("""## 8. Skill Gap Analysis (Visual)

A quick visual showing exactly which required skills each candidate is
missing — useful for recruiters deciding who to interview or fast-track.""")

code("""import numpy as np

all_required = sorted({s['skill'] for s in jd_skills})
candidates = [r['candidate'] for r in ranked]

matrix = []
for r in ranked:
    row = [1 if skill in r['matched_skills'] else 0 for skill in all_required]
    matrix.append(row)

matrix = np.array(matrix)

fig, ax = plt.subplots(figsize=(14, 4))
im = ax.imshow(matrix, cmap='RdYlGn', aspect='auto', vmin=0, vmax=1)
ax.set_xticks(range(len(all_required)))
ax.set_xticklabels(all_required, rotation=75, ha='right', fontsize=8)
ax.set_yticks(range(len(candidates)))
ax.set_yticklabels(candidates)
ax.set_title('Skill Coverage Matrix (green = has skill, red = missing)')
plt.tight_layout()
plt.savefig('../outputs/skill_gap_matrix.png', dpi=120)
plt.show()""")

# ---------------------------------------------------------------
md("""## 9. Export Results

Save the ranking table as CSV so it can be shared with a hiring team
directly (e.g. opened in Excel or imported into an ATS).""")

code("""df.to_csv('../outputs/ranking_results.csv', index=False)
print("Saved to ../outputs/ranking_results.csv")
df""")

# ---------------------------------------------------------------
md("""## 10. Using This With Your Own Data

To use this system with a real dataset (e.g. the Kaggle Resume Dataset):

```python
import pandas as pd
from src.scoring import rank_candidates

df = pd.read_csv('../data/your_resume_dataset.csv')  # columns: e.g. 'Category', 'Resume'
resumes = dict(zip(df['ID'].astype(str), df['Resume']))

with open('../data/your_job_description.txt') as f:
    jd_text = f.read()

ranked = rank_candidates(resumes, jd_text)
```

The `src/` package (`preprocessing.py`, `skill_extractor.py`, `scoring.py`,
`explain.py`, `skills_db.py`) is fully reusable — no notebook-specific code,
so it can be dropped into a Flask/FastAPI backend for a real screening tool.

### Extending the skill taxonomy
Add new skills directly to `src/skills_db.py` under the relevant category —
no retraining or model changes needed, since matching is taxonomy-driven.

### Optional bonus ideas (from the task brief)
- **Weighting important skills**: extend `compute_skill_overlap` to accept
  a `{skill: weight}` dict for must-have vs nice-to-have skills.
- **Visual comparison**: see the skill coverage matrix in Section 8 above.
""")

nb['cells'] = cells

with open('/home/claude/resume-screening-system/notebooks/Resume_Screening_System.ipynb', 'w') as f:
    nbf.write(nb, f)

print("Notebook written successfully.")
