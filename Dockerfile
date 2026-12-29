FROM apache/airflow:3.3.0-python3.11

USER root

# Copy Ro-dou core files from the host Docker context
COPY src /opt/airflow/dags/ro_dou_src
COPY dag_confs/examples_and_tests /opt/airflow/dags/ro_dou/dag_confs
COPY dag_load_inlabs /opt/airflow/dags/ro_dou/dag_load_inlabs

RUN chown -R airflow /opt/airflow

# Ensure the dags and ro_dou_src packages are importable in container Python
ENV PYTHONPATH="/opt/airflow/dags:/opt/airflow:$PYTHONPATH"

# Install additional Airflow dependencies
USER airflow

COPY requirements-uninstall.txt .
RUN uv pip uninstall -r requirements-uninstall.txt && \
  uv pip install --no-cache \
  apache-airflow-providers-microsoft-mssql==4.7.0 \
  apache-airflow-providers-common-sql==2.0.3

# Copy and install requirements.txt
COPY requirements.txt .
RUN uv pip install --no-cache -r requirements.txt

ARG AI_PROVIDERS=""

COPY requirements-ai.txt .

RUN uv pip install --no-cache -r requirements-ai.txt

# Sobrescreve os metadados OCI herdados da imagem do Airflow
ARG VERSION=""
ARG REVISION=""
LABEL org.opencontainers.image.title="Ro-DOU" \
  org.opencontainers.image.description="Gerador de DAGs no Apache Airflow para fazer clipping do Diário Oficial da União" \
  org.opencontainers.image.authors="https://github.com/gestaogovbr/Ro-dou" \
  org.opencontainers.image.vendor="Ministério da Gestão e da Inovação em Serviços Públicos" \
  org.opencontainers.image.licenses="GPL-3.0" \
  org.opencontainers.image.url="https://github.com/gestaogovbr/Ro-dou" \
  org.opencontainers.image.documentation="https://gestaogovbr.github.io/Ro-dou/" \
  org.opencontainers.image.source="https://github.com/gestaogovbr/Ro-dou" \
  org.opencontainers.image.version="${VERSION}" \
  org.opencontainers.image.ref.name="${VERSION}" \
  org.opencontainers.image.revision="${REVISION}"
