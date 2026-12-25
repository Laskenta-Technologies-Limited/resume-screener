"""python -m screener --job samples/jobs/data_analyst.md --resumes samples/resumes --csv ranking.csv"""

import argparse
import csv
import sys
from pathlib import Path

from .matcher import Job, Screener, load_resumes


def main(argv=None):
    parser = argparse.ArgumentParser(prog="screener", description="Rank resumes against a job description.")
    parser.add_argument("--job", required=True, type=Path)
    parser.add_argument("--resumes", required=True, type=Path, help="folder of .txt, .md, .pdf or .docx files")
    parser.add_argument("--csv", type=Path, help="save the ranking as CSV")
    parser.add_argument("--top", type=int, default=0, help="show only the top N")
    parser.add_argument("--no-anonymise", action="store_true")
    args = parser.parse_args(argv)

    job = Job.from_text(args.job.read_text(encoding="utf-8"))
    print(f"Job: {job.title}")
    print(f"Required skills: {', '.join(sorted(' or '.join(sorted(g)) for g in job.required_groups))}")
    if job.nice_skills:
        print(f"Nice to have:    {', '.join(sorted(job.nice_skills))}")
    print(f"Minimum experience: {job.min_years:g} years\n")

    matches = Screener(job, anonymise_text=not args.no_anonymise).score_all(load_resumes(args.resumes))
    if args.top:
        matches = matches[: args.top]
    for rank, m in enumerate(matches, 1):
        print(f"{rank}. {m.candidate:<22} {m.score:5.1f}  required {len(m.matched_required)}/"
              f"{len(m.matched_required) + len(m.missing_required)}  {m.years_experience:g} yrs  {m.education}")
        for note in m.notes:
            print(f"     - {note}")
    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["rank", "candidate", "score", "matched_required", "missing_required", "matched_nice",
                        "years_experience", "education", "email"])
            for rank, m in enumerate(matches, 1):
                w.writerow([rank, m.candidate, m.score, "; ".join(m.matched_required), "; ".join(m.missing_required),
                            "; ".join(m.matched_nice), m.years_experience, m.education, m.email or ""])
        print(f"\nSaved {args.csv}")
    print("\nScores support human judgement. Always review candidates yourself before deciding.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
