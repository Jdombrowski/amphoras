from datetime import datetime, timedelta

from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator
from airflow.providers.postgres.hooks.postgres import PostgresHook

POSTGRES_CONN_ID = "amphoras_postgres"

default_args = {
    "owner": "amphoras",
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}


def fetch(**context):
    # Replace with real source: HTTP API, file, external DB, etc.
    data = [
        {"name": "Chardonnay", "category": "wine", "origin": "France"},
        {"name": "IPA", "category": "beer", "origin": "USA"},
    ]
    context["ti"].xcom_push(key="raw_data", value=data)


def transform(**context):
    raw = context["ti"].xcom_pull(key="raw_data", task_ids="fetch")
    transformed = [
        {**item, "name": item["name"].lower(), "ingested_at": datetime.utcnow().isoformat()}
        for item in raw
    ]
    context["ti"].xcom_push(key="transformed_data", value=transformed)


def load(**context):
    records = context["ti"].xcom_pull(key="transformed_data", task_ids="transform")
    hook = PostgresHook(postgres_conn_id=POSTGRES_CONN_ID)
    conn = hook.get_conn()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS beverages (
            id SERIAL PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT,
            origin TEXT,
            ingested_at TIMESTAMPTZ DEFAULT NOW()
        )
    """)
    for record in records:
        cursor.execute(
            "INSERT INTO beverages (name, category, origin, ingested_at) VALUES (%s, %s, %s, %s)",
            (record["name"], record["category"], record["origin"], record["ingested_at"]),
        )
    conn.commit()
    cursor.close()
    conn.close()


with DAG(
    dag_id="example_etl",
    description="Skeleton ETL: fetch -> transform -> load into Postgres",
    start_date=datetime(2025, 1, 1),
    schedule="@daily",
    default_args=default_args,
    catchup=False,
    tags=["example", "etl"],
) as dag:
    t_fetch = PythonOperator(task_id="fetch", python_callable=fetch)
    t_transform = PythonOperator(task_id="transform", python_callable=transform)
    t_load = PythonOperator(task_id="load", python_callable=load)

    t_fetch >> t_transform >> t_load # type: ignore # example dag
    
