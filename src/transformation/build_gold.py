
import logging
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

SILVER_PATH = PROJECT_ROOT / "data" / "silver" / "jobicy"
GOLD_PATH = PROJECT_ROOT / "data" / "gold" / "jobicy"


# Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


def build_gold():

    logger.info("Starting Gold Layer")

    # Find Silver files
    files = list(SILVER_PATH.rglob("*.parquet"))

    if not files:
        raise FileNotFoundError("No Silver Parquet files found")

    # Read latest Silver file
    latest_file = max(
        files,
        key=lambda file: file.stat().st_mtime
    )

    logger.info("Reading Silver file: %s", latest_file.name)

    df = pd.read_parquet(latest_file)

    if df.empty:
        raise ValueError("Silver dataset is empty")

    # Data quality checks
    required_columns = [
        "id",
        "jobTitle",
        "companyName",
        "jobIndustry",
        "jobLevel",
        "pubDate"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if df["id"].duplicated().any():
        raise ValueError("Duplicate job IDs found in Silver")

    logger.info("Silver validation passed")

    # Prepare Gold output directory
    output_dir = GOLD_PATH / (
        f"created_at={datetime.now(timezone.utc).strftime('%Y-%m-%d')}"
    )

    output_dir.mkdir(parents=True, exist_ok=True)

    # 1. Jobs by Industry
    industry_df = df[["id", "jobIndustry"]].explode("jobIndustry")

    industry_df = industry_df.dropna(
        subset=["jobIndustry"]
    )

    gold_jobs_by_industry = (
        industry_df
        .groupby("jobIndustry")
        .agg(total_jobs=("id", "nunique"))
        .reset_index()
        .sort_values("total_jobs", ascending=False)
    )

    # 2. Jobs by Level
    level_df = df[["id", "jobLevel"]].copy()

    level_df["jobLevel"] = (
        level_df["jobLevel"]
        .fillna("Unknown")
        .str.split(",")
    )

    level_df = level_df.explode("jobLevel")

    level_df["jobLevel"] = level_df["jobLevel"].str.strip()

    gold_jobs_by_level = (
        level_df
        .groupby("jobLevel")
        .agg(total_jobs=("id", "nunique"))
        .reset_index()
        .sort_values("total_jobs", ascending=False)
    )

    # 3. Jobs by Company
    gold_jobs_by_company = (
        df.groupby("companyName")
        .agg(total_jobs=("id", "nunique"))
        .reset_index()
        .sort_values("total_jobs", ascending=False)
    )

    # 4. Jobs by Publication Date
    date_df = df.dropna(subset=["pubDate"]).copy()

    date_df["publication_date"] = (
        date_df["pubDate"].dt.date
    )

    gold_jobs_by_date = (
        date_df
        .groupby("publication_date")
        .agg(total_jobs=("id", "nunique"))
        .reset_index()
        .sort_values("publication_date")
    )

    # Save Gold tables
    gold_tables = {
        "gold_jobs_by_industry": gold_jobs_by_industry,
        "gold_jobs_by_level": gold_jobs_by_level,
        "gold_jobs_by_company": gold_jobs_by_company,
        "gold_jobs_by_date": gold_jobs_by_date
    }

    for table_name, table_df in gold_tables.items():

        output_file = output_dir / f"{table_name}.parquet"

        table_df.to_parquet(
            output_file,
            index=False
        )

        logger.info(
            "Saved %s: %s rows",
            table_name,
            len(table_df)
        )

    logger.info("Gold Layer completed successfully")

    return gold_tables


if __name__ == "__main__":
    build_gold()
