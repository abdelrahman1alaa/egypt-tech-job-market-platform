
import json
import logging
import re
from datetime import datetime, timezone
from pathlib import Path
from html import unescape

import pandas as pd


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

BRONZE_PATH = PROJECT_ROOT / "data" / "bronze" / "jobicy"
SILVER_PATH = PROJECT_ROOT / "data" / "silver" / "jobicy"


# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


def clean_html(text):
    """Remove HTML tags and decode HTML entities."""

    if pd.isna(text):
        return None

    text = unescape(str(text))
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def clean_text(value):
    """Clean text columns."""

    if pd.isna(value):
        return None

    value = str(value).strip()

    return value if value else None


def transform_jobs():

    logger.info("Starting Silver transformation")

    # Find Bronze JSON files
    files = list(BRONZE_PATH.rglob("*.json"))

    if not files:
        raise FileNotFoundError("No Bronze JSON files found")

    # Select latest Bronze file
    latest_file = max(
        files,
        key=lambda file: file.stat().st_mtime
    )

    logger.info("Reading Bronze file: %s", latest_file.name)

    # Read raw JSON data
    with latest_file.open("r", encoding="utf-8") as file:
        raw_data = json.load(file)

    jobs = raw_data.get("jobs", [])

    # Convert JSON records into DataFrame
    df = pd.DataFrame(jobs)

    logger.info("Initial records: %s", len(df))

    if df.empty:
        raise ValueError("No jobs found in Bronze data")

    # Remove duplicate jobs
    df = df.drop_duplicates(
        subset=["id"],
        keep="last"
    )

    # Clean text columns
    text_columns = [
        "jobTitle",
        "companyName",
        "jobSlug",
        "jobGeo",
        "jobLevel",
        "jobExcerpt",
        "url",
        "companyLogo"
    ]

    for column in text_columns:
        if column in df.columns:
            df[column] = df[column].apply(clean_text)

    # Clean HTML from job descriptions
    if "jobDescription" in df.columns:
        df["jobDescription"] = df["jobDescription"].apply(clean_html)

    # Convert publication date to UTC datetime
    df["pubDate"] = pd.to_datetime(
        df["pubDate"],
        utc=True,
        errors="coerce"
    )

    # Ensure industry and job type are lists
    df["jobIndustry"] = df["jobIndustry"].apply(
        lambda x: x if isinstance(x, list) else []
    )

    df["jobType"] = df["jobType"].apply(
        lambda x: x if isinstance(x, list) else []
    )

    # Remove records with missing essential fields
    df = df.dropna(
        subset=["id", "jobTitle", "companyName"]
    )

    # Add ingestion timestamp
    df["ingested_at"] = datetime.now(timezone.utc)

    # Create output partition
    ingestion_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    output_dir = SILVER_PATH / f"ingestion_date={ingestion_date}"

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    # Save as Parquet
    output_file = output_dir / "jobs.parquet"

    df.to_parquet(
        output_file,
        index=False
    )

    logger.info("Silver records: %s", len(df))
    logger.info("Silver data saved to: %s", output_file)

    return df


if __name__ == "__main__":
    transform_jobs()
