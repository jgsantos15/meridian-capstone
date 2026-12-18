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
   Estimates (2019-2023), via the Census Data API.
   URL: https://www.census.gov/data/developers/guidance/api-user-guide.html
   Date: 2026-12-18
   Exact request (key redacted):
   `https://api.census.gov/data/2023/acs/acs5?get=NAME,B01003_001E,B19013_001E&for=county:*&in=state:06&key=KEY`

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
   ($87,760) with table B19013 on data.census.gov ($87,760). They match.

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
   I compared California's September 2026 unemployment rate in the CSV
   (5.1%) with the same BLS series on data.bls.gov (5.1%). They match.
   October 2025 is missing for both places because of the 2025
   government shutdown.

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

3. Why did this method fit this data?
   The data is only published as a table on a web page, with no API, so
   a scraper was the way to get it. Firecrawl turned the page into clean
   text the agent could save as a CSV.

4. Did the rows pass through your agent on the way to the file?
   Yes. Firecrawl returned the page content to the agent, and the agent
   pulled out the table and wrote the CSV.

5. What did you compare to check the data, and what were the two
   values?
   I compared Apple's revenue in the CSV ($391,035 million) with "Total
   net sales" in Apple's 10-K for fiscal 2024 on SEC EDGAR ($391,035
   million). They match.

   ## A source I checked

Company: Apple, a company I would apply to.

Source: Apple's annual report (Form 10-K) on SEC EDGAR,
https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=AAPL&type=10-K

Decision: I would use this source. It comes from Apple itself, the
numbers are audited, and companies are legally required to file it
with the SEC, so it is the original source for Apple's financials.
Sites like Wikipedia or Statista copy their numbers from filings like
this one, so I would only use them to find a figure, then check it
against the 10-K.

## Which method first

If I had a new data question, I'd go with the API first. It pulls
straight from the source, and I can just re-run the script and get the
same data again. If I only needed a couple of numbers fast, I'd use a
connector like USAFacts instead. One call got me 24 months for two
places, no code, no key. I'd only scrape a website if there was no
other option, because a web page is usually copying its numbers from
somewhere else and could be wrong or change at any time. The biggest
thing I learned was that my Census key got rejected even though it
looked totally fine, so setup can break for reasons you can't see and
it's worth testing early. Before I trust any pull, I'd check at least
one number against the original source, like I did with LA County's
income on data.census.gov.

## Key check

`workshop-03/pulls/check_key.py` loaded `CENSUS_API_KEY` from `.env` and, without ever printing it, searched Git-tracked files, untracked non-ignored files, and every blob in the full Git history for that value — no match in any of the three.

