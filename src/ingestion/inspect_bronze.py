
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BRONZE_PATH = PROJECT_ROOT / "data" / "bronze" / "jobicy"

# Find the latest JSON file
files = list(BRONZE_PATH.rglob("*.json"))

if not files:
    raise FileNotFoundError("No Bronze JSON files found")

latest_file = max(files, key=lambda file: file.stat().st_mtime)

# Load JSON data
with latest_file.open("r", encoding="utf-8") as file:
    data = json.load(file)

jobs = data.get("jobs", [])

print(f"File: {latest_file.name}")
print(f"Total jobs: {len(jobs)}")

if jobs:
    print("\nJob Schema:")

    for column, value in jobs[0].items():
        print(f"{column}: {type(value).__name__}")

    print("\nFirst Job Preview:")

    for column, value in jobs[0].items():
        if column != "jobDescription":
            print(f"{column}: {value}")
