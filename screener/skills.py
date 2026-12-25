"""Skill taxonomy with aliases. Extend SKILLS to fit your industry."""

from __future__ import annotations

import re

SKILLS = {
    # programming
    "python": ["python", "python3"],
    "java": ["java"],
    "javascript": ["javascript", "js", "es6"],
    "typescript": ["typescript", "ts"],
    "php": ["php"],
    "c++": ["c++", "cpp"],
    "c#": ["c#", "csharp", ".net", "dotnet"],
    "go": ["golang"],
    "rust": ["rust"],
    "kotlin": ["kotlin"],
    "swift": ["swift"],
    "dart": ["dart"],
    "r": ["r programming", "rstudio", " r "],
    "sql": ["sql", "t-sql", "pl/sql"],
    # data and ml
    "pandas": ["pandas"],
    "numpy": ["numpy"],
    "scikit-learn": ["scikit-learn", "sklearn", "scikit learn"],
    "tensorflow": ["tensorflow", "keras"],
    "pytorch": ["pytorch", "torch"],
    "machine learning": ["machine learning", "ml models", "predictive modelling", "predictive modeling"],
    "deep learning": ["deep learning", "neural networks", "cnn", "rnn", "transformers"],
    "nlp": ["nlp", "natural language processing", "text classification", "bert"],
    "computer vision": ["computer vision", "image classification", "opencv", "object detection"],
    "llm": ["llm", "large language models", "gpt", "prompt engineering", "rag", "langchain"],
    "statistics": ["statistics", "statistical analysis", "hypothesis testing", "regression analysis", "a/b testing"],
    "data cleaning": ["data cleaning", "data wrangling", "data preparation", "data cleansing"],
    "data visualization": ["data visualization", "data visualisation", "matplotlib", "seaborn", "plotly"],
    "excel": ["excel", "spreadsheets", "vlookup", "pivot tables"],
    "power bi": ["power bi", "powerbi", "dax"],
    "tableau": ["tableau"],
    "etl": ["etl", "data pipelines", "airflow", "data engineering"],
    "spark": ["spark", "pyspark"],
    # web and mobile
    "react": ["react", "reactjs", "react.js", "next.js", "nextjs"],
    "vue": ["vue", "vuejs", "nuxt"],
    "angular": ["angular"],
    "node.js": ["node.js", "nodejs", "node", "express"],
    "django": ["django"],
    "flask": ["flask"],
    "fastapi": ["fastapi"],
    "laravel": ["laravel"],
    "flutter": ["flutter"],
    "react native": ["react native"],
    "html/css": ["html", "css", "tailwind", "bootstrap"],
    "rest api": ["rest api", "restful", "rest apis", "api development"],
    "graphql": ["graphql"],
    # infrastructure
    "docker": ["docker", "containers"],
    "kubernetes": ["kubernetes", "k8s"],
    "aws": ["aws", "amazon web services", "ec2", "s3", "lambda"],
    "azure": ["azure"],
    "gcp": ["gcp", "google cloud", "bigquery"],
    "linux": ["linux", "ubuntu", "bash"],
    "git": ["git", "github", "gitlab", "version control"],
    "ci/cd": ["ci/cd", "github actions", "jenkins", "continuous integration"],
    "postgresql": ["postgresql", "postgres"],
    "mysql": ["mysql", "mariadb"],
    "mongodb": ["mongodb", "mongo"],
    "redis": ["redis"],
    # soft and business
    "communication": ["communication", "presentation skills", "stakeholder management"],
    "leadership": ["leadership", "team lead", "mentoring", "managed a team"],
    "project management": ["project management", "agile", "scrum", "jira"],
    "problem solving": ["problem solving", "analytical thinking", "critical thinking"],
}

_PATTERNS = {
    skill: re.compile("|".join(
        (r"(?<![a-z0-9+#.])" + re.escape(a.strip()) + r"(?![a-z0-9+#])") if a.strip() == a else re.escape(a)
        for a in aliases), re.IGNORECASE)
    for skill, aliases in SKILLS.items()
}


def extract_skills(text: str) -> set[str]:
    padded = f" {text.lower()} "
    return {skill for skill, pattern in _PATTERNS.items() if pattern.search(padded)}
