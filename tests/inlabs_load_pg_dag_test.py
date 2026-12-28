"""Unit tests for the download step of the `ro-dou_inlabs_load_pg` DAG.

HTTP, the Airflow connection and the `path_tmp` Variable are mocked; no
network access or credentials are required.
"""

import io
import os
import zipfile
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest
import requests

from dags.ro_dou.dag_load_inlabs import ro_dou_inlabs_load_pg_dag as load_dag

REFERENCE_DATE = "2026-12-27"  # Sunday
BUSINESS_DAY = "2026-12-28"  # Monday
ZIP_NAME = f"{REFERENCE_DATE}-DO1.zip"
LISTING_WITH_FILES = (
    f'<a title="Baixar Arquivo" href="?p={REFERENCE_DATE}&dl={ZIP_NAME}">DO1</a>'
)
LISTING_WITHOUT_FILES = "<html><body><p>Nenhum arquivo</p></body></html>"


def _zip_bytes() -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as zip_file:
        zip_file.writestr("artigo.xml", "<article id='1'/>")
    return buffer.getvalue()


def _response(text="", content=b"", http_error=False):
    response = MagicMock()
    response.text = text
    response.content = content
    if http_error:
        response.raise_for_status.side_effect = requests.HTTPError("503")
    return response


def _session(listing, cookie="cookie", download=None):
    """Fake requests.Session: POST is the login, GET the listing or a file."""

    def request(method, url, **kwargs):
        if method == "POST":
            return _response()
        if "dl=" in url:
            return download or _response(content=_zip_bytes())
        return listing

    session = MagicMock()
    session.cookies.get.return_value = cookie
    session.request.side_effect = request
    return session


@pytest.fixture()
def run_download(tmp_path):
    """Run the `download_n_unzip_files` callable with a fake session."""
    connection = SimpleNamespace(
        host="https://inlabs.example/", login="user", password="pass"
    )
    callable_ = load_dag.dag.get_task("download_n_unzip_files").python_callable

    def _run(session, reference_date=REFERENCE_DATE):
        with patch("requests.Session", return_value=session), patch(
            "airflow.sdk.bases.hook.BaseHook.get_connection", return_value=connection
        ), patch.object(load_dag.Variable, "get", return_value=str(tmp_path)):
            return callable_(reference_date)

    return _run


def _downloads(session):
    return [call for call in session.request.call_args_list if "dl=" in call.args[1]]


@pytest.mark.parametrize(
    "reference_date",
    [
        REFERENCE_DATE,  # Sunday
        "2026-12-25",  # Christmas
        "2026-02-16",  # Carnaval (federal optional day)
    ],
)
def test_no_files_on_weekend_or_holiday_skips_without_error(
    run_download, reference_date
):
    session = _session(_response(text=LISTING_WITHOUT_FILES))

    assert run_download(session, reference_date) is False
    assert _downloads(session) == []


def test_no_files_on_business_day_raises(run_download):
    session = _session(_response(text=LISTING_WITHOUT_FILES))

    with pytest.raises(ValueError, match=f"business day {BUSINESS_DAY}"):
        run_download(session, BUSINESS_DAY)
    assert _downloads(session) == []


def test_files_are_downloaded_and_unzipped(run_download, tmp_path):
    # REFERENCE_DATE is a Sunday: extra editions must still be loaded.
    session = _session(_response(text=LISTING_WITH_FILES))

    assert run_download(session) is True

    dest_path = tmp_path / load_dag.DEST_DIR
    assert (dest_path / ZIP_NAME).is_file()
    assert (dest_path / REFERENCE_DATE / "artigo.xml").is_file()


def test_auth_failure_still_raises(run_download):
    session = _session(_response(text=LISTING_WITH_FILES), cookie=None)

    with pytest.raises(ValueError, match="Auth failed"):
        run_download(session)


def test_listing_http_error_still_raises(run_download):
    session = _session(_response(http_error=True))

    with pytest.raises(requests.HTTPError):
        run_download(session)


def test_download_http_error_still_raises(run_download, tmp_path):
    session = _session(
        _response(text=LISTING_WITH_FILES), download=_response(http_error=True)
    )

    with pytest.raises(requests.HTTPError):
        run_download(session)

    assert not os.path.exists(tmp_path / load_dag.DEST_DIR / ZIP_NAME)


def test_short_circuit_skips_load_and_asset_triggers_but_not_teardown():
    """Returning False must skip the load and the asset events, while the
    teardown still cleans the download directory."""
    dag = load_dag.dag
    download = dag.get_task("download_n_unzip_files")
    downstream = {task.task_id for task in download.get_flat_relatives(upstream=False)}

    assert download.ignore_downstream_trigger_rules is True
    assert {
        "load_data",
        "check_loaded_data",
        "trigger_dataset_inlabs",
        "trigger_dataset_inlabs_edicao_extra",
    } <= downstream
    assert dag.get_task("remove_directory").is_teardown
