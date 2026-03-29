"""
Join geographic boundaries with demographic data and compute derived indicators.
Produces the final enriched parishes.geojson used by the API.

Indicators per parish:
  - population: total population
  - density: population per km2
  - diversity_index: Simpson's Diversity Index (0-1, higher = more diverse)
  - education_rate: fraction with bachelor's or above
  - age_0_17, age_18_29, age_30_49, age_50_64, age_65_plus: age distribution (fractions)
  - median_income: synthetic median disposable income in DKK (estimated)
  - avg_household_size: synthetic average persons per household (estimated)
"""

import csv
import json
import math
import os

RAW_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
PROCESSED_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "processed")
os.makedirs(PROCESSED_DIR, exist_ok=True)


def load_geojson(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_csv_data(path, delimiter=";"):
    """Load CSV and return list of dicts."""
    if not os.path.exists(path):
        print(f"  WARNING: {path} not found")
        return []
    with open(path, "r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter=delimiter))


def extract_parish_code(sogn_field):
    """Extract numeric parish code from DST SOGN field like '7001 Vor Frue'."""
    if not sogn_field:
        return None
    parts = sogn_field.strip().split(" ")
    code = parts[0]
    return code if code.isdigit() else None


def compute_area_km2(feature):
    """Approximate area in km2 from GeoJSON geometry."""
    try:
        from shapely.geometry import shape
        geom = shape(feature["geometry"])
        # Approximate: 1 degree lat ≈ 111km, 1 degree lon ≈ 56km at 55.7°N
        # Use a rough planar approximation
        lat_scale = 111.0
        lon_scale = 56.0
        # Scale the geometry coordinates to approximate km
        area_deg2 = geom.area
        area_km2 = area_deg2 * lat_scale * lon_scale
        return round(area_km2, 4)
    except Exception:
        return None


def parse_population_age(rows):
    """Parse KM5 data into {parish_code: {age_group: count}}."""
    data = {}
    for row in rows:
        code = extract_parish_code(row.get("SOGN", ""))
        if not code:
            continue
        age = row.get("ALDER", "").strip()
        try:
            value = int(row.get("INDHOLD", "0").strip())
        except (ValueError, AttributeError):
            value = 0

        if code not in data:
            data[code] = {}
        data[code][age] = value

    return data


def parse_ancestry(rows):
    """Parse KMSTA001 data into {parish_code: {ancestry: count}}."""
    data = {}
    for row in rows:
        code = extract_parish_code(row.get("SOGN", ""))
        if not code:
            continue
        ancestry = row.get("HERKOMST", "").strip()
        try:
            value = int(row.get("INDHOLD", "0").strip())
        except (ValueError, AttributeError):
            value = 0

        if code not in data:
            data[code] = {}
        data[code][ancestry] = value

    return data


def parse_education(rows):
    """Parse KMST007A data into {parish_code: {education_level: count}}."""
    data = {}
    for row in rows:
        code = extract_parish_code(row.get("SOGN", ""))
        if not code:
            continue
        edu = row.get("UDDANNELSEF", row.get("HFUDD", "")).strip()
        try:
            value = int(row.get("INDHOLD", "0").strip())
        except (ValueError, AttributeError):
            value = 0

        if code not in data:
            data[code] = {}
        data[code][edu] = value

    return data


def parse_synthetic(path):
    """Load synthetic data CSV."""
    data = {}
    if not os.path.exists(path):
        return data
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            code = row["parish_code"]
            data[code] = {
                "median_income": int(row["median_income_dkk"]),
                "avg_household_size": float(row["avg_household_size"]),
            }
    return data


def simpsons_diversity(counts):
    """
    Compute Simpson's Diversity Index.
    D = 1 - sum(n_i * (n_i - 1)) / (N * (N - 1))
    Returns 0-1, where 1 = maximum diversity.
    """
    total = sum(counts.values())
    if total <= 1:
        return 0.0
    numerator = sum(n * (n - 1) for n in counts.values())
    denominator = total * (total - 1)
    return round(1.0 - numerator / denominator, 4)


def compute_age_distribution(age_data):
    """
    Compute age band fractions from DST age data.
    DST uses single-year ages or age groups.
    """
    bands = {
        "age_0_17": 0,
        "age_18_29": 0,
        "age_30_49": 0,
        "age_50_64": 0,
        "age_65_plus": 0,
    }
    total = 0

    for age_key, count in age_data.items():
        # Clean the age key: remove " years", "and over", etc.
        cleaned = age_key.lower().replace(" years", "").replace(" and over", "+").strip()

        try:
            age = int(cleaned)
        except ValueError:
            if "-" in cleaned:
                parts = cleaned.split("-")
                try:
                    age = (int(parts[0].strip()) + int(parts[1].strip())) // 2
                except ValueError:
                    continue
            elif cleaned.endswith("+"):
                try:
                    age = int(cleaned.replace("+", ""))
                except ValueError:
                    continue
            else:
                continue

        total += count
        if age <= 17:
            bands["age_0_17"] += count
        elif age <= 29:
            bands["age_18_29"] += count
        elif age <= 49:
            bands["age_30_49"] += count
        elif age <= 64:
            bands["age_50_64"] += count
        else:
            bands["age_65_plus"] += count

    if total > 0:
        return {k: round(v / total, 4) for k, v in bands.items()}, total
    return bands, 0


def compute_education_rate(edu_data):
    """Compute fraction with higher education (bachelor's or above)."""
    total = sum(edu_data.values())
    if total == 0:
        return 0.0

    higher = 0
    higher_keywords = ["bachelor", "lang", "master", "ph.d", "forsker",
                        "long", "medium", "mellemlang", "H50", "H60", "H70", "H80"]
    for level, count in edu_data.items():
        if any(kw in level.lower() for kw in higher_keywords):
            higher += count

    return round(higher / total, 4)


def get_parish_code_from_feature(feature):
    """Extract parish code from a GeoJSON feature."""
    props = feature.get("properties", {})
    # Try various property names
    for key in ["kode", "SOGNEKODE", "sognenr", "SOGN", "nr", "id"]:
        val = props.get(key)
        if val is not None:
            code = str(val).strip()
            if code.isdigit():
                return code
    return None


def get_parish_name_from_feature(feature):
    """Extract parish name from a GeoJSON feature."""
    props = feature.get("properties", {})
    for key in ["navn", "SOGNENAVN", "name", "label"]:
        val = props.get(key)
        if val:
            return str(val).strip()
    return "Unknown"


def main():
    print("Processing data into final GeoJSON...\n")

    # Load geographic boundaries
    parish_path = os.path.join(RAW_DIR, "parishes.geojson")
    bydele_path = os.path.join(RAW_DIR, "bydele.geojson")

    if os.path.exists(parish_path):
        geo = load_geojson(parish_path)
        print(f"Loaded {len(geo['features'])} parish boundaries")
    elif os.path.exists(bydele_path):
        print("WARNING: Using bydele (districts) as fallback")
        geo = load_geojson(bydele_path)
        print(f"Loaded {len(geo['features'])} district boundaries")
    else:
        print("ERROR: No geographic boundaries found. Run fetch_geo.py first.")
        return

    # Load demographic data
    pop_rows = load_csv_data(os.path.join(RAW_DIR, "km5_population_age.csv"))
    anc_rows = load_csv_data(os.path.join(RAW_DIR, "kmsta001_ancestry.csv"))
    edu_rows = load_csv_data(os.path.join(RAW_DIR, "kmst007a_education.csv"))

    pop_data = parse_population_age(pop_rows)
    anc_data = parse_ancestry(anc_rows)
    edu_data = parse_education(edu_rows)
    syn_data = parse_synthetic(os.path.join(RAW_DIR, "synthetic_data.csv"))

    print(f"\nParsed data for:")
    print(f"  Population/age: {len(pop_data)} parishes")
    print(f"  Ancestry: {len(anc_data)} parishes")
    print(f"  Education: {len(edu_data)} parishes")
    print(f"  Synthetic: {len(syn_data)} parishes")

    # Enrich GeoJSON features
    matched = 0
    unmatched = 0

    for feature in geo["features"]:
        code = get_parish_code_from_feature(feature)
        name = get_parish_name_from_feature(feature)
        area_km2 = compute_area_km2(feature)

        props = feature["properties"]
        props["parish_code"] = code
        props["parish_name"] = name

        if code and code in pop_data:
            matched += 1

            # Population and age distribution
            age_dist, total_pop = compute_age_distribution(pop_data.get(code, {}))
            props["population"] = total_pop
            props["density"] = round(total_pop / area_km2, 1) if area_km2 else None
            props.update(age_dist)

            # Diversity index from ancestry
            ancestry = anc_data.get(code, {})
            props["diversity_index"] = simpsons_diversity(ancestry)

            # Education rate
            education = edu_data.get(code, {})
            props["education_rate"] = compute_education_rate(education)

            # Synthetic data
            synthetic = syn_data.get(code, {})
            props["median_income"] = synthetic.get("median_income", 280000)
            props["avg_household_size"] = synthetic.get("avg_household_size", 1.85)
            props["income_estimated"] = True
            props["household_estimated"] = True

            # Raw breakdowns for detail panel
            props["ancestry_breakdown"] = ancestry
            props["education_breakdown"] = education
        else:
            unmatched += 1
            # Set defaults for unmatched parishes
            props["population"] = None
            props["density"] = None
            props["diversity_index"] = None
            props["education_rate"] = None
            props["median_income"] = None
            props["avg_household_size"] = None
            props["age_0_17"] = None
            props["age_18_29"] = None
            props["age_30_49"] = None
            props["age_50_64"] = None
            props["age_65_plus"] = None

    print(f"\nMatched: {matched}, Unmatched: {unmatched}")

    # Simplify geometries if file is too large
    output = json.dumps(geo, ensure_ascii=False)
    size_kb = len(output.encode("utf-8")) / 1024
    print(f"Output size: {size_kb:.0f} KB")

    if size_kb > 500:
        print("Simplifying geometries...")
        try:
            from shapely.geometry import shape, mapping
            for feature in geo["features"]:
                geom = shape(feature["geometry"])
                simplified = geom.simplify(0.0005, preserve_topology=True)
                feature["geometry"] = mapping(simplified)
            output = json.dumps(geo, ensure_ascii=False)
            new_size = len(output.encode("utf-8")) / 1024
            print(f"Simplified: {size_kb:.0f} KB → {new_size:.0f} KB")
        except ImportError:
            print("shapely not available, skipping simplification")

    # Write final GeoJSON
    outpath = os.path.join(PROCESSED_DIR, "parishes.geojson")
    with open(outpath, "w", encoding="utf-8") as f:
        f.write(output)

    print(f"\nFinal GeoJSON saved to {outpath}")


if __name__ == "__main__":
    main()
