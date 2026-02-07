"""
Shared CKAN config for the whole app. Loads from .env in project root.
All scripts should use: from ckan_config import CKAN_URL, CKAN_API_KEY
"""
import os

# Load .env from same dir or parent (project root)
_here = os.path.dirname(os.path.abspath(__file__))
_env_path = os.path.join(_here, ".env")
if os.path.isfile(_env_path):
    with open(_env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

CKAN_URL = os.environ.get("CKAN_URL", "https://localhost:8443")
CKAN_API_KEY = os.environ.get(
    "CKAN_API_KEY",
    "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJqdGkiOiJTZ3JuaGFwSUpzZlBJTUFKM25NNXp0eEtFZktNR0k4cDZHZnBOSUxhb2VvIiwiaWF0IjoxNzcwMzU1NTM1fQ.eieTn9Ld_UPcy3H8XCj5dV44NSQ_yeDevncKNlImI4U",
)
API_BASE = f"{CKAN_URL}/api/3/action"
