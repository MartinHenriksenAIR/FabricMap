"""
Fetch demographic data from Statistics Denmark (DST) StatBank API.

Tables:
  - KM5: Population by parish, age, sex
  - KMSTA001: Population by parish, ancestry
  - KMST007A: Population by parish, education level
  - INDKP101: Income (municipality level - for synthetic generation)
  - FAM55N: Household size (municipality level - for synthetic generation)

API docs: https://www.dst.dk/en/Statistik/brug-markup-statistikken/api
"""

import csv
import io
import json
import os

import requests

RAW_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)

DST_API = "https://api.statbank.dk/v1"


def dst_get_tables(search_text):
    """Search for available tables."""
    resp = requests.post(
        f"{DST_API}/tables",
        json={"lang": "en", "query": search_text},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()


def dst_get_metadata(table_id):
    """Get metadata (variables and values) for a table."""
    resp = requests.post(
        f"{DST_API}/tableinfo",
        json={"table": table_id, "lang": "en", "format": "JSON"},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()


def dst_get_data(table_id, variables, fmt="CSV"):
    """
    Fetch data from DST API.
    variables: list of dicts like [{"code": "OMRÅDE", "values": ["*"]}]
    """
    body = {
        "table": table_id,
        "format": fmt,
        "lang": "en",
        "variables": variables,
    }
    resp = requests.post(f"{DST_API}/data", json=body, timeout=120)
    resp.raise_for_status()
    return resp.text


def fetch_population_by_age():
    """KM5: Population by parish × age group × sex (latest year)."""
    print("Fetching KM5 (population by parish, age, sex)...")

    # First get metadata to find available time periods
    meta = dst_get_metadata("KM5")
    time_var = next(v for v in meta["variables"] if v["id"] == "Tid")
    latest_time = time_var["values"][-1]["id"]
    print(f"  Latest time period: {latest_time}")

    # Get Copenhagen parish codes (7xxx)
    sogn_var = next(v for v in meta["variables"] if v["id"] == "SOGN")
    cph_codes = [v["id"] for v in sogn_var["values"] if v["id"].startswith("70")]

    # Include all required variables
    all_var_ids = {v["id"] for v in meta["variables"]}
    variables = [
        {"code": "SOGN", "values": cph_codes},
        {"code": "ALDER", "values": ["*"]},
        {"code": "Tid", "values": [latest_time]},
    ]
    # Add remaining variables with wildcard
    for var_id in all_var_ids - {"SOGN", "ALDER", "Tid"}:
        variables.append({"code": var_id, "values": ["*"]})

    data = dst_get_data("KM5", variables)
    outpath = os.path.join(RAW_DIR, "km5_population_age.csv")
    with open(outpath, "w", encoding="utf-8") as f:
        f.write(data)
    print(f"  Saved to {outpath}")
    return data


def fetch_population_by_ancestry():
    """KMSTA001: Population by parish × ancestry."""
    print("Fetching KMSTA001 (population by parish, ancestry)...")

    meta = dst_get_metadata("KMSTA001")
    time_var = next(v for v in meta["variables"] if v["id"] == "Tid")
    latest_time = time_var["values"][-1]["id"]
    print(f"  Latest time period: {latest_time}")

    sogn_var = next(v for v in meta["variables"] if v["id"] == "SOGN")
    cph_codes = [v["id"] for v in sogn_var["values"] if v["id"].startswith("70")]

    all_var_ids = {v["id"] for v in meta["variables"]}
    variables = [
        {"code": "SOGN", "values": cph_codes},
        {"code": "HERKOMST", "values": ["*"]},
        {"code": "Tid", "values": [latest_time]},
    ]
    for var_id in all_var_ids - {"SOGN", "HERKOMST", "Tid"}:
        variables.append({"code": var_id, "values": ["*"]})

    data = dst_get_data("KMSTA001", variables)
    outpath = os.path.join(RAW_DIR, "kmsta001_ancestry.csv")
    with open(outpath, "w", encoding="utf-8") as f:
        f.write(data)
    print(f"  Saved to {outpath}")
    return data


def fetch_population_by_education():
    """KMST007A: Population by parish × education level."""
    print("Fetching KMST007A (population by parish, education)...")

    meta = dst_get_metadata("KMST007A")
    time_var = next(v for v in meta["variables"] if v["id"] == "Tid")
    latest_time = time_var["values"][-1]["id"]
    print(f"  Latest time period: {latest_time}")

    sogn_var = next(v for v in meta["variables"] if v["id"] == "SOGN")
    cph_codes = [v["id"] for v in sogn_var["values"] if v["id"].startswith("70")]

    all_var_ids = {v["id"] for v in meta["variables"]}
    # Find the education variable name (varies by table version)
    edu_var = next(
        (v["id"] for v in meta["variables"]
         if v["id"] not in ("SOGN", "Tid", "FKMED")),
        "UDDANNELSEF"
    )

    variables = [
        {"code": "SOGN", "values": cph_codes},
        {"code": edu_var, "values": ["*"]},
        {"code": "Tid", "values": [latest_time]},
    ]
    for var_id in all_var_ids - {"SOGN", edu_var, "Tid"}:
        variables.append({"code": var_id, "values": ["*"]})

    data = dst_get_data("KMST007A", variables)
    outpath = os.path.join(RAW_DIR, "kmst007a_education.csv")
    with open(outpath, "w", encoding="utf-8") as f:
        f.write(data)
    print(f"  Saved to {outpath}")
    return data


def fetch_income_municipality():
    """INDKP101: Income at municipality level (for synthetic generation)."""
    print("Fetching INDKP101 (income, municipality level)...")

    meta = dst_get_metadata("INDKP101")
    time_var = next(v for v in meta["variables"] if v["id"] == "Tid")
    latest_time = time_var["values"][-1]["id"]
    print(f"  Latest time period: {latest_time}")

    # Find the right variable codes from metadata
    variables = [
        {"code": "KOMMUNE", "values": ["101"]},  # Copenhagen municipality
        {"code": "ENHED", "values": ["*"]},
        {"code": "Tid", "values": [latest_time]},
    ]

    # Add any remaining required variables with wildcard
    required_vars = {v["id"] for v in meta["variables"]} - {"KOMMUNE", "ENHED", "Tid"}
    for var_id in required_vars:
        variables.append({"code": var_id, "values": ["*"]})

    try:
        data = dst_get_data("INDKP101", variables)
        outpath = os.path.join(RAW_DIR, "indkp101_income.csv")
        with open(outpath, "w", encoding="utf-8") as f:
            f.write(data)
        print(f"  Saved to {outpath}")
    except Exception as e:
        print(f"  WARNING: Could not fetch INDKP101: {e}")
        print("  Will use default values for synthetic income generation")


def fetch_household_municipality():
    """FAM55N: Household size at municipality level (for synthetic generation)."""
    print("Fetching FAM55N (household size, municipality level)...")

    meta = dst_get_metadata("FAM55N")
    time_var = next(v for v in meta["variables"] if v["id"] == "Tid")
    latest_time = time_var["values"][-1]["id"]
    print(f"  Latest time period: {latest_time}")

    variables = [
        {"code": "KOMMUNE", "values": ["101"]},  # Copenhagen municipality
        {"code": "Tid", "values": [latest_time]},
    ]

    required_vars = {v["id"] for v in meta["variables"]} - {"KOMMUNE", "Tid"}
    for var_id in required_vars:
        variables.append({"code": var_id, "values": ["*"]})

    try:
        data = dst_get_data("FAM55N", variables)
        outpath = os.path.join(RAW_DIR, "fam55n_household.csv")
        with open(outpath, "w", encoding="utf-8") as f:
            f.write(data)
        print(f"  Saved to {outpath}")
    except Exception as e:
        print(f"  WARNING: Could not fetch FAM55N: {e}")
        print("  Will use default values for synthetic household generation")


if __name__ == "__main__":
    # Parish-level data (real)
    fetch_population_by_age()
    fetch_population_by_ancestry()
    fetch_population_by_education()

    # Municipality-level data (for synthetic generation)
    fetch_income_municipality()
    fetch_household_municipality()

    print("\nDone fetching DST data.")
