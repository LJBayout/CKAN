#!/usr/bin/env python3
"""
Pull oil/petroleum-related datasets from a CKAN catalog (HDX, data.gov, etc.).
Saves list to oil_datasets_ckan.json and oil_datasets_ckan.csv.
"""
import os
import json
import csv
import requests
from datetime import datetime

PROJECT_ROOT = os.environ.get("PROJECT_ROOT", os.path.dirname(os.path.abspath(__file__)))
OUTPUT_JSON = os.path.join(PROJECT_ROOT, "oil_datasets_ckan.json")
OUTPUT_CSV = os.path.join(PROJECT_ROOT, "oil_datasets_ckan.csv")

# CKAN API (HDX has oil/energy datasets; can switch to data_gov etc.)
CKAN_API = os.environ.get("OIL_CKAN_API", "https://data.humdata.org/api/3/action")
SEARCH_TERMS = ["oil", "petroleum", "hydrocarbon", "offshore oil", "oil gas", "oil and gas", "crude", "upstream"]
ROWS_PER_QUERY = 200


def search_packages(q: str, rows: int = ROWS_PER_QUERY) -> list:
    try:
        r = requests.get(
            f"{CKAN_API}/package_search",
            params={"q": q, "rows": rows},
            timeout=30,
        )
        r.raise_for_status()
        data = r.json()
        if data.get("success"):
            return data.get("result", {}).get("results", [])
    except Exception as e:
        print(f"   API error for q={q!r}: {e}")
    return []


def main():
    print("Oil/petroleum datasets from CKAN (HDX)")
    print(f"API: {CKAN_API}")
    seen_ids = set()
    all_datasets = []
    for term in SEARCH_TERMS:
        results = search_packages(term)
        for ds in results:
            if ds.get("id") in seen_ids:
                continue
            seen_ids.add(ds["id"])
            all_datasets.append({
                "id": ds.get("id"),
                "name": ds.get("name"),
                "title": ds.get("title"),
                "notes": (ds.get("notes") or "")[:500],
                "organization": (ds.get("organization") or {}).get("title", ""),
                "tags": ", ".join(t.get("name", "") for t in ds.get("tags", [])),
                "num_resources": len(ds.get("resources", [])),
                "url": f"https://data.humdata.org/dataset/{ds.get('name', '')}",
                "metadata_created": ds.get("metadata_created"),
            })
    print(f"Found {len(all_datasets)} unique datasets")
    os.makedirs(PROJECT_ROOT, exist_ok=True)
    out = {
        "metadata": {"source": CKAN_API, "extracted_at": datetime.now().isoformat(), "count": len(all_datasets)},
        "datasets": all_datasets,
    }
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    with open(OUTPUT_CSV, "w", encoding="utf-8", newline="") as f:
        if all_datasets:
            w = csv.DictWriter(f, fieldnames=all_datasets[0].keys())
            w.writeheader()
            w.writerows(all_datasets)
    print(f"Saved: {OUTPUT_JSON}, {OUTPUT_CSV}")


if __name__ == "__main__":
    main()
