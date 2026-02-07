"""
DAG: Pull oil data (no humanitarian/country data).
1) Regulatory pages from BSEE, BOEM, NSTA, ANP, etc. → oilfield_compliance.csv
2) Oil/petroleum datasets from CKAN (HDX) → oil_datasets_ckan.json / .csv
"""
from datetime import datetime
import os

from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT_ROOT = os.environ.get("PROJECT_ROOT", "/data/project")

with DAG(
    dag_id="pull_oil_data",
    schedule=None,
    start_date=datetime(2025, 1, 1),
    catchup=False,
    tags=["oil", "compliance", "regulations"],
) as dag:
    fetch_oil_compliance = BashOperator(
        task_id="fetch_oilfield_compliance",
        bash_command=(
            f"cd {PROJECT_ROOT} && "
            "python3 oilfield_compliance_fetch.py --format csv --output oilfield_compliance.csv "
            "--sources oilfield_sources.json"
        ),
        env={"PROJECT_ROOT": PROJECT_ROOT},
    )
    fetch_oil_ckan = BashOperator(
        task_id="fetch_oil_datasets_ckan",
        bash_command=f"cd {PROJECT_ROOT} && PROJECT_ROOT={PROJECT_ROOT} python3 extract_oil_datasets_ckan.py",
        env={"PROJECT_ROOT": PROJECT_ROOT},
    )
    # Both run in parallel (no dependency between them)
