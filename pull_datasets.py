#!/usr/bin/env python3
"""
Browse and pull datasets from PUBLIC CKAN catalogs (HDX, Data.gov, Dados.gov.br).
Menu of datasets from the chosen catalog — not your local instance.
"""

import os
import re
import requests
import json
import urllib3
from pathlib import Path
from typing import List, Dict, Optional, Any
from urllib.parse import urlparse, unquote

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- Config: whole app uses .env via ckan_config ---
from ckan_config import CKAN_URL, CKAN_API_KEY, API_BASE
OUTPUT_DIR = Path("pulled_datasets")
VERIFY_SSL = False  # set True for remote CKAN

# Public CKAN catalogs (external open data). "local" = your own instance.
SOURCES = {
    "hdx": {"name": "HDX (Humanitarian Data Exchange)", "url": "https://data.humdata.org", "api": "https://data.humdata.org/api/3/action", "verify_ssl": True},
    "data_gov": {"name": "Data.gov (USA)", "url": "https://catalog.data.gov", "api": "https://catalog.data.gov/api/3/action", "verify_ssl": True},
    "dados_gov_br": {"name": "Dados.gov.br (Brasil)", "url": "https://dados.gov.br", "api": "https://dados.gov.br/api/3/action", "verify_ssl": True},
    "local": {"name": "My local CKAN", "url": CKAN_URL, "api": API_BASE, "verify_ssl": False},
}
SOURCE_ORDER = ("hdx", "data_gov", "dados_gov_br", "local")


def _get(source: str, endpoint: str, params: Optional[Dict] = None) -> Optional[Any]:
    """GET request to CKAN API."""
    info = SOURCES.get(source, SOURCES["local"])
    url = f"{info['api']}/{endpoint}"
    try:
        r = requests.get(url, params=params or {}, verify=info["verify_ssl"], timeout=30)
        r.raise_for_status()
        data = r.json()
        if data.get("success"):
            return data.get("result")
        return None
    except Exception as e:
        print(f"   ❌ API error: {e}")
        return None


def list_datasets(source: str, q: str = "", rows: int = 1000) -> List[Dict]:
    """List datasets (packages) from the chosen CKAN source."""
    # package_search returns full objects and supports query
    result = _get(source, "package_search", {"q": q or "*:*", "rows": rows})
    if not result:
        return []
    return result.get("results", [])


def get_package(source: str, name_or_id: str) -> Optional[Dict]:
    """Get full package (dataset) by name or id."""
    return _get(source, "package_show", {"id": name_or_id})


def safe_filename(s: str) -> str:
    """Make a safe filename from a string."""
    s = re.sub(r'[^\w\s\-\.]', '', s)
    return re.sub(r'[\s\-]+', '_', s).strip('_') or 'resource'


def download_resource(url: str, dest_path: Path, verify: bool = False) -> bool:
    """Download a resource URL to dest_path."""
    try:
        r = requests.get(url, stream=True, verify=verify, timeout=60)
        r.raise_for_status()
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        with open(dest_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)
        return True
    except Exception as e:
        print(f"      ⚠️  Could not download {url}: {e}")
        return False


def pull_dataset(source: str, package: Dict, download_resources: bool = True) -> Path:
    """
    Save dataset metadata and optionally download all resources.
    Returns the directory path where data was saved.
    """
    name = package.get("name", "unknown")
    pkg_dir = OUTPUT_DIR / safe_filename(name)
    pkg_dir.mkdir(parents=True, exist_ok=True)

    # Save full package JSON
    meta_path = pkg_dir / "package.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(package, f, indent=2, ensure_ascii=False)
    print(f"   📄 {meta_path}")

    info = SOURCES.get(source, SOURCES["local"])
    verify = info["verify_ssl"]

    if download_resources:
        resources = package.get("resources", [])
        for i, res in enumerate(resources):
            url = res.get("url")
            if not url or url.startswith("mailto:"):
                continue
            res_name = res.get("name") or f"resource_{i}"
            # Infer extension from format or URL
            fmt = (res.get("format") or "").strip().upper()
            ext = f".{fmt.lower()}" if fmt else ""
            if not ext:
                path = urlparse(url).path
                ext = Path(unquote(path)).suffix or ".bin"
            fname = safe_filename(res_name) + ext
            dest = pkg_dir / fname
            print(f"   ⬇️  {res_name} -> {dest.name} ... ", end="", flush=True)
            if download_resource(url, dest, verify=verify):
                print("OK")
            else:
                print("skip")

    return pkg_dir


def parse_selection(raw: str, max_num: int) -> List[int]:
    """Parse input like '1 3 5' or '1-5' or 'all' into list of 1-based indices."""
    raw = raw.strip().lower()
    if raw == "all":
        return list(range(1, max_num + 1))
    indices = []
    for part in raw.split():
        part = part.strip()
        if "-" in part:
            a, b = part.split("-", 1)
            try:
                lo, hi = int(a.strip()), int(b.strip())
                for i in range(max(1, lo), min(max_num, hi) + 1):
                    indices.append(i)
            except ValueError:
                continue
        else:
            try:
                i = int(part)
                if 1 <= i <= max_num:
                    indices.append(i)
            except ValueError:
                continue
    return sorted(set(indices))


def main():
    import sys
    source = "hdx"
    if len(sys.argv) > 1 and sys.argv[1] in SOURCES:
        source = sys.argv[1]
    else:
        print()
        print("   Which CKAN catalog? (public open data)")
        for i, key in enumerate(SOURCE_ORDER, 1):
            print(f"   {i}. {SOURCES[key]['name']}")
        pick = input("   Number [1]: ").strip() or "1"
        try:
            idx = int(pick)
            if 1 <= idx <= len(SOURCE_ORDER):
                source = SOURCE_ORDER[idx - 1]
        except ValueError:
            pass

    info = SOURCES[source]
    print()
    print("=" * 60)
    print("📦 CKAN catalog datasets – choose what to pull")
    print("=" * 60)
    print(f"   Catalog: {info['name']}")
    print("=" * 60)
    q = input("   Search filter (optional, e.g. health, brazil; Enter = list all): ").strip()
    print("   Loading ...")

    datasets = list_datasets(source=source, q=q or "*:*")
    if not datasets:
        if source == "local":
            print("   No datasets found. Is CKAN running? (cd ckan-docker && docker-compose ps)")
        else:
            print("   No datasets found. Check network or try a different search.")
        return

    print(f"\n   Found {len(datasets)} dataset(s):\n")
    for i, ds in enumerate(datasets, 1):
        title = (ds.get("title") or ds.get("name", ""))[:50]
        org = (ds.get("organization", {}) or {}).get("title", "")
        if isinstance(org, dict):
            org = org.get("title", "")
        nres = len(ds.get("resources") or [])
        print(f"   {i:3d}. {title}")
        print(f"       name: {ds.get('name', '')}  |  org: {org or '-'}  |  resources: {nres}")

    print()
    print("   Enter which to pull: numbers (e.g. 1 3 5), range (e.g. 1-5), or 'all'")
    choice = input("   Your choice: ").strip() or "all"
    indices = parse_selection(choice, len(datasets))
    if not indices:
        print("   No valid selection. Exiting.")
        return

    download = input("   Download resource files (CSV, etc.) too? [Y/n]: ").strip().lower() != "n"
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print()
    for i in indices:
        ds = datasets[i - 1]
        name = ds.get("name", "")
        full = get_package(source, name)
        if not full:
            full = ds
        print(f"   Pulling: {full.get('title', name)}")
        pull_dataset(source, full, download_resources=download)

    print()
    print(f"   Done. Data under: {OUTPUT_DIR.absolute()}")
    print()


if __name__ == "__main__":
    main()
