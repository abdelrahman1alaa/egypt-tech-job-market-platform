# Egypt Tech Job Market Intelligence Platform

An End-to-End Data Engineering Project that collects, processes, transforms, and analyzes global remote technology job postings using Python, Pandas, Parquet, and Power BI.

> **Current Data Scope:** Global Remote Tech Jobs collected from the Jobicy API. This dataset does not represent the entire Egyptian job market.

## Project Overview

The goal of this project is to build a data pipeline that transforms raw job posting data into structured, analytics-ready datasets and provides insights through an interactive Power BI dashboard.

The pipeline follows a Medallion Architecture consisting of three layers:

- **Bronze:** Stores raw API responses in JSON format.
- **Silver:** Cleans, validates, and transforms raw job data.
- **Gold:** Creates aggregated datasets for business analysis.

## Architecture

```text
             Jobicy API
                  |
                  v
          Data Ingestion
                  |
                  v
          BRONZE LAYER
          Raw JSON Files
                  |
                  v
        SILVER TRANSFORMATION
        Cleaning & Validation
                  |
                  v
           SILVER LAYER
             Parquet
                  |
                  v
         GOLD TRANSFORMATION
          Aggregation & Analysis
                  |
                  v
            GOLD LAYER
             Parquet
                  |
                  v
              Power BI
          Interactive Dashboard
```

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Pipeline development |
| Requests | API data extraction |
| Pandas | Data cleaning and transformation |
| PyArrow | Parquet file processing |
| JSON | Raw data storage |
| Apache Parquet | Columnar data storage |
| Power BI | Data visualization |
| Git & GitHub | Version control |

## Data Pipeline

### 1. Data Ingestion – Bronze Layer

Collected job postings from the Jobicy API.

**Source:** https://jobicy.com/api/jobs

The ingestion process:
- Sends API requests to retrieve job postings.
- Retrieves job information such as title, company, industry, location, and experience level.
- Stores the original API response as JSON.
- Organizes raw files using ingestion-date partitioning.

Example:

```text
data/
└── bronze/
    └── jobicy/
        └── ingestion_date=2026-11-29/
            └── jobicy_20261129T115525Z.json
```

### 2. Data Transformation – Silver Layer

The Silver layer transforms raw JSON records into clean, structured datasets.

Implemented operations:
- Converts API records into Pandas DataFrames.
- Removes duplicate job records using job IDs.
- Cleans text columns.
- Removes HTML tags and entities from job descriptions.
- Converts publication dates into UTC datetime format.
- Handles missing and invalid records.
- Standardizes industry and job type fields.
- Adds an ingestion timestamp.
- Saves the processed data in Parquet format.

**Result:** 28 records processed into the Silver layer.

### 3. Business Transformation – Gold Layer

The Gold layer creates aggregated datasets for reporting and analysis.

Four analytical datasets were generated:

| Dataset | Description |
|---|---|
| gold_jobs_by_industry | Number of jobs by industry |
| gold_jobs_by_level | Number of jobs by experience level |
| gold_jobs_by_company | Number of jobs by company |
| gold_jobs_by_date | Number of jobs by publication date |

Additional validation:
- Checks required columns.
- Checks duplicate job IDs.
- Aggregates job counts using unique job IDs.

## Power BI Dashboard
![Power BI Dashboard](images/dashboard.png)
The dashboard provides insights into global remote technology job postings.

The Gold datasets are connected to Power BI to build an interactive dashboard.

Dashboard includes:

- Total Jobs KPI
- Jobs by Company
- Jobs by Experience Level
- Jobs by Publication Date

### Dashboard Insights

Based on the current 28 collected job records:

| Metric | Result |
|---|---:|
| Total Jobs | 28 |
| Canonical Jobs | 24 |
| Supabase Jobs | 4 |
| Senior Jobs | 15 |
| Any Level Jobs | 11 |
| Entry-Level Jobs | 2 |
| Junior Jobs | 2 |

**Jobs by Industry:**

| Industry | Jobs |
|---|---:|
| Software Engineering | 27 |
| QA & Testing | 1 |

**Jobs by Publication Date:**

| Publication Date | Jobs |
|---|---:|
| 2026-11-23 | 2 |
| 2026-11-25 | 25 |
| 2026-11-26 | 1 |

*Note: A job posting may be associated with multiple experience levels, so experience-level counts can exceed the total number of unique jobs.*

## Project Structure

```text
egypt-tech-job-market-platform/
│
├── data/
│   ├── bronze/
│   │   └── jobicy/
│   ├── silver/
│   │   └── jobicy/
│   └── gold/
│       └── jobicy/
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
│
├── requirements.txt
└── .gitignore
```

## How to Run the Project

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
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

### 7. Open the Dashboard

Import the generated Gold Parquet files into Power BI Desktop and build or refresh the dashboard.

## Data Source & Attribution

This project uses the Jobicy API as its source of remote job postings.

- API Documentation: https://jobi.cy/apidocs
- Jobicy Website: https://jobicy.com/jobs-rss-feed

Jobicy is credited as the original data source. Job records should retain their original source URLs when shared or analyzed.

## Project Status

**Completed:**
- API data ingestion.
- Bronze JSON storage.
- Silver data cleaning and transformation.
- Gold analytical aggregations.
- Parquet storage.
- Initial Power BI dashboard.

**Potential Future Improvements:**
- Integrate additional job data sources relevant to the Egyptian market.
- Automate pipeline execution using Apache Airflow.
- Add data quality tests.
- Build incremental ingestion and historical tracking.
- Expand dashboard metrics and filtering capabilities.
- Add cloud storage and deployment.

## Author

**Abdelrahman Alaa**

Aspiring Data Engineer interested in building scalable data pipelines, data transformation workflows, and analytics solutions.

