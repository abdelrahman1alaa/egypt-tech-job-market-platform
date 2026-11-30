
import pytest
import json
import pandas as pd

from src.transformation.transform_jobs import clean_text, clean_html
from src.transformation import transform_jobs as transform_module


# -------------------------
# Test Data Fixtures
# -------------------------

@pytest.fixture
def sample_jobs():
    return [
        {
            "id": 1,
            "jobTitle": "Data Engineer",
            "companyName": "Company A",
            "jobSlug": "data-engineer",
            "jobGeo": "Remote",
            "jobLevel": "Junior",
            "jobExcerpt": "Data Engineering role",
            "url": "https://example.com/job/1",
            "companyLogo": None,
            "jobDescription": "<p>Build data pipelines</p>",
            "pubDate": "2026-11-25",
            "jobIndustry": ["Software Engineering"],
            "jobType": ["Full-time"]
        },
        {
            "id": 1,
            "jobTitle": "Data Engineer Updated",
            "companyName": "Company A",
            "jobSlug": "data-engineer-updated",
            "jobGeo": "Remote",
            "jobLevel": "Junior",
            "jobExcerpt": "Updated role",
            "url": "https://example.com/job/1",
            "companyLogo": None,
            "jobDescription": "<p>Updated description</p>",
            "pubDate": "2026-11-26",
            "jobIndustry": ["Software Engineering"],
            "jobType": ["Full-time"]
        },
        {
            "id": 2,
            "jobTitle": "Python Developer",
            "companyName": "Company B",
            "jobSlug": "python-developer",
            "jobGeo": "Egypt",
            "jobLevel": "Entry-Level",
            "jobExcerpt": "Python role",
            "url": "https://example.com/job/2",
            "companyLogo": None,
            "jobDescription": "<p>Python development</p>",
            "pubDate": "invalid-date",
            "jobIndustry": "Software Engineering",
            "jobType": None
        },
        {
            "id": 3,
            "jobTitle": None,
            "companyName": "Company C",
            "jobSlug": "missing-title",
            "jobGeo": "Remote",
            "jobLevel": "Senior",
            "jobExcerpt": None,
            "url": None,
            "companyLogo": None,
            "jobDescription": None,
            "pubDate": "2026-11-25",
            "jobIndustry": [],
            "jobType": []
        }
    ]


@pytest.fixture
def setup_transform_environment(tmp_path, monkeypatch, sample_jobs):
    # Create temporary Bronze and Silver directories
    bronze_path = tmp_path / "bronze"
    silver_path = tmp_path / "silver"

    bronze_path.mkdir()

    # Create sample Bronze JSON file
    bronze_file = bronze_path / "jobs.json"

    with bronze_file.open("w", encoding="utf-8") as file:
        json.dump({"jobs": sample_jobs}, file)

    # Replace original project paths with temporary paths
    monkeypatch.setattr(transform_module, "BRONZE_PATH", bronze_path)
    monkeypatch.setattr(transform_module, "SILVER_PATH", silver_path)

    return silver_path


# -------------------------
# Transform Jobs Tests
# -------------------------

def test_transform_jobs_removes_duplicates(setup_transform_environment):
    result = transform_module.transform_jobs()

    assert len(result) == 2
    assert result["id"].is_unique

    # The latest duplicate record should be kept
    job = result[result["id"] == 1].iloc[0]
    assert job["jobTitle"] == "Data Engineer Updated"


def test_transform_jobs_saves_parquet_file(setup_transform_environment):
    silver_path = setup_transform_environment

    result = transform_module.transform_jobs()

    parquet_files = list(silver_path.rglob("*.parquet"))

    assert len(parquet_files) == 1

    saved_df = pd.read_parquet(parquet_files[0])

    assert len(saved_df) == len(result)
    assert "ingested_at" in saved_df.columns


def test_transform_jobs_validates_data_types(setup_transform_environment):
    result = transform_module.transform_jobs()

    # Check publication date is timezone-aware UTC
    assert isinstance(result["pubDate"].dtype, pd.DatetimeTZDtype)
    assert str(result["pubDate"].dt.tz) == "UTC"

    # Check jobIndustry is always a list
    assert all(
        isinstance(value, list)
        for value in result["jobIndustry"]
    )

    # Check jobType is always a list
    assert all(
        isinstance(value, list)
        for value in result["jobType"]
    )

    # Invalid dates should be converted to NaT
    invalid_date_job = result[result["id"] == 2].iloc[0]
    assert pd.isna(invalid_date_job["pubDate"])


def test_transform_jobs_raises_error_without_bronze_files(
    tmp_path, monkeypatch
):
    empty_bronze = tmp_path / "empty_bronze"
    empty_bronze.mkdir()

    monkeypatch.setattr(
        transform_module, "BRONZE_PATH", empty_bronze
    )

    with pytest.raises(FileNotFoundError):
        transform_module.transform_jobs()


def test_transform_jobs_raises_error_for_empty_jobs(
    tmp_path, monkeypatch
):
    bronze_path = tmp_path / "bronze"
    bronze_path.mkdir()

    bronze_file = bronze_path / "jobs.json"

    with bronze_file.open("w", encoding="utf-8") as file:
        json.dump({"jobs": []}, file)

    monkeypatch.setattr(
        transform_module, "BRONZE_PATH", bronze_path
    )

    with pytest.raises(ValueError, match="No jobs found"):
        transform_module.transform_jobs()


# -------------------------
# Clean Text Tests
# -------------------------

def test_clean_text_removes_extra_spaces():
    result = clean_text("  Data Engineer  ")
    assert result == "Data Engineer"


def test_clean_text_returns_none_for_empty_value():
    result = clean_text("   ")
    assert result is None


def test_clean_text_handles_none():
    result = clean_text(None)
    assert result is None


# -------------------------
# Clean HTML Tests
# -------------------------

def test_clean_html_removes_html_tags():
    result = clean_html("<p>Python Developer</p>")
    assert result == "Python Developer"


def test_clean_html_decodes_html_entities():
    result = clean_html("Data &amp; Engineering")
    assert result == "Data & Engineering"


def test_clean_html_removes_extra_spaces():
    result = clean_html("<p>Data</p>   <p>Engineer</p>")
    assert result == "Data Engineer"
