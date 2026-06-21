"""
skills_db.py
------------
A curated taxonomy of skills/keywords used for extraction and matching.

Why a curated list instead of pure statistical extraction?
Real resume-screening tools (and recruiters) need EXPLAINABLE results.
A curated skills database lets us say exactly *why* a candidate matched
("found 'Python', 'SQL', 'Docker' in resume") rather than a black-box
score. This mirrors how production ATS / HR-tech tools actually work.

The list is organized by category and can be extended easily by adding
new entries -- no retraining required.
"""

SKILLS_DB = {
    "programming_languages": [
        "python", "java", "c++", "c#", "javascript", "typescript", "go", "golang",
        "ruby", "php", "swift", "kotlin", "r", "scala", "rust", "matlab", "perl",
        "c", "sql", "bash", "shell scripting", "vba"
    ],
    "web_development": [
        "html", "css", "react", "react.js", "angular", "vue", "vue.js", "node.js",
        "nodejs", "express.js", "django", "flask", "fastapi", "spring boot",
        "asp.net", "next.js", "redux", "bootstrap", "tailwind css", "rest api",
        "graphql", "webpack", "jquery"
    ],
    "data_science_ml": [
        "machine learning", "deep learning", "natural language processing", "nlp",
        "computer vision", "data analysis", "data visualization", "data mining",
        "statistics", "predictive modeling", "neural networks", "reinforcement learning",
        "scikit-learn", "tensorflow", "pytorch", "keras", "pandas", "numpy",
        "matplotlib", "seaborn", "opencv", "spacy", "nltk", "xgboost", "lightgbm",
        "hugging face", "transformers", "llm", "generative ai", "feature engineering"
    ],
    "databases": [
        "mysql", "postgresql", "mongodb", "sqlite", "oracle", "redis", "cassandra",
        "dynamodb", "elasticsearch", "firebase", "ms sql server", "mariadb",
        "data warehousing", "etl", "snowflake", "bigquery"
    ],
    "cloud_devops": [
        "aws", "azure", "gcp", "google cloud", "docker", "kubernetes", "jenkins",
        "ci/cd", "terraform", "ansible", "git", "github", "gitlab", "linux",
        "devops", "microservices", "serverless", "cloudformation", "nginx",
        "amazon web services"
    ],
    "project_management": [
        "agile", "scrum", "kanban", "jira", "confluence", "project management",
        "product management", "stakeholder management", "risk management",
        "pmp", "waterfall", "trello", "asana", "sprint planning"
    ],
    "business_analytics": [
        "excel", "power bi", "tableau", "looker", "google analytics", "spss",
        "sap", "salesforce", "erp", "business intelligence", "financial modeling",
        "forecasting", "budgeting", "kpi reporting"
    ],
    "soft_skills": [
        "communication", "leadership", "teamwork", "problem solving",
        "critical thinking", "time management", "collaboration", "adaptability",
        "creativity", "negotiation", "presentation skills", "mentoring",
        "decision making", "conflict resolution"
    ],
    "design": [
        "figma", "adobe photoshop", "adobe illustrator", "ui/ux", "ui design",
        "ux design", "sketch", "adobe xd", "wireframing", "prototyping",
        "graphic design", "canva"
    ],
    "mobile_dev": [
        "android", "ios", "react native", "flutter", "swift ui", "xamarin",
        "mobile app development"
    ],
    "testing_qa": [
        "selenium", "unit testing", "test automation", "pytest", "junit",
        "manual testing", "quality assurance", "tdd", "cypress", "postman"
    ],
    "marketing": [
        "seo", "sem", "content marketing", "social media marketing",
        "email marketing", "digital marketing", "google ads", "facebook ads",
        "brand management", "market research", "copywriting"
    ],
}

# Flat lookup set for fast membership checks
ALL_SKILLS = sorted({skill for category in SKILLS_DB.values() for skill in category})

# Map each skill -> category, for grouped reporting
SKILL_TO_CATEGORY = {
    skill: category
    for category, skills in SKILLS_DB.items()
    for skill in skills
}


def get_all_skills():
    """Return the flat list of all known skills."""
    return ALL_SKILLS


def get_category(skill: str) -> str:
    """Return the category a skill belongs to."""
    return SKILL_TO_CATEGORY.get(skill.lower(), "other")


# Synonym groups: alternate phrasings that should be treated as ONE skill
# when computing overlap, so a candidate isn't penalized (or over-credited)
# just because a JD/resume uses a different wording for the same thing.
SKILL_SYNONYMS = {
    "nlp": "natural language processing",
    "nodejs": "node.js",
    "react.js": "react",
    "golang": "go",
    "google cloud": "gcp",
    "amazon web services": "aws",
    "ui design": "ui/ux",
    "ux design": "ui/ux",
}


def normalize_skill(skill: str) -> str:
    """Collapse known synonyms to a single canonical skill name."""
    skill = skill.lower()
    return SKILL_SYNONYMS.get(skill, skill)
