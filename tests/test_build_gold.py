import numpy as np
import pandas as pd
import pytest

from src.transformation import build_gold as gold_module


@pytest.fixture
def valid_silver_data():
    return pd.DataFrame({
        "id": [1, 2],
        "jobTitle": ["Data Engineer", "Python Developer"],
        "companyName": ["Company A", "Company B"],
        "jobIndustry": [
            np.array(["Software Engineering"]),
            np.array(["QA & Testing"])
        ],
        "jobLevel": ["Junior", "Senior"],
        "pubDate": pd.to_datetime(
            ["2026-11-25", "2026-11-26"],
            utc=True
        )
    })


def test_validate_silver_data_accepts_valid_data(valid_silver_data):
    result = gold_module.validate_silver_data(valid_silver_data)

    assert result is None


def test_validate_silver_data_rejects_duplicate_ids(valid_silver_data):
    valid_silver_data.loc[1, "id"] = 1

    with pytest.raises(ValueError, match="Duplicate job IDs"):
        gold_module.validate_silver_data(valid_silver_data)


def test_validate_silver_data_rejects_missing_ids(valid_silver_data):
    valid_silver_data.loc[0, "id"] = None

    with pytest.raises(ValueError, match="Missing job IDs"):
        gold_module.validate_silver_data(valid_silver_data)


@pytest.mark.parametrize("column", ["jobTitle", "companyName"])
def test_validate_silver_data_rejects_missing_required_values(
    valid_silver_data, column
):
    valid_silver_data.loc[0, column] = None

    with pytest.raises(
        ValueError,
        match=f"Missing values found in {column}"
    ):
        gold_module.validate_silver_data(valid_silver_data)


def test_validate_silver_data_rejects_missing_columns(valid_silver_data):
    valid_silver_data = valid_silver_data.drop(columns=["jobLevel"])
    with pytest.raises(ValueError, match="Missing required columns"):
        gold_module.validate_silver_data(valid_silver_data)


def test_validate_silver_data_rejects_empty_dataframe():
    empty_df = pd.DataFrame()

    with pytest.raises(ValueError, match="Silver dataset is empty"):
        gold_module.validate_silver_data(empty_df)


def test_validate_silver_data_rejects_invalid_industry_type(
    valid_silver_data
):
    valid_silver_data.at[0, "jobIndustry"] = "Software Engineering"

    with pytest.raises(ValueError, match="Invalid data type in jobIndustry"):
        gold_module.validate_silver_data(valid_silver_data)


def test_validate_silver_data_rejects_invalid_level_type(
    valid_silver_data
):
    valid_silver_data.at[0, "jobLevel"] = None

    with pytest.raises(ValueError, match="Invalid data type in jobLevel"):
        gold_module.validate_silver_data(valid_silver_data)