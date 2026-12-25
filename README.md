# resume-screener

![tests](https://github.com/Laskenta-Technologies-Limited/resume-screener/actions/workflows/ci.yml/badge.svg)
![python](https://img.shields.io/badge/python-3.10%2B-blue)
![license](https://img.shields.io/badge/license-MIT-green)

Rank a folder of resumes against a job description in seconds, with a clear explanation for every score. Built to help small HR teams and recruiters shortlist faster, without a black box and without sending candidate data to a third party.

Built by [Laskenta Technologies Limited](https://laskentatech.pro).

## How a score is built

| Component | Weight | What it measures |
|---|---|---|
| Required skills | 45% | share of the job's must have skills found in the resume |
| Nice to have skills | 15% | share of the bonus skills found |
| Text similarity | 25% | TF IDF cosine similarity between resume and job description |
| Experience | 10% | years of experience compared with the job's minimum |
| Education | 5% | meets the stated minimum level |

Every result lists matched skills, missing skills and plain language notes such as "1 years experience, job asks for 3". Weights are configurable.

## Fairer by default

Before text similarity is computed, resumes are **anonymised**: the name line, emails, phone numbers, gendered words and fields such as date of birth, marital status, religion and state of origin are removed. Scores are meant to support human judgement, never to replace it.

## Quick start

```bash
git clone https://github.com/Laskenta-Technologies-Limited/resume-screener.git
cd resume-screener
pip install -r requirements.txt
python -m screener --job samples/jobs/data_analyst.md --resumes samples/resumes --csv ranking.csv
```

```
Job: Data Analyst, Fintech (Lagos, hybrid)
Required skills: communication, data cleaning, data visualization, pandas, power bi or tableau, python, sql, statistics
Minimum experience: 3 years

1. amaka_obi               92.5  required 8/8  5 yrs  bachelors
2. zainab_musa             65.4  required 6/8  7 yrs  bachelors
     - missing: data visualization, pandas
3. tunde_bakare            33.8  required 1/8  5 yrs  masters
...
```

PDF and Word resumes work too after `pip install pypdf python-docx`.

## Writing the job description

Put must have skills under a heading that contains **Requirements** or **Must have**, and bonus skills under **Nice to have**, **Preferred** or **Bonus**. A line such as `Power BI or Tableau` becomes one requirement that either skill satisfies. Mention the minimum years (for example `3+ years`) and the education level (BSc, MSc, HND).

## Python API

```python
from screener import Job, Screener, load_resumes

job = Job.from_text(open("job.md").read())
matches = Screener(job, weights={"required_skills": 0.6, "nice_skills": 0.1, "similarity": 0.2,
                                 "experience": 0.1, "education": 0.0}).score_all(load_resumes("resumes/"))
for m in matches[:5]:
    print(m.candidate, m.score, m.missing_required)
```

## Extend the skill list

`screener/skills.py` holds about 60 skills with aliases (for example `sklearn` maps to `scikit-learn`, `PowerBI` to `power bi`). Add your industry's skills in the same format.

## Tests

```bash
pip install pytest
pytest -q
```

## Want an AI hiring assistant for your company?

Laskenta Technologies builds custom AI agents for HR, customer support and operations. support@laskentatech.pro

## License

MIT, Copyright 2026 Laskenta Technologies Limited. Star the repo if it saves your recruiters time.
