# Airflow – Pull all countries

Apache Airflow runs the **pull all countries** pipeline: HDX country list → then regulations per country.

## Quick start

```bash
cd airflow

# Create .env with your user (so volume writes work)
echo "AIRFLOW_UID=$(id -u)" > .env
echo "AIRFLOW_GID=0" >> .env

# Init DB and create admin user (run once)
docker compose up airflow-init

# Start Airflow
docker compose up -d

# Open UI: http://localhost:9090
# Login: admin / admin
```

## Drag all countries

1. Open **http://localhost:9090**
2. Find the DAG **pull_all_countries**
3. Unpause it (toggle on the left)
4. Click **Trigger DAG** (play button) to run:
   - **extract_all_countries** – fetches all countries from HDX → `all_countries_hdx.json` / `.csv`
   - **extract_all_regulations** – for each country, fetches regulation datasets → `regulations_by_country/*.csv`

Output is written in the project root (same folder as `extract_all_countries.py`), because the project is mounted at `/data/project` inside the container.

## Stop

```bash
docker compose down
```

To remove DB and logs: `docker compose down -v`
