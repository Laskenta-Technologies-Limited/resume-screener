from pathlib import Path

from screener import Job, Screener, anonymise, extract_skills, load_resumes, parse_resume
from screener.__main__ import main

ROOT = Path(__file__).resolve().parent.parent / "samples"


def test_skill_extraction_aliases():
    skills = extract_skills("Built dashboards in PowerBI, used sklearn and Postgres, CI/CD with GitHub Actions. Java dev.")
    assert {"power bi", "scikit-learn", "postgresql", "ci/cd", "git", "java"} <= skills
    assert "javascript" not in extract_skills("Java and Kotlin")
    assert "r" not in extract_skills("Our team works remotely")


def test_parse_resume_fields():
    r = parse_resume((ROOT / "resumes" / "amaka_obi.txt").read_text(), "amaka")
    assert r.email == "amaka.obi@example.com"
    assert r.years_experience == 5
    assert r.education == "bachelors"
    assert {"sql", "python", "pandas", "power bi"} <= r.skills


def test_years_from_date_ranges():
    r = parse_resume("Role A (2018 - 2020)\nRole B (2019 - 2022)\nRole C 2023 to 2024", "x")
    assert r.years_experience == 5  # 2018-2022 merged, plus 2023-2024


def test_anonymise_removes_identity():
    text = "Jane Doe\njane@x.com 08031234567\nShe is married. Date of birth: 1990\nSkills: SQL"
    out = anonymise(text)
    assert "Jane" not in out and "jane@x.com" not in out and "0803" not in out
    assert "married" not in out and "1990" not in out and "SQL" in out


def test_job_parsing():
    job = Job.from_text((ROOT / "jobs" / "data_analyst.md").read_text())
    assert job.title.startswith("Data Analyst")
    assert {"sql", "python", "pandas", "power bi", "tableau", "statistics", "communication"} <= job.required_skills
    assert {"machine learning", "etl", "aws"} <= job.nice_skills
    assert job.min_years == 3 and job.min_education == "bachelors"


def test_ranking_is_sensible():
    job = Job.from_text((ROOT / "jobs" / "data_analyst.md").read_text())
    ranked = Screener(job).score_all(load_resumes(ROOT / "resumes"))
    names = [m.candidate for m in ranked]
    assert names[0] in ("amaka_obi", "zainab_musa")
    assert names.index("grace_etim") > names.index("zainab_musa")
    assert all(0 <= m.score <= 100 for m in ranked)
    top = ranked[0]
    assert top.matched_required and isinstance(top.breakdown, dict)


def test_cli(tmp_path, capsys):
    out = tmp_path / "rank.csv"
    assert main(["--job", str(ROOT / "jobs" / "data_analyst.md"), "--resumes", str(ROOT / "resumes"), "--csv", str(out)]) == 0
    assert out.read_text().count("\n") == 6
    assert "Required skills" in capsys.readouterr().out
