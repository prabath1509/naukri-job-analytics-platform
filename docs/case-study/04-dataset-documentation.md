\# Dataset Documentation



\## 1. Dataset Overview



The Naukri Job Analytics Platform uses structured job listing data collected from multiple recruitment sources.



The audited dataset snapshot contains 4,325 records and 17 columns. Each record represents a job listing with information about the role, employer, location, experience requirements, salary, skills and source.



\*\*Dataset file:\*\* `jobs\_20260731\_173423.csv`



\*\*Format:\*\* CSV



\*\*Records:\*\* 4,325



\*\*Columns:\*\* 17



\## 2. Data Sources



The platform dashboard identifies four job data sources:



\- Naukri

\- Workday

\- Greenhouse

\- Lever



The project also contains a SmartRecruiters scraper integration. Its presence in the code does not necessarily mean it contributed records to this dataset snapshot.



\## 3. Dataset Column Dictionary



| No. | Column | Description |

|---:|---|---|

| 1 | Title | Job title or position name. |

| 2 | Company | Name of the recruiting company or employer. |

| 3 | Location | Job location specified in the listing. |

| 4 | Experience | Original experience requirement extracted from the listing. |

| 5 | Experience\_Min | Parsed minimum experience requirement in years. |

| 6 | Experience\_Max | Parsed maximum experience requirement in years, when available. |

| 7 | Salary | Original salary information extracted from the listing. |

| 8 | Salary\_Min | Parsed minimum salary value, when available. |

| 9 | Salary\_Max | Parsed maximum salary value, when available. |

| 10 | Skills | Skills or technologies associated with the job listing. |

| 11 | Job\_Category | Classified job category. |

| 12 | Keyword | Search keyword used to collect the listing. |

| 13 | Source | Recruitment platform from which the listing was collected. |

| 14 | Posted\_Date | Posted-date information associated with the listing. |

| 15 | Work\_Mode | Classified work arrangement, such as remote, hybrid or on-site. |

| 16 | Job\_Link | URL associated with the job listing or application. |

| 17 | Role\_Category | Classified role category used for job demand analysis. |



\## 4. Important Data Fields



\### Job Identification

\- Title

\- Company

\- Job\_Link

\- Source



These fields help identify and trace individual job listings.



\### Experience Information

\- Experience

\- Experience\_Min

\- Experience\_Max



These fields support experience-level analysis and job opportunity segmentation.



\### Salary Information

\- Salary

\- Salary\_Min

\- Salary\_Max



These fields support salary analysis when salary information is available.



Salary information is not available for every listing.



\### Skills and Classification

\- Skills

\- Job\_Category

\- Role\_Category

\- Keyword



These fields support skill-demand analysis and job-role classification.



\### Location and Employment Information

\- Location

\- Work\_Mode

\- Posted\_Date



These fields support geographical, employment-mode and posting-date analysis.



\## 5. Data Quality Considerations



The dataset is evaluated using the following checks:



\- Missing or placeholder job titles.

\- Missing or placeholder company names.

\- Missing application URLs.

\- Invalid application URL formats.

\- Potential duplicate listings.

\- Missing or unparseable posting dates.

\- Potentially outdated job postings.

\- Incomplete salary and other optional fields.



The separate Data Quality Intelligence dashboard provides field coverage and source quality analysis.



\## 6. Dataset Limitations



1\. Job listings may become outdated or unavailable after collection.

2\. Salary information is not consistently disclosed by employers.

3\. Job descriptions may contain inconsistent skill names and experience formats.

4\. Similar job titles do not necessarily represent duplicate listings.

5\. Structural URL validation does not guarantee that a job application page is still active.

6\. Dataset statistics represent a particular collection snapshot and may differ from the live dashboard.



\## 7. Dataset Usage



The dataset supports:



\- Job demand analysis.

\- Skill-demand analysis.

\- Company hiring comparisons.

\- Location-based job market analysis.

\- Experience requirement analysis.

\- Work-mode distribution.

\- Salary analysis where data is available.

\- Data quality assessment.
