"""
Fetch geographic boundaries for Copenhagen parishes (sogne) and districts (bydele).
Sources:
  - Parishes: Dataforsyningen API (DAGI)
  - Districts: Copenhagen Municipality WFS
"""

import json
import os
import requests

RAW_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)

# Copenhagen municipality code
CPH_MUNICIPALITY_CODE = "0101"


def fetch_parishes():
    """Fetch parish boundaries from Dataforsyningen and filter to Copenhagen."""
    print("Fetching parish boundaries from Dataforsyningen...")

    url = "https://api.dataforsyningen.dk/sogne"
    params = {"format": "geojson"}

    resp = requests.get(url, params=params, timeout=60)
    resp.raise_for_status()
    all_parishes = resp.json()

    # Filter to Copenhagen municipality parishes
    # Copenhagen parishes have codes starting with 70xx
    cph_features = []
    for feature in all_parishes["features"]:
        props = feature.get("properties", {})
        kode = str(props.get("kode", ""))
        # Copenhagen parishes are in the 7000-range
        if kode.startswith("70") or kode.startswith("71"):
            cph_features.append(feature)

    if not cph_features:
        # Fallback: try filtering by checking if the parish intersects Copenhagen
        # by looking at the kommune property
        for feature in all_parishes["features"]:
            props = feature.get("properties", {})
            # Some APIs include municipality info
            kommune = props.get("kommune", {})
            if isinstance(kommune, dict) and kommune.get("kode") == CPH_MUNICIPALITY_CODE:
                cph_features.append(feature)
            elif isinstance(kommune, str) and kommune == CPH_MUNICIPALITY_CODE:
                cph_features.append(feature)

    if not cph_features:
        print(f"WARNING: Could not filter parishes for Copenhagen. "
              f"Total parishes found: {len(all_parishes['features'])}. "
              f"Saving all and will filter in process_data.py")
        cph_geojson = all_parishes
    else:
        cph_geojson = {
            "type": "FeatureCollection",
            "features": cph_features
        }

    outpath = os.path.join(RAW_DIR, "parishes.geojson")
    with open(outpath, "w", encoding="utf-8") as f:
        json.dump(cph_geojson, f, ensure_ascii=False)

    print(f"Saved {len(cph_geojson['features'])} parish boundaries to {outpath}")
    return cph_geojson


def fetch_bydele():
    """Fetch Copenhagen district (bydel) boundaries from KK WFS."""
    print("Fetching district boundaries from Copenhagen Municipality WFS...")

    url = (
        "https://wfs-kbhkort.kk.dk/k101/ows"
        "?service=WFS&version=1.0.0&request=GetFeature"
        "&typeName=k101:bydel&outputFormat=json&SRSNAME=EPSG:4326"
    )

    resp = requests.get(url, timeout=60)
    resp.raise_for_status()
    bydele = resp.json()

    outpath = os.path.join(RAW_DIR, "bydele.geojson")
    with open(outpath, "w", encoding="utf-8") as f:
        json.dump(bydele, f, ensure_ascii=False)

    n = len(bydele.get("features", []))
    print(f"Saved {n} district boundaries to {outpath}")
    return bydele


if __name__ == "__main__":
    try:
        fetch_parishes()
    except Exception as e:
        print(f"ERROR fetching parishes: {e}")
        print("Will try fallback in process_data.py")

    try:
        fetch_bydele()
    except Exception as e:
        print(f"ERROR fetching bydele: {e}")
