
import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import requests


# Jobicy API endpoint
API_URL = "https://jobicy.com/api/jobs"

# API parameters
PARAMS = {
    "count": 50,
    "geo": "anywhere",
    "industry": "engineering,data-science",
}

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
BRONZE_PATH = PROJECT_ROOT / "data" / "bronze" / "jobicy"


# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


def extract_jobs():
    logger.info("Starting Jobicy extraction")

    try:
        # Send API request
        response = requests.get(
            API_URL,
            params=PARAMS,
            headers={"Accept": "application/json"},
            timeout=30
        )

        # Check HTTP status
        response.raise_for_status()

        # Convert JSON response to Python dictionary
        data = response.json()

        # Validate API response
        if data.get("success") is False:
            raise RuntimeError("Jobicy API reported failure")

        jobs = data.get("jobs", [])

        if not isinstance(jobs, list):
            raise ValueError("Invalid jobs response")

        logger.info(
            "Successfully extracted %s jobs",
            len(jobs)
        )

        # Create ingestion timestamp
        now = datetime.now(timezone.utc)

        ingestion_date = now.strftime("%Y-%m-%d")
        timestamp = now.strftime("%Y%m%dT%H%M%SZ")

        # Create Bronze partition folder
        output_dir = BRONZE_PATH / f"ingestion_date={ingestion_date}"
        output_dir.mkdir(parents=True, exist_ok=True)

        # Save raw API response as JSON
        output_file = output_dir / f"jobicy_{timestamp}.json"

        with output_file.open("w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=4
            )

        logger.info("Raw data saved to %s", output_file)

        return data

    except requests.RequestException:
        logger.exception("API connection failed")
        raise

    except (ValueError, RuntimeError):
        logger.exception("Data extraction failed")
        raise


if __name__ == "__main__":
    extract_jobs()
