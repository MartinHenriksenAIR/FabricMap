"""
FabricMap API — serves enriched Copenhagen parish GeoJSON and analytics.
"""

import csv
import io
import json
import os

from fastapi import FastAPI, Query, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="FabricMap API", version="0.1.0")

# CORS for frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load processed GeoJSON at startup
DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "processed", "parishes.geojson")
GEODATA = None
FEATURES_BY_CODE = {}


@app.on_event("startup")
def load_data():
    global GEODATA, FEATURES_BY_CODE
    if os.path.exists(DATA_PATH):
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            GEODATA = json.load(f)
        for feature in GEODATA["features"]:
            code = feature["properties"].get("parish_code")
            if code:
                FEATURES_BY_CODE[code] = feature
        print(f"Loaded {len(FEATURES_BY_CODE)} parishes")
    else:
        print(f"WARNING: {DATA_PATH} not found. Run the data pipeline first.")
        GEODATA = {"type": "FeatureCollection", "features": []}


# --- API Endpoints ---


@app.get("/api/geodata")
def get_geodata():
    """Return the full processed GeoJSON with all indicators."""
    return GEODATA


@app.get("/api/zone/{parish_code}")
def get_zone(parish_code: str):
    """Return detailed stats for a single parish."""
    feature = FEATURES_BY_CODE.get(parish_code)
    if not feature:
        return {"error": f"Parish {parish_code} not found"}

    props = feature["properties"]

    return {
        "parish_code": props.get("parish_code"),
        "parish_name": props.get("parish_name"),
        "population": props.get("population"),
        "density": props.get("density"),
        "diversity_index": props.get("diversity_index"),
        "education_rate": props.get("education_rate"),
        "median_income": props.get("median_income"),
        "avg_household_size": props.get("avg_household_size"),
        "income_estimated": props.get("income_estimated", False),
        "household_estimated": props.get("household_estimated", False),
        "age_distribution": {
            "0-17": props.get("age_0_17"),
            "18-29": props.get("age_18_29"),
            "30-49": props.get("age_30_49"),
            "50-64": props.get("age_50_64"),
            "65+": props.get("age_65_plus"),
        },
        "ancestry_breakdown": props.get("ancestry_breakdown", {}),
        "education_breakdown": props.get("education_breakdown", {}),
    }


@app.get("/api/summary")
def get_summary():
    """Return aggregated statistics across all parishes."""
    features = GEODATA.get("features", [])
    if not features:
        return {"error": "No data loaded"}

    total_pop = 0
    weighted_income = 0
    weighted_education = 0
    weighted_diversity = 0
    weighted_household = 0
    densities = []
    count = 0

    for f in features:
        p = f["properties"]
        pop = p.get("population")
        if pop is None or pop == 0:
            continue

        count += 1
        total_pop += pop
        weighted_income += (p.get("median_income") or 0) * pop
        weighted_education += (p.get("education_rate") or 0) * pop
        weighted_diversity += (p.get("diversity_index") or 0) * pop
        weighted_household += (p.get("avg_household_size") or 0) * pop
        if p.get("density"):
            densities.append(p["density"])

    if total_pop == 0:
        return {"error": "No population data"}

    return {
        "total_population": total_pop,
        "parish_count": count,
        "avg_income": round(weighted_income / total_pop),
        "avg_education_rate": round(weighted_education / total_pop, 4),
        "avg_diversity_index": round(weighted_diversity / total_pop, 4),
        "avg_household_size": round(weighted_household / total_pop, 2),
        "avg_density": round(sum(densities) / len(densities), 1) if densities else None,
        "min_density": round(min(densities), 1) if densities else None,
        "max_density": round(max(densities), 1) if densities else None,
    }


@app.get("/api/export")
def export_csv(zones: str = Query(default="")):
    """Export parish data as CSV. Optional: ?zones=7001,7002,7003"""
    zone_list = [z.strip() for z in zones.split(",") if z.strip()] if zones else None

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "parish_code", "parish_name", "population", "density",
        "diversity_index", "education_rate", "median_income",
        "avg_household_size", "age_0_17", "age_18_29",
        "age_30_49", "age_50_64", "age_65_plus",
    ])

    for feature in GEODATA.get("features", []):
        p = feature["properties"]
        code = p.get("parish_code")

        if zone_list and code not in zone_list:
            continue

        writer.writerow([
            code,
            p.get("parish_name", ""),
            p.get("population", ""),
            p.get("density", ""),
            p.get("diversity_index", ""),
            p.get("education_rate", ""),
            p.get("median_income", ""),
            p.get("avg_household_size", ""),
            p.get("age_0_17", ""),
            p.get("age_18_29", ""),
            p.get("age_30_49", ""),
            p.get("age_50_64", ""),
            p.get("age_65_plus", ""),
        ])

    content = output.getvalue()
    return Response(
        content=content,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=fabricmap_export.csv"},
    )


# Serve frontend build (production mode)
FRONTEND_DIST = os.path.join(os.path.dirname(__file__), "..", "frontend", "dist")
if os.path.isdir(FRONTEND_DIST):
    app.mount("/", StaticFiles(directory=FRONTEND_DIST, html=True), name="frontend")
