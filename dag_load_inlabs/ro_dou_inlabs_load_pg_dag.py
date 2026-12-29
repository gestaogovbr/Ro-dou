"""Airflow DAG to download yml files from INLABS and store data into
Postgres db.
"""

import os

import sys
import shutil
import logging
from datetime import datetime, timedelta


from airflow.sdk.definitions.asset import Dataset
from airflow.sdk import Metadata, dag, task
from airflow.sdk import get_current_context, Variable
from airflow.providers.common.sql.operators.sql import SQLCheckOperator


from ro_dou_src.utils.open_search.config import RO_DOU_INLABS_USE_OPENSEARCH  # type: ignore

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

# Constants

DEST_DIR = "download_inlabs"
DEST_CONN_ID = "inlabs_db"
INLABS_CONN_ID = "inlabs_portal"
STG_TABLE = "dou_inlabs.article_raw"


def _upsert_on_conflict(table, conn, keys, data_iter):
    """`method` callback for `DataFrame.to_sql`: faz upsert (INSERT ...
    ON CONFLICT DO UPDATE) em vez de insert simples, evitando erro de
    duplicate key quando um `id` já existe na tabela (ex.: reprocessamento
    do mesmo artigo)."""
    from sqlalchemy.dialects.postgresql import insert as pg_insert  # type: ignore

    rows = [dict(zip(keys, row)) for row in data_iter]
    stmt = pg_insert(table.table).values(rows)
    update_cols = {col.name: col for col in stmt.excluded if col.name != "id"}
    stmt = stmt.on_conflict_do_update(index_elements=["id"], set_=update_cols)
    conn.execute(stmt)


def _notify_on_failure(context):
    """Sends a failure notification reusing FailureSender."""
    from types import SimpleNamespace
    from ro_dou_src.notification.failure_sender import FailureSender

    try:
        task_instance = context.get("task_instance") or context.get("ti")
        dag_run = context.get("dag_run")

        if not task_instance or not dag_run:
            logging.error("Missing required context: task_instance or dag_run")
            return

        specs = SimpleNamespace(callback=None, report=None)
        FailureSender(specs=specs).send(
            context, dag_run, task_instance, exception=context.get("exception")
        )
    except Exception as e:
        logging.error(f"Error in _notify_on_failure: {str(e)}", exc_info=True)


# DAG

default_args = {
    "owner": "airflow",
    "start_date": datetime(2024, 4, 1),
    "depends_on_past": False,
    "retries": 3,
    "retry_delay": timedelta(minutes=5),
    "on_failure_callback": _notify_on_failure,
}


@dag(
    dag_id="ro-dou_inlabs_load_pg",
    default_args=default_args,
    schedule="59 6,23 * * *",
    catchup=False,
    description=__doc__,
    max_active_runs=1,
    tags=["ro-dou", "inlabs"],
)
def load_inlabs():

    @task
    def get_reference_date() -> str:
        """Return the run's reference date in YYYY-MM-DD."""
        from ro_dou_src.utils.date import get_reference_date as resolve_date

        context = get_current_context()
        return resolve_date(context).isoformat()

    @task.short_circuit
    def download_n_unzip_files(reference_date: str):
        import requests
        from bs4 import BeautifulSoup
        import zipfile
        from datetime import date
        from urllib.parse import urljoin
        from airflow.sdk.bases.hook import BaseHook  # type: ignore
        from ro_dou_src.utils.date import is_dou_business_day  # type: ignore

        def _create_directories(path):
            os.makedirs(path, exist_ok=True)
            logging.info("Directory %s avaliable.", path)

        def _get_session():
            headers = {
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            }
            session = requests.Session()
            session.request(
                "POST",
                urljoin(inlabs_conn.host, "logar.php"),
                data={"email": inlabs_conn.login, "password": inlabs_conn.password},
                headers=headers,
            )
            # Test if logged
            if not session.cookies.get("inlabs_session_cookie", None):
                raise ValueError("Auth failed")
            return session

        def _find_files(session, headers):
            response = session.request(
                "GET",
                urljoin(inlabs_conn.host, f"index.php?p={reference_date}"),
                headers=headers,
            )
            # A day without publication answers 2xx with no links; an HTTP
            # error means INLABS is unavailable and must fail the task.
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")
            a_tags = soup.find_all("a", title="Baixar Arquivo")
            files = [
                tag.get("href") for tag in a_tags if tag.get("href").endswith(".zip")
            ]
            logging.info("Files found: %s", files)
            return files

        def _download_files():
            session = _get_session()
            cookie = session.cookies.get("inlabs_session_cookie")
            headers = {
                "Cookie": f"inlabs_session_cookie={cookie}",
                "origem": "736372697074",
            }
            files = _find_files(session, headers)

            if not files:
                # A business day must have an edition: fail, so the retries
                # wait for a late publication and the failure is notified.
                if is_dou_business_day(date.fromisoformat(reference_date)):
                    raise ValueError(
                        f"No files found for business day {reference_date}"
                    )
                # Weekends and holidays may have no edition: skip the load
                # instead of failing, retrying and sending a failure alert.
                logging.warning(
                    "No INLABS files for %s (weekend or holiday); skipping load.",
                    reference_date,
                )
                return False

            for file in files:
                r = session.request(
                    "GET",
                    urljoin(inlabs_conn.host, f"index.php{file}"),
                    headers=headers,
                )
                r.raise_for_status()
                with open(os.path.join(dest_path, file.split("dl=")[1]), "wb") as f:
                    f.write(r.content)

            logging.info("Downloaded files: %s", files)

            return True

        def _unzip_files():
            all_files = os.listdir(dest_path)
            # filter zip files
            zip_files = [file for file in all_files if file.endswith(".zip")]
            for zip_file in zip_files:
                zip_file_path = os.path.join(dest_path, zip_file)
                with zipfile.ZipFile(zip_file_path, "r") as zip_ref:
                    zip_ref.extractall(os.path.join(dest_path, reference_date))
            logging.info("Unzipped files: %s", zip_files)

        inlabs_conn = BaseHook.get_connection(INLABS_CONN_ID)
        dest_path = os.path.join(Variable.get("path_tmp"), DEST_DIR)
        _create_directories(dest_path)
        files_exists = _download_files()

        if files_exists:
            _unzip_files()

        return files_exists

    @task
    def load_data(reference_date: str) -> None:
        from bs4 import BeautifulSoup
        import glob
        import pandas as pd
        from slugify import slugify  # type: ignore
        from airflow.providers.postgres.hooks.postgres import PostgresHook  # type: ignore

        def _read_files():
            dest_path = os.path.join(Variable.get("path_tmp"), DEST_DIR)
            df = pd.DataFrame()
            for xml_file in glob.glob(
                os.path.join(dest_path, reference_date, "**/*.xml"), recursive=True
            ):
                df1 = pd.read_xml(xml_file)
                df2 = pd.read_xml(xml_file, xpath="//body")
                df = pd.concat([df, df1.join(df2)], ignore_index=True)

            df.columns = [slugify(col, separator="_") for col in df.columns]
            df.drop(columns=["body"], inplace=True)
            df["pubdate"] = pd.to_datetime(df["pubdate"], format="%d/%m/%Y")
            df["assina"] = df["texto"].apply(_get_assina)
            df.drop_duplicates(subset="id", keep="last", inplace=True)

            return df

        def _get_assina(text):
            soup = BeautifulSoup(text, "html.parser")
            p_tags = soup.find_all("p", class_="assina")
            return ", ".join([p.text for p in p_tags]) if p_tags else None

        def _clean_db(hook: PostgresHook):
            table_exists = hook.get_first(f"""
                SELECT EXISTS (
                    SELECT 1
                    FROM information_schema.tables
                    WHERE table_name = '{STG_TABLE.split(".")[1]}'
                );
            """)
            if table_exists[0]:
                hook.run(
                    f"DELETE FROM {STG_TABLE} WHERE DATE(pubdate) = '{reference_date}'"
                )
        def _upsert_on_conflict(table, conn, keys, data_iter):
            from sqlalchemy.dialects.postgresql import insert as pg_insert  # type: ignore

            rows = [dict(zip(keys, row)) for row in data_iter]
            stmt = pg_insert(table.table).values(rows)
            update_cols = {
                col.name: col for col in stmt.excluded if col.name != "id"
            }
            stmt = stmt.on_conflict_do_update(index_elements=["id"], set_=update_cols)
            conn.execute(stmt)

        df = _read_files()
        hook = PostgresHook(DEST_CONN_ID)
        _clean_db(hook)
        df.to_sql(
            name=STG_TABLE.split(".")[1],
            schema=STG_TABLE.split(".", maxsplit=1)[0],
            con=hook.get_sqlalchemy_engine(),
            if_exists="append",
            index=False,
            method=_upsert_on_conflict,
        )
        logging.info("Table `%s` updated with %s lines.", STG_TABLE, len(df))

    check_loaded_data = SQLCheckOperator(
        task_id="check_loaded_data",
        conn_id=DEST_CONN_ID,
        sql=f"""
            SELECT 1
                FROM
                    {STG_TABLE}
                WHERE
                    DATE(pubdate) = '{{{{ ti.xcom_pull(task_ids='get_reference_date')}}}}'
            """,
    )

    @task.branch
    def check_if_should_run_indexer():

        if RO_DOU_INLABS_USE_OPENSEARCH.lower() == "true":
            logging.info("OpenSearch enabled. Running indexer task.")
            return "indexer_data"

        logging.info("OpenSearch disabled. Skipping indexer task.")
        return "skip_indexer_data"

    @task
    def skip_indexer_data():
        logging.info("Indexer skipped because OpenSearch is disabled.")

    @task
    def indexer_data(reference_date: str) -> None:
        from ro_dou_src.utils.open_search.indexer import Indexer  # type: ignore

        indexer = Indexer(conn_id=DEST_CONN_ID)
        indexer.run(reference_date)

    @task.branch(trigger_rule="none_failed_min_one_success")
    def check_if_first_run_of_day():
        from ro_dou_src.utils.date import AIRFLOW_TIMEZONE

        context = get_current_context()
        logical_date = context["logical_date"].in_timezone(AIRFLOW_TIMEZONE)
        prev_start_date_success = context.get("prev_start_date_success")
        if prev_start_date_success:
            prev_start_date_success = prev_start_date_success.in_timezone(
                AIRFLOW_TIMEZONE
            )
        logging.info(
            f"Logical date: {logical_date}, Previous successful start date: {prev_start_date_success}"
        )

        if not prev_start_date_success:
            logging.info("Primeira execução da dag")
            logging.info("Triggering dataset e DAGs do INLABS")
            return "trigger_dataset_inlabs"

        # A trigger can target a date before the previous successful run.
        # Only matching dates should select the extra-edition dataset.
        if prev_start_date_success.date() != logical_date.date():
            logging.info("Data lógica diferente da execução bem-sucedida anterior")
            logging.info("Triggering dataset e DAGs do INLABS")
            return "trigger_dataset_inlabs"

        logging.info("Execução anterior iniciou no mesmo dia da data lógica")
        logging.info("Triggering dataset edicao_extra")
        return "trigger_dataset_inlabs_edicao_extra"

    @task(outlets=[Dataset("inlabs_edicao_extra")])
    def trigger_dataset_inlabs_edicao_extra(reference_date: str):
        yield Metadata(
            Dataset("inlabs_edicao_extra"), {"reference_date": reference_date}
        )

    @task(outlets=[Dataset("inlabs")])
    def trigger_dataset_inlabs(reference_date: str):
        yield Metadata(Dataset("inlabs"), {"reference_date": reference_date})

    @task(trigger_rule="none_failed_min_one_success")
    def remove_directory():
        dest_path = os.path.join(Variable.get("path_tmp"), DEST_DIR)
        try:
            shutil.rmtree(dest_path)
        except FileNotFoundError:
            pass
        logging.info(f"Directory {dest_path} removed.")

    ## Orchestration
    reference_date = get_reference_date()
    run_indexer_task = check_if_should_run_indexer()
    indexer_task = indexer_data(reference_date)  # type: ignore
    skip_indexer_task = skip_indexer_data()
    check_first_run_task = check_if_first_run_of_day()
    remove_directory_task = remove_directory()

    download_task = download_n_unzip_files(reference_date)
    load_task = load_data(reference_date)
    check_loaded_data_task = check_loaded_data

    (download_task >> load_task >> check_loaded_data_task >> run_indexer_task)

    run_indexer_task >> [indexer_task, skip_indexer_task]
    indexer_task >> check_first_run_task
    skip_indexer_task >> check_first_run_task

    (
        check_first_run_task
        >> [
            trigger_dataset_inlabs_edicao_extra(reference_date),
            trigger_dataset_inlabs(reference_date),
        ]
        >> remove_directory_task.as_teardown(setups=reference_date)
    )


dag = load_inlabs()
