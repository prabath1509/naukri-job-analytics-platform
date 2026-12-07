\# Technical Architecture



\## 1. Overview



The Naukri Job Analytics Platform is a Python-based job data collection, processing, analytics, and visualization application.



It collects job listings from multiple recruitment platforms, standardizes and enriches the collected records, performs data quality checks, generates analytical datasets, and stores the processed job records in CSV and SQLite formats.



The Streamlit application provides two main capabilities:



\- Job Analytics Dashboard

\- Resume Intelligence, including ATS checking and job matching



\## 2. High-Level Architecture



```text

&#x20;             JOB DATA SOURCES

&#x20;                    |

&#x20;                    v

&#x20;         DATA COLLECTION \& SCRAPING

&#x20;                    |

&#x20;                    v

&#x20;         DATA CLEANING \& ENRICHMENT

&#x20;                    |

&#x20;                    v

&#x20;         DEDUPLICATION \& RELEVANCE

&#x20;                    |

&#x20;                    v

&#x20;            ANALYTICS GENERATION

&#x20;                    |

&#x20;         +----------+----------+

&#x20;         |          |          |

&#x20;         v          v          v

&#x20;       Skills    Companies  Locations

&#x20;         |          |          |

&#x20;         +----------+----------+

&#x20;                    |

&#x20;                    v

&#x20;         PUBLICATION QUALITY GATE

&#x20;                    |

&#x20;                    v

&#x20;              DATA STORAGE

&#x20;               /        \\

&#x20;              v          v

&#x20;         CSV SNAPSHOTS  SQLITE

&#x20;               \\        /

&#x20;                \\      /

&#x20;                 v    v

&#x20;            STREAMLIT APP

&#x20;                 |

&#x20;         +-------+--------+

&#x20;         |                |

&#x20;         v                v

&#x20;     JOB ANALYTICS   RESUME INTELLIGENCE

```



\## 3. Data Collection Layer



The scraper layer contains integrations for five job sources:



\- Naukri

\- Greenhouse

\- Lever

\- Workday

\- SmartRecruiters



The collection pipeline uses keyword-based job searches and source-specific scraper modules.



The configured search keywords include Data Analyst, Business Analyst, Data Scientist, Machine Learning, Power BI, SQL, Python, Tableau, Data Engineer, Analytics, Reporting Analyst, Business Intelligence, ETL, and BI Developer.



The source integrations are implemented in the `scraper/` directory.



The presence of an integration in the codebase does not necessarily mean that it contributes records to every dataset snapshot.



\## 4. Data Cleaning and Enrichment



The processing layer standardizes the collected job records before analytics and storage.



Key operations include:



\- Removing records with unknown job titles or company names.

\- Parsing experience into minimum and maximum experience values.

\- Parsing salary into minimum and maximum salary values.

\- Normalizing skill names.

\- Detecting work mode.

\- Classifying job categories.

\- Removing duplicate records based on title, company, and location.

\- Filtering records for analytics relevance.

\- Assigning role categories.



The processing logic is implemented in `main.py`, supported by modules in `scraper/`.



\## 5. Analytics Layer



The `analytics/` directory contains dedicated modules that generate analytical datasets from the processed job DataFrame.



| Module | Analytical output |

|---|---|

| `skill\_frequency.py` | Skill demand |

| `company\_frequency.py` | Company-wise job frequency |

| `location\_frequency.py` | Location and work-mode distribution |

| `experience\_frequency.py` | Experience distribution |

| `role\_frequency.py` | Role-category distribution |

| `salary\_frequency.py` | Salary distribution |

| `source\_quality.py` | Source quality and field quality |



The generated CSV files are stored in the `data/` directory.



The main pipeline imports and executes these analytics functions.



\## 6. Data Quality and Publication Gate



The platform includes data quality validation and publication controls.



The publication gate checks configurable minimum requirements:



\- Minimum job records: 2,000 by default.

\- Minimum contributing sources: 3 by default.

\- Naukri source requirement outside CI execution.



The pipeline blocks publication when its configured requirements are not satisfied.



A separate data quality audit script evaluates issues such as:



\- Missing or placeholder job titles.

\- Missing or placeholder company names.

\- Missing application URLs.

\- Structurally invalid URLs.

\- Potential duplicate records.

\- Duplicate application URLs.

\- Location formatting variations.

\- Potentially outdated postings.

\- Missing or unparseable dates.

\- Future-starting job records.



The audit reports are intended to support review and validation. Potential duplicate or outdated records should not automatically be treated as confirmed duplicates or expired vacancies.



\## 7. Data Storage Layer



The platform stores processed job records in two formats.



\### CSV



Timestamped job snapshots are saved in:



`data/jobs\_YYYYMMDD\_HHMMSS.csv`



The pipeline retains the latest five CSV snapshots.



\### SQLite



The database is stored at:



`database/jobs.db`



The job records are stored in the `jobs` table.



The database includes fields such as:



\- Title

\- Company

\- Location

\- Experience

\- Experience\_Min

\- Experience\_Max

\- Salary

\- Salary\_Min

\- Salary\_Max

\- Skills

\- Job\_Category

\- Keyword

\- Source

\- Posted\_Date

\- Work\_Mode

\- Job\_Link

\- Role\_Category



The verified local database snapshot contains 4,325 records and 17 columns.



\## 8. Job Analytics Dashboard



The main dashboard is implemented in:



`dashboard/app.py`



It reads job records from SQLite and analytical datasets from the `data/` directory.



Its functionality includes:



\- Total jobs, companies, locations, sources, and remote-job KPIs.

\- Filtering by job title, source, work mode, role category, experience, company, and location.

\- Job demand by source.

\- Role demand analysis.

\- Top skills.

\- Top companies.

\- Location distribution.

\- Work-mode distribution.

\- Experience distribution.

\- Salary analysis.

\- Field coverage and source quality.

\- Filtered job data export.

\- Job application links.



The dashboard uses Streamlit, Pandas, SQLite, and Plotly.



\## 9. Resume Intelligence Layer



The platform also includes two resume-analysis pages.



\### ATS Resume Checker



Implemented in:



`dashboard/pages/1\_ATS\_Resume\_Checker.py`



Capabilities include:



\- PDF resume upload and text extraction.

\- ATS score calculation.

\- Matched and missing skill identification.

\- Resume structure assessment.

\- Skill-gap analysis.

\- Resume improvement recommendations.

\- Matching job recommendations.

\- PDF report generation.



\### Resume vs Job Comparison



Implemented in:



`dashboard/pages/2\_Resume\_vs\_Job.py`



Capabilities include:



\- PDF resume extraction.

\- Job selection from the SQLite database.

\- Resume and job analysis.

\- Resume readiness assessment.

\- Job fit calculation.

\- Resume rewrite recommendations.

\- Career recommendations and roadmap.

\- Interview readiness assessment.

\- Interview question generation.

\- Recruiter decision assessment.

\- PDF report export.



The resume-analysis functionality is organized into the `resume\_matcher/`, `services/`, and `dashboard/components/` directories.



\## 10. Technology Stack



| Layer | Technologies |

|---|---|

| Programming | Python |

| Web scraping | Selenium and Python scraper modules |

| Data processing | Pandas |

| Data storage | SQLite and CSV |

| Data analytics | Python and Pandas |

| Visualization | Plotly |

| Application framework | Streamlit |

| Resume processing | PDF parsing and Python-based analysis modules |

| Version control | Git and GitHub |



\## 11. Repository Structure



```text

naukri-job-analytics-platform/

|

+-- analytics/

|   +-- skill\_frequency.py

|   +-- company\_frequency.py

|   +-- experience\_frequency.py

|   +-- location\_frequency.py

|   +-- role\_frequency.py

|   +-- salary\_frequency.py

|   +-- source\_quality.py

|

+-- dashboard/

|   +-- app.py

|   +-- components/

|   +-- pages/

|

+-- database/

|   +-- jobs.db

|

+-- data/

|   +-- job snapshots

|   +-- analytics outputs

|

+-- docs/

|   +-- case-study/

|   +-- case-study/screenshots/

|

+-- resume\_matcher/

|

+-- scraper/

|

+-- services/

|

+-- main.py

+-- audit\_data\_quality.py

+-- review\_duplicates.py

+-- scheduler.py

+-- README.md

```



\## 12. Important Implementation Notes



\- The five scraper integrations are available in the codebase; individual snapshots may contain data from fewer sources.

\- The dashboard reads the latest available records in its SQLite database. This should not be confused with a guarantee that every displayed job is currently active.

\- URL structure validation does not establish that an application URL is reachable or that a vacancy remains open.

\- Resume matching results are analytical assessments and should not be interpreted as guaranteed hiring outcomes.

\- The local database snapshot and its analytics outputs represent a particular data collection state and may change after subsequent pipeline executions.



\## 13. Conclusion



The platform combines multi-source job collection, data processing, quality validation, analytical dataset generation, structured storage, interactive visualization, and resume-to-job analysis.



Its architecture separates scraping, analytics, storage, dashboard presentation, and resume intelligence into distinct modules, making the project easier to maintain and extend.
