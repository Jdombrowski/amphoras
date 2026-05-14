FROM apache/airflow:2.10.3-python3.12

USER root
RUN apt-get update && apt-get install -y curl && \
    curl -LsSf https://astral.sh/uv/install.sh | sh && \
    rm -rf /var/lib/apt/lists/*

COPY pyproject.toml /opt/airflow/

RUN uv pip install --system --no-cache \
    "apache-airflow-providers-postgres>=5.12.0" \
    "apache-airflow-providers-http>=4.12.0" \
    "psycopg2-binary>=2.9.9" \
    "requests>=2.32.0"

USER airflow
