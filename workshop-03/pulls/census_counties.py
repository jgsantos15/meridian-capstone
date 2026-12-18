"""Pull total population and median household income for every county in
California from the most recent ACS 5-year dataset (Census Data API).

Source: U.S. Census Bureau, Census Data API
Dataset: American Community Survey 5-Year Estimates, Detailed Tables
Docs:    https://www.census.gov/data/developers/guidance/api-user-guide.html
Vintage: 2023 (covers the 2019-2023 5-year period). The 2024 vintage
         (2020-2024) returned "Invalid Key" for this key even though the
         key works in the browser, so this pull uses 2023 instead.

Variables:
    NAME         - geography name
    B01003_001E  - total population (table B01003)
    B19013_001E  - median household income, past 12 months (table B19013)

Geography: all counties (for=county:*) within California (in=state:06).

Requires CENSUS_API_KEY in a .env file at the repo root. The key is read
from the environment only -- it is never printed, logged, or written to
any output file.
"""

import csv
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

YEAR = 2023
DATASET = "acs/acs5"
STATE_FIPS = "06"  # California
VARIABLES = ["NAME", "B01003_001E", "B19013_001E"]

REPO_ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = REPO_ROOT / ".env"
OUT_PATH = REPO_ROOT / "workshop-03" / "data" / "census_counties.csv"

BASE_URL = f"https://api.census.gov/data/{YEAR}/{DATASET}"


def redact(url: str, key: str) -> str:
    """Return url with the API key value replaced by KEY, for safe display."""
    return url.replace(key, "KEY") if key else url


def main() -> int:
    load_dotenv(ENV_PATH)
    api_key = os.environ.get("CENSUS_API_KEY", "").strip()
    if not api_key:
        print("CENSUS_API_KEY is not set in .env. Stopping.", file=sys.stderr)
        return 1

    params = {
        "get": ",".join(VARIABLES),
        "for": "county:*",
        "in": f"state:{STATE_FIPS}",
        "key": api_key,
    }

    request = requests.Request("GET", BASE_URL, params=params)
    prepared = request.prepare()
    display_url = redact(prepared.url, api_key)
    print(f"Request: {display_url}")

    response = requests.get(BASE_URL, params=params, timeout=30)
    response.raise_for_status()
    rows = response.json()

    if not rows or len(rows) < 2:
        print("The Census API returned no data rows.")
        return 0

    header, data_rows = rows[0], rows[1:]
    name_i = header.index("NAME")
    pop_i = header.index("B01003_001E")
    income_i = header.index("B19013_001E")
    state_i = header.index("state")
    county_i = header.index("county")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUT_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["state", "county", "name", "total_population", "median_household_income", "year"]
        )
        for row in data_rows:
            writer.writerow(
                [
                    row[state_i],
                    row[county_i],
                    row[name_i],
                    row[pop_i],
                    row[income_i],
                    YEAR,
                ]
            )

    print(f"Wrote {len(data_rows)} rows to {OUT_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
