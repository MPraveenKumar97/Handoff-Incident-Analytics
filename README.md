# Handoff | IT incident analytics

**When should a support lead check who owns a ticket?** This project follows 24,918 incidents across 141,712 ServiceNow updates and tests whether repeated reassignments can identify cases that need attention.

[Project report](reports/Handoff-Report.pdf) · [Power BI preview](reports/Handoff-Preview.pdf) · [Offline demo file](docs/index.html) · [SQL](analysis.sql) · [Python](build.py) · [Data source](https://doi.org/10.24432/C57S4H)

![Offline dashboard showing median resolution times and the share over 24 hours across four reassignment groups](reports/dashboard.png)

## Explore the results

Download the repository ZIP, extract it and open **docs/index.html** in a browser. The HTML file works offline and includes the prepared data. Choose a priority, change the target or export the selection. The image above shows this browser demo. The editable Power BI report is a separate three-page analysis.

<details>
<summary><strong>Do reassigned incidents take longer?</strong></summary>

| Final reassignments | Tickets | Missing times | Median resolution | Over 24 hours |
|---|---:|---:|---:|---:|
| 0 | 13,549 | 1,546 | 0.68 h | 26.9% |
| 1 | 6,238 | 10 | 42.05 h | 58.5% |
| 2 | 2,283 | 0 | 102.97 h | 78.5% |
| 3+ | 2,848 | 0 | 191.83 h | 92.1% |

Try selecting **3 - Moderate** to compare tickets within the largest priority group. The median still rises across groups. Complex cases may need more specialists, and longer cases allow more opportunities for transfers. The data cannot establish causation.

[See the summary table](output/handoffs.csv)
</details>

<details>
<summary><strong>How do missing times affect the comparison?</strong></summary>

Only 23,362 incidents have a resolution time. Of the 1,556 missing times, 1,546 occur in the zero-reassignment group. Switch the demo to **Time to closure** for a check across all tickets. The same ordering persists, although closure includes administrative delays.
</details>

<details>
<summary><strong>Could a lead use the rule to catch every late case?</strong></summary>

The first open or waiting update with at least two reassignments in the first 24 hours triggered a review. The rule flagged 2,450 incidents. Five flags coincided with resolution to the recorded minute. Of 2,445 scored flags, 1,823 (74.6%) exceeded 24 hours. These represent only 16.1% of the 11,290 known late cases.

A lead could pilot the queue alongside existing age and priority checks. The 24-hour target is illustrative. This historical replay did not route live incidents or measure cost savings.

[Review queue](output/review_queue.csv) · [Later outcomes](output/rule_audit.csv)
</details>

## Open the Power BI project

Keep the entire **powerbi** folder together. Open [Handoff.pbip](powerbi/Handoff.pbip) in a recent Power BI Desktop for Windows and select **Home → Refresh**. Check for 24,918 tickets and 22.1 hours median resolution. Explore Service overview, Reassignment analysis and Early review. Use Save As to create a PBIX copy if desired.

The seven tables use embedded Power Query data, with five relationships and [20 DAX measures](powerbi/Measures.txt). The first two pages use an adjustable target. The early review rule always uses 24 hours. Refresh reloads the embedded snapshot. Editing a CSV does not change it. The PDF preview is a separate illustration. Desktop rendering, refresh and DAX execution remain unverified.

## Rebuild from source

From the repository root on Windows with Python 3.12 installed, run the following in PowerShell.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

The script regenerates the extract, local database, CSVs and offline demo, then checks the results. It overwrites matching generated outputs. It leaves the Power BI project and PDF reports unchanged.

| Step | Files and purpose |
|---|---|
| 1. Extract | [extract.py](extract.py) reads the [original UCI ZIP](data/source.zip) and retains [12 event fields](data/events.csv.gz). |
| 2. Prepare | [build.py](build.py) parses day-first dates in pandas and loads SQLite. |
| 3. Query | [analysis.sql](analysis.sql) ranks events, creates one [row per incident](output/incidents.csv) and builds the review queue. |
| 4. Display | [HTML template](dashboard.template.html) receives the prepared data. [snapshot.py](snapshot.py) joins flags and outcomes into the [Power BI snapshot](output/IncidentSnapshot.csv). |
| 5. Verify | [verify.py](verify.py) checks counts, durations, flag timing, outcome totals and equality with the embedded incident table. |

To explore SQL without Python, extract [analysis.sqlite3.zip](data/analysis.sqlite3.zip), open the database in a SQLite client and run [the sample queries](explore.sql). See the [data dictionary](data/Dictionary.md) for definitions.

## Source and credits

Amaral, C., Fantinato, M., & Peres, S. (2018). [Incident management process enriched event log](https://doi.org/10.24432/C57S4H). UCI Machine Learning Repository. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The original archive contains anonymised ServiceNow data. Changes include field selection, missing-value handling, timestamp conversion, aggregation and derived flags.

Personal portfolio project developed with AI assistance. The analysis uses SQL rules and descriptive statistics.
