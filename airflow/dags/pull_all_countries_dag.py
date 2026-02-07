"""
DAG: Pull all countries from HDX, then regulations per country.
Run from Airflow UI: trigger "pull_all_countries" to drag all countries.
"""
from datetime import datetime
import os

from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT_ROOT = os.environ.get("PROJECT_ROOT", "/data/project")

with DAG(
    dag_id="pull_all_countries",
    schedule=None,
    start_date=datetime(2025, 1, 1),
    catchup=False,
    tags=["hdx", "countries", "regulations"],
) as dag:
    # Step 1: Extract all country metadata from HDX
    extract_countries = BashOperator(
        task_id="extract_all_countries",
        bash_command=f"cd {PROJECT_ROOT} && PROJECT_ROOT={PROJECT_ROOT} python3 extract_all_countries.py",
        env={"PROJECT_ROOT": PROJECT_ROOT},
    )

    # Step 2: For each country, pull regulations (depends on countries JSON)
    extract_regulations = BashOperator(
        task_id="extract_all_regulations",
        bash_command=f"cd {PROJECT_ROOT} && PROJECT_ROOT={PROJECT_ROOT} python3 extract_all_regulations.py",
        env={"PROJECT_ROOT": PROJECT_ROOT},
    )

    extract_countries >> extract_regulations
