
# Egypt Tech Job Market Intelligence Platform

An end-to-end Data Engineering project that collects, processes, transforms, and analyzes global remote technology job postings using Python, Pandas, Parquet, and Power BI.

> **Data Scope:** This project currently analyzes global remote technology jobs collected from the Jobicy API. It does not represent the entire Egyptian job market.

---

## Project Overview

The objective is to build a local data pipeline that transforms raw job posting data into structured, analytics-ready datasets and provides insights through a Power BI dashboard.

The pipeline follows the **Medallion Architecture**:

- **Bronze Layer:** Stores raw API responses in JSON format.
- **Silver Layer:** Cleans, validates, and transforms job records.
- **Gold Layer:** Produces aggregated datasets for analytics and reporting.

## Architecture

```mermaid
flowchart TD
    A[Jobicy API] --> B[Data Ingestion]
    B --> C[Bronze Layer - Raw JSON]
    C --> D[Silver Transformation]
    D --> E[Silver Layer - Clean Parquet]
    E --> F[Gold Transformation]
    F --> G[Gold Layer - Analytics Parquet]
    G --> H[Power BI Dashboard]
```

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Pipeline development |
| Requests | API data extraction |
| Pandas | Data cleaning and transformation |
| PyArrow | Parquet processing |
| JSON | Raw data storage |
| Apache Parquet | Columnar data storage |
| Pytest | Unit and integration testing |
| Power BI | Data visualization |
| Git & GitHub | Version control |

## Data Pipeline

### 1. Bronze Layer - Data Ingestion

Data is collected from the Jobicy API.

**API Source:** https://jobicy.com/api/jobs

The ingestion process:

- Sends API requests to retrieve job postings.
- Extracts job information such as title, company, industry, location, and experience level.
- Stores the original API response in JSON format.
- Organizes raw data using ingestion-date partitioning.

### 2. Silver Layer - Data Transformation

The Silver layer converts raw JSON records into clean and structured data.

Implemented operations:

- Converts API records into Pandas DataFrames.
- Removes duplicate records using job IDs.
- Cleans text columns.
- Removes HTML tags from job descriptions.
- Converts publication dates into UTC datetime format.
- Handles missing and invalid records.
- Standardizes industry and job type fields.
- Adds an ingestion timestamp.
- Stores the processed data in Parquet format.

**Current result:** 28 unique job records processed.

### 3. Gold Layer - Business Transformation

The Gold layer generates analytical datasets for reporting.

| Dataset | Description |
|---|---|
| `gold_jobs_by_industry` | Number of jobs by industry |
| `gold_jobs_by_level` | Number of jobs by experience level |
| `gold_jobs_by_company` | Number of jobs by company |
| `gold_jobs_by_date` | Number of jobs by publication date |

Data quality validation includes:

- Checking required columns.
- Checking missing job IDs.
- Checking duplicate job IDs.
- Validating required job titles and company names.
- Validating industry and experience-level data types.
- Aggregating job counts using unique job IDs.

## Power BI Dashboard

![Power BI Dashboard](images/dashboard.png)

The dashboard provides insights into global remote technology job postings.

Key metrics and visuals:

- Total Jobs KPI.
- Jobs by Company.
- Jobs by Experience Level.
- Jobs by Publication Date.

## Current Data Insights

Based on the 28 collected job records:

### Jobs by Company

| Company | Total Jobs |
|---|---:|
| Canonical | 24 |
| Supabase | 4 |

### Jobs by Experience Level

| Experience Level | Total Jobs |
|---|---:|
| Senior | 15 |
| Any | 11 |
| Entry-Level | 2 |
| Junior | 2 |

### Jobs by Industry

| Industry | Total Jobs |
|---|---:|
| Software Engineering | 27 |
| QA & Testing | 1 |

### Jobs by Publication Date

| Publication Date | Total Jobs |
|---|---:|
| 2026-11-23 | 2 |
| 2026-11-25 | 25 |
| 2026-11-26 | 1 |

> Note: A job posting may be associated with multiple experience levels. Therefore, experience-level counts may exceed the total number of unique jobs.

## Testing

The project includes automated unit tests and an end-to-end integration test using **Pytest**.

**Current test results: 21 passed.**

| Test Category | Number of Tests |
|---|---:|
| Silver Transformation Unit Tests | 11 |
| Gold Data Quality Tests | 9 |
| End-to-End Integration Tests | 1 |
| **Total** | **21** |

The tests cover:

- Duplicate job removal.
- Text and HTML cleaning.
- Missing and invalid data handling.
- Silver data type validation.
- Gold data quality validation.
- Bronze-to-Silver-to-Gold pipeline integration.
- Verification of generated Gold Parquet datasets.

### Run Tests

Run all tests from the project root:

```bash
python -m pytest -v
```

The integration test uses temporary directories, keeping the actual project data unchanged.

## Project Structure

```text
egypt-tech-job-market-platform/
│
├── data/
│   ├── bronze/
│   ├── silver/
│   ├── gold/
│   └── Egypt_Tech_Job_Market_Dashboard.pbix
│
├── images/
│   └── dashboard.png
│
├── src/
│   ├── ingestion/
│   │   ├── fetch_jobicy.py
│   │   └── inspect_bronze.py
│   │
│   └── transformation/
│       ├── transform_jobs.py
│       └── build_gold.py
│
├── tests/
│   ├── test_transform_jobs.py
│   ├── test_build_gold.py
│   └── test_pipeline_integration.py
│
├── README.md
├── requirements.txt
└── .gitignore
```

## How to Run the Project

### 1. Clone the Repository

```bash
git clone https://github.com/abdelrahman1alaa/egypt-tech-job-market-platform.git

cd egypt-tech-job-market-platform
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run Data Ingestion

```bash
python src/ingestion/fetch_jobicy.py
```

### 5. Run Silver Transformation

```bash
python src/transformation/transform_jobs.py
```

### 6. Build Gold Datasets

```bash
python src/transformation/build_gold.py
```

### 7. Run Automated Tests

```bash
python -m pytest -v
```

### 8. Open the Dashboard

Import the generated Gold Parquet files into Power BI Desktop.

## Data Source & Attribution

This project uses the Jobicy API as its source of remote job postings.

- [Jobicy API Documentation](https://jobi.cy/apidocs)
- [Jobicy Website](https://jobicy.com/jobs-rss-feed)

Jobicy is credited as the original data source. Original job URLs should be retained when sharing or analyzing job records.

## Future Improvements

- Integrate additional job data sources relevant to the Egyptian market.
- Automate pipeline execution using Apache Airflow.
- Implement incremental data ingestion.
- Add historical job tracking.
- Expand dashboard metrics and filters.
- Improve test coverage and data quality checks.

## Author

**Abdelrahman Alaa**

Aspiring Data Engineer interested in building data pipelines, data transformation workflows, and analytics solutions.
