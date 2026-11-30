
import json

import pandas as pd

from src.transformation import transform_jobs
from src.transformation import build_gold


def test_bronze_to_silver_to_gold_pipeline(tmp_path, monkeypatch):

    # Arrange: Create temporary Bronze, Silver, and Gold directories
    bronze_path = tmp_path / "bronze"
    silver_path = tmp_path / "silver"
    gold_path = tmp_path / "gold"

    bronze_path.mkdir()

    # Create sample Bronze data
    sample_data = {
        "jobs": [
            {
                "id": 101,
                "jobTitle": "Data Engineer",
                "companyName": "Company A",
                "jobIndustry": ["Software Engineering"],
                "jobLevel": "Junior",
                "jobType": ["Full-Time"],
                "pubDate": "2026-11-25T10:00:00Z"
            },
            {
                "id": 102,
                "jobTitle": "Python Developer",
                "companyName": "Company B",
                "jobIndustry": ["Software Engineering"],
                "jobLevel": "Senior",
                "jobType": ["Full-Time"],
                "pubDate": "2026-11-26T10:00:00Z"
            }
        ]
    }

    bronze_file = bronze_path / "sample_jobs.json"

    with open(bronze_file, "w", encoding="utf-8") as file:
        json.dump(sample_data, file)

    # Configure temporary paths
    monkeypatch.setattr(transform_jobs, "BRONZE_PATH", bronze_path)
    monkeypatch.setattr(transform_jobs, "SILVER_PATH", silver_path)

    monkeypatch.setattr(build_gold, "SILVER_PATH", silver_path)
    monkeypatch.setattr(build_gold, "GOLD_PATH", gold_path)

    # Act: Run Silver transformation
    transform_jobs.transform_jobs()

    # Assert: Silver output
    silver_files = list(silver_path.rglob("*.parquet"))

    assert len(silver_files) == 1

    silver_df = pd.read_parquet(silver_files[0])

    assert len(silver_df) == 2
    assert silver_df["id"].nunique() == 2
    assert "jobType" in silver_df.columns

    # Act: Run Gold transformation
    gold_tables = build_gold.build_gold()

    # Assert: Gold output
    assert len(gold_tables) == 4

    assert (
        gold_tables["gold_jobs_by_company"]["total_jobs"].sum() == 2
    )

    assert (
        gold_tables["gold_jobs_by_industry"]["total_jobs"].sum() == 2
    )

    assert (
        gold_tables["gold_jobs_by_level"]["total_jobs"].sum() == 2
    )

    # Verify all Gold Parquet files were created
    for table_name in gold_tables:
        output_files = list(
            gold_path.rglob(f"{table_name}.parquet")
        )
        assert len(output_files) == 1
