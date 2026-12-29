"""Monitor public ATS boards and export delivered jobs to the working directory."""

import csv
import json
import os
from pathlib import Path

import requests

ENDPOINT = "https://api.apify.com/v2/acts/signalstack-io~ats-jobs-scraper/run-sync-get-dataset-items"

# Watchlist mode. Keep this key across runs to compare against the first silent baseline.
ACTOR_INPUT = {
    "companyUrlsOrSlugs": ["greenhouse:stripe", "lever:palantir", "ashby:ashby"],
    "keywords": ["engineer", "account executive"],
    "excludeKeywords": ["intern"],
    "onlyNew": True,
    "emitOnFirstRun": False,
    "stateStoreName": "ats-jobs-monitor-state",
    "stateKey": "python-hiring-signals",
    "maxResults": 100,
}

# For a one-off search across the built-in catalog, uncomment the next line.
# ACTOR_INPUT.update(companyUrlsOrSlugs=[], onlyNew=False, postedWithinHours=24)


def fetch_jobs() -> list[dict]:
    token = os.getenv("APIFY_TOKEN", "").strip()
    if not token:
        raise SystemExit("Set APIFY_TOKEN before running this example.")

    try:
        response = requests.post(
            ENDPOINT,
            headers={"Authorization": f"Bearer {token}"},
            json=ACTOR_INPUT,
            timeout=(10, 310),
            allow_redirects=False,
        )
    except requests.RequestException:
        raise SystemExit("Request failed or timed out. Check Apify Console before retrying.") from None

    if not 200 <= response.status_code < 300:
        raise SystemExit(f"Apify returned HTTP {response.status_code}. Check Apify Console before retrying.")

    try:
        jobs = response.json()
    except ValueError:
        raise SystemExit("Apify returned invalid JSON. Check the run in Apify Console.") from None
    if not isinstance(jobs, list) or any(not isinstance(job, dict) for job in jobs):
        raise SystemExit("Expected a JSON array of jobs from Apify.")
    return jobs


def csv_cell(value):
    if isinstance(value, (list, dict)):
        return json.dumps(value, ensure_ascii=False)
    # Escape formula-like text for spreadsheet readers. JSON keeps the original values.
    if isinstance(value, str) and (
        value.lstrip().startswith(("=", "+", "-", "@")) or value.startswith(("\t", "\r", "\n"))
    ):
        return "'" + value
    return value


def main() -> None:
    jobs = fetch_jobs()
    Path("jobs_output.json").write_text(json.dumps(jobs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Keep a usable header on quiet days and retain fields found only in later records.
    columns = dict.fromkeys(["jobKey", "title", "companyName", "locations", "applyUrl"])
    for job in jobs:
        columns.update(dict.fromkeys(job))
    with Path("jobs_output.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(csv_cell(key) for key in columns)
        for job in jobs:
            writer.writerow(csv_cell(job.get(key)) for key in columns)
    print(f"Matched jobs: {len(jobs)}. Saved jobs_output.json and jobs_output.csv.")


if __name__ == "__main__":
    try:
        main()
    except OSError as exc:
        raise SystemExit(f"Could not save jobs: {exc}") from None
