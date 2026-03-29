"""
Generate realistic synthetic data for indicators not available at parish level:
  - Income (median disposable income)
  - Household size (average persons per household)

Uses education level as a proxy to create correlated income values.
Municipality-level averages from DST anchor the distributions.
"""

import csv
import json
import os
import random

RAW_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)

# Copenhagen averages (fallback values if DST data unavailable)
# Source: DST 2024 estimates
CPH_MEDIAN_INCOME_DKK = 280000  # Annual disposable income in DKK
CPH_AVG_HOUSEHOLD_SIZE = 1.85   # Persons per household

# Seed for reproducibility
random.seed(42)


def load_education_rates():
    """Load education data to use as proxy for income correlation."""
    edu_path = os.path.join(RAW_DIR, "kmst007a_education.csv")
    if not os.path.exists(edu_path):
        return {}

    parish_edu = {}
    with open(edu_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter=";")
        for row in reader:
            # Extract parish code from the SOGN field
            sogn_field = row.get("SOGN", "")
            parish_code = sogn_field.split(" ")[0] if sogn_field else ""
            if not parish_code.isdigit():
                continue

            edu_level = row.get("UDDANNELSEF", row.get("HFUDD", ""))
            try:
                value = int(row.get("INDHOLD", "0").strip())
            except (ValueError, AttributeError):
                value = 0

            if parish_code not in parish_edu:
                parish_edu[parish_code] = {"total": 0, "higher": 0}

            parish_edu[parish_code]["total"] += value

            # Higher education: bachelor's, master's, PhD
            higher_keywords = ["bachelor", "lang", "master", "ph.d", "forsker", "H50", "H60", "H70", "H80"]
            if any(kw in edu_level.lower() for kw in higher_keywords):
                parish_edu[parish_code]["higher"] += value

    # Compute higher education rate per parish
    edu_rates = {}
    for code, counts in parish_edu.items():
        if counts["total"] > 0:
            edu_rates[code] = counts["higher"] / counts["total"]
        else:
            edu_rates[code] = 0.3  # Default

    return edu_rates


def generate_income(parish_codes, edu_rates):
    """
    Generate synthetic income per parish.
    Higher education rate → higher income, with random noise.
    """
    incomes = {}
    avg_edu = sum(edu_rates.values()) / len(edu_rates) if edu_rates else 0.3

    for code in parish_codes:
        edu_rate = edu_rates.get(code, avg_edu)

        # Scale income based on education deviation from mean
        edu_factor = 1.0 + (edu_rate - avg_edu) * 2.0  # +/- based on education
        noise = random.uniform(-0.15, 0.15)
        income = int(CPH_MEDIAN_INCOME_DKK * edu_factor * (1 + noise))

        # Clamp to reasonable range
        income = max(180000, min(450000, income))
        incomes[code] = income

    return incomes


def generate_household_size(parish_codes, edu_rates):
    """
    Generate synthetic household size per parish.
    Slight variance around the Copenhagen average.
    Areas with higher education tend to have slightly smaller households.
    """
    households = {}
    avg_edu = sum(edu_rates.values()) / len(edu_rates) if edu_rates else 0.3

    for code in parish_codes:
        edu_rate = edu_rates.get(code, avg_edu)

        # Higher education areas tend toward smaller households
        edu_factor = 1.0 - (edu_rate - avg_edu) * 0.5
        noise = random.uniform(-0.1, 0.1)
        hh_size = CPH_AVG_HOUSEHOLD_SIZE * edu_factor * (1 + noise)

        # Clamp to reasonable range
        hh_size = max(1.3, min(2.8, round(hh_size, 2)))
        households[code] = hh_size

    return households


def get_parish_codes():
    """Get list of parish codes from available data files."""
    # Try education data first
    edu_path = os.path.join(RAW_DIR, "kmst007a_education.csv")
    if os.path.exists(edu_path):
        codes = set()
        with open(edu_path, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f, delimiter=";")
            for row in reader:
                sogn = row.get("SOGN", "")
                code = sogn.split(" ")[0] if sogn else ""
                if code.isdigit():
                    codes.add(code)
        if codes:
            return sorted(codes)

    # Try ancestry data
    anc_path = os.path.join(RAW_DIR, "kmsta001_ancestry.csv")
    if os.path.exists(anc_path):
        codes = set()
        with open(anc_path, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f, delimiter=";")
            for row in reader:
                sogn = row.get("SOGN", "")
                code = sogn.split(" ")[0] if sogn else ""
                if code.isdigit():
                    codes.add(code)
        if codes:
            return sorted(codes)

    # Fallback: generate codes for typical Copenhagen parishes
    print("WARNING: No DST data found. Using default parish code range.")
    return [str(c) for c in range(7001, 7090)]


if __name__ == "__main__":
    print("Generating synthetic income and household data...")

    parish_codes = get_parish_codes()
    print(f"  Found {len(parish_codes)} parish codes")

    edu_rates = load_education_rates()
    print(f"  Loaded education rates for {len(edu_rates)} parishes")

    incomes = generate_income(parish_codes, edu_rates)
    household_sizes = generate_household_size(parish_codes, edu_rates)

    # Save as CSV
    outpath = os.path.join(RAW_DIR, "synthetic_data.csv")
    with open(outpath, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["parish_code", "median_income_dkk", "avg_household_size"])
        for code in parish_codes:
            writer.writerow([
                code,
                incomes.get(code, CPH_MEDIAN_INCOME_DKK),
                household_sizes.get(code, CPH_AVG_HOUSEHOLD_SIZE),
            ])

    print(f"  Saved synthetic data to {outpath}")
    if incomes:
        print(f"  Income range: {min(incomes.values()):,} - {max(incomes.values()):,} DKK")
        print(f"  Household range: {min(household_sizes.values())} - {max(household_sizes.values())}")
    else:
        print("  WARNING: No parish codes found, synthetic data is empty")
