"""Resolve the business date used by Ro-dou DAG runs."""

import os
from datetime import date


AIRFLOW_TIMEZONE = os.getenv("AIRFLOW__CORE__DEFAULT_TIMEZONE", "UTC")


def get_reference_date(context: dict) -> date:
    """Return the business date for manual, scheduled, or asset runs."""

    run_type = getattr(
        context["dag_run"].run_type, "value", context["dag_run"].run_type
    )

    if run_type == "asset_triggered":
        events = context["triggering_asset_events"]
        event = next(
            event
            for asset_events in events.values()
            for event in asset_events
        )
        try:
            return date.fromisoformat(event.extra["reference_date"])
        except KeyError as error:
            raise ValueError(
                "Triggering asset event does not contain reference_date"
            ) from error

    run_date = (
        context["logical_date"]
        if run_type == "manual"
        else context["data_interval_end"]
    )
    return run_date.in_timezone(AIRFLOW_TIMEZONE).date()


def is_dou_business_day(day: date) -> bool:
    """Return whether a regular DOU edition is expected on `day`.

    Weekends, national holidays and federal optional days (Carnaval, Corpus
    Christi, Christmas and New Year's Eve...) may have no edition.
    """
    # Imported here so that DAG parsing does not depend on the calendar.
    import holidays

    if day.weekday() >= 5:
        return False
    calendar = holidays.Brazil(
        years=day.year, categories=(holidays.PUBLIC, holidays.OPTIONAL)
    )
    return day not in calendar
