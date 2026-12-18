# Sources

## Think first

Fill in each blank yourself, in plain words, before you look at the
request. Your agent leaves this section alone.

Section 2, the Census API. The request must name:

- the dataset and year: ACS 5-year estimates, latest year available
- the fields: total population and median household income
- the places: all 58 California counties
- who is asking: me, using my own Census API key

Section 3, the USAFacts connector. You expect the request to name:

- the source: the agency that produces the data (BLS), not USAFacts itself
- the places: California and the United States
- the years: the last 24 months, monthly

## Template

Leave this template as it is. Each source note is a copy of it, added
under "Source notes".

1. Which method did the pull use?
2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?
3. Why did this method fit this data?
4. Did the rows pass through your agent on the way to the file?
5. What did you compare to check the data, and what were the two
   values?

## Source notes

### Census API pull — California county population & income

1. Which method did the pull use?
   The Census Data API, called from a Python script
   (`workshop-03/pulls/census_counties.py`).

2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?
   Source: U.S. Census Bureau, American Community Survey 5-Year
   Estimates (2020-2024, the most recent release), via the Census Data API.
   URL: https://www.census.gov/data/developers/guidance/api-user-guide.html
   Date: 2026-12-18
   Exact request (key redacted):
   `https://api.census.gov/data/2024/acs/acs5?get=NAME,B01003_001E,B19013_001E&for=county:*&in=state:06&key=KEY`

3. Why did this method fit this data?
   The Census has an official API, so one Python script could pull all
   58 counties in a single request, and anyone can re-run it to get the
   same data.

4. Did the rows pass through your agent on the way to the file?
   No. The Python script got the data from Census and wrote it straight
   to the CSV. The agent only wrote and ran the script.

5. What did you compare to check the data, and what were the two
   values?
   I compared Los Angeles County's median household income in the CSV
   ($90,112) with table B19013, ACS 5-year 2024, on data.census.gov
   ($90,112). They match.

### USAFacts MCP connector pull — CA & US monthly unemployment rate

1. Which method did the pull use?
   The usafacts MCP connector only, calling the `bls` source's
   `searchSeries` and `getSeriesData` tools.

2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?
   Source: U.S. Bureau of Labor Statistics (BLS) — Current Population
   Survey (national rate) and Local Area Unemployment Statistics
   (California rate), accessed via the usafacts MCP connector.
   Citation public URL:
   `https://data.bls.gov/pdq/SurveyOutputServlet?series_id=LNS14000000&series_id=LASST060000000000003&years_option=specific_years&from_year=2024&to_year=2026`
   Date: 2026-12-18
   Exact tool arguments used:
   - `searchSeries` — `{"query": "California unemployment rate", "survey": "la"}`
   - `getSeriesData` — `{"seriesid": ["LNS14000000", "LASST060000000000003"], "startyear": "2024", "endyear": "2026", "catalog": true}`

3. Why did this method fit this data?
   USAFacts has an MCP connector that serves official BLS unemployment
   series, so the agent could request both places and all 24 months in
   one tool call, and the arguments can be repeated exactly.

4. Did the rows pass through your agent on the way to the file?
   Yes. The connector returned the rows to the agent, and the agent
   wrote them into the CSV.

5. What did you compare to check the data, and what were the two
   values?
   I checked the whole California column (Dec 2024 to Nov 2026) against
   the same BLS series on data.bls.gov
   (https://data.bls.gov/timeseries/LASST060000000000003). All 23 months
   with values match. For example, September 2026 is 5.1% in the CSV and
   5.1% on BLS. October 2025 has no value in either place because BLS
   didn't publish it during the 2025 lapse in appropriations (the
   government shutdown), which the BLS page footnotes with an X.
   November 2026 is marked preliminary.

### Firecrawl MCP connector pull — largest US companies by revenue

1. Which method did the pull use?
   The firecrawl MCP connector only, calling `firecrawl_scrape` on the
   Wikipedia page.

2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?
   Source: Wikipedia, "List of largest companies in the United States
   by revenue" (first table — the 100 largest public companies).
   Page URL: https://en.wikipedia.org/wiki/List_of_largest_companies_in_the_United_States_by_revenue
   Date: 2026-12-18
   Exact tool arguments used:
   `firecrawl_scrape({"url": "https://en.wikipedia.org/wiki/List_of_largest_companies_in_the_United_States_by_revenue", "formats": ["markdown"], "onlyMainContent": true})`
   Tool called: `firecrawl_scrape` (one call, one page).
   Credits used: 1 (a basic markdown scrape costs 1 credit per page).

3. Why did this method fit this data?
   The data is only published as a table on a web page, with no API, so
   a scraper was the way to get it. Firecrawl turned the page into clean
   text the agent could save as a CSV.

4. Did the rows pass through your agent on the way to the file?
   Yes. Firecrawl returned the page content to the agent, and the agent
   pulled out the table and wrote the CSV.

5. What did you compare to check the data, and what were the two
   values?
   First I scanned the whole revenue column: all 100 rows have a number,
   ranks run 1 to 100, and revenue goes down in order from Walmart
   ($680,985 million) to rank 100 ($45,043 million). Then I checked one
   value against the original filing, picking a company that isn't a
   bank or insurer: Apple's revenue in the CSV ($391,035 million) vs.
   "Total net sales" in Apple's 10-K for fiscal 2024 on SEC EDGAR
   ($391,035 million). They match.

## A source I checked

Company: Apple, a company I would apply to.

Data I need: what Apple pays data analysts (job title, location, and
yearly wage).

Question it answers: what salary should I expect, and ask for, if I
apply for a data analyst job at Apple?

Place 1 (found on catalog.data.gov): the Department of Labor's Office
of Foreign Labor Certification (OFLC) LCA disclosure data.
- URL: https://catalog.data.gov/dataset/office-of-foreign-labor-certification-oflc-case-disclosure-data
  (files at https://www.dol.gov/agencies/eta/foreign-labor/performance)
- Form: one big Excel (.xlsx) file per fiscal year, one row per
  application, with employer, job title, worksite and offered wage.
- Origin: employers file these Labor Condition Applications with the
  Department of Labor for H-1B workers, so Apple itself reports the
  wage.

Place 2 (agent web search): Levels.fyi, Apple data analyst salaries.
- URL: https://www.levels.fyi/companies/apple/salaries/data-analyst
- Form: a web page with summary pay by level (base, stock, bonus).
- Origin: salaries that employees submit themselves, about 31 for
  this role in the US.

Decision: I would use the DOL LCA data. It is the original source,
it comes from Apple's own filings, and it covers thousands of jobs.
What it misses: it only covers H-1B jobs, and it shows the offered
base wage, not stock or bonus. I would use Levels.fyi only as a
cross-check for total pay, since it is self-reported and a small
sample. No data was pulled in this step.

## Which method first

The data I want is what Apple pays data analysts, and the best source
is the Department of Labor's LCA disclosure data, since Apple files
those wages itself. It comes as one huge Excel file per year, so I'd
go with the same method as the Census pull first: a Python script
that downloads the file, keeps only Apple's data analyst rows, and
saves a CSV. There's no connector for it, and scraping makes no
sense when the agency already gives you the file. To check it, I'd
pick one row and look it up on DOL's own files, then see if the range
lines up with Levels.fyi. What can't go through my agent is the full
file. It's hundreds of thousands of rows, way too big to pass through
the agent without mistakes, so the script should read it directly and
the agent should only see the counts and a few sample rows. The data
is public and DOL already strips out personal info, so privacy isn't
the issue here, size is.

## Key check

`workshop-03/pulls/check_key.py` loaded `CENSUS_API_KEY` from `.env` and, without ever printing it, searched Git-tracked files, untracked non-ignored files, and every blob in the full Git history for that value — no match in any of the three.

