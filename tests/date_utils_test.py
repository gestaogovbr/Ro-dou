from datetime import date
from types import SimpleNamespace

import pendulum
import pytest

from utils.date import get_reference_date, is_dou_business_day


def _context(run_type, **values):
    return {"dag_run": SimpleNamespace(run_type=run_type), **values}


def test_manual_run_uses_logical_date():
    context = _context(
        "manual",
        logical_date=pendulum.datetime(2026, 7, 30, 12, tz="UTC"),
    )

    assert get_reference_date(context) == date(2026, 7, 30)


def test_scheduled_run_uses_data_interval_end():
    context = _context(
        "scheduled",
        data_interval_end=pendulum.datetime(2026, 7, 31, 11, tz="UTC"),
    )

    assert get_reference_date(context) == date(2026, 7, 31)


def test_asset_run_uses_reference_date_metadata():
    event = SimpleNamespace(extra={"reference_date": "2026-07-30"})
    context = _context(
        "asset_triggered", triggering_asset_events={"inlabs": [event]}
    )

    assert get_reference_date(context) == date(2026, 7, 30)


def test_asset_run_requires_reference_date_metadata():
    event = SimpleNamespace(extra={})
    context = _context(
        "asset_triggered", triggering_asset_events={"inlabs": [event]}
    )

    with pytest.raises(ValueError, match="does not contain reference_date"):
        get_reference_date(context)


@pytest.mark.parametrize(
    "day",
    [
        date(2026, 12, 28),  # Monday
        date(2026, 12, 23),  # Wednesday right before Christmas Eve
    ],
)
def test_regular_weekday_is_business_day(day):
    assert is_dou_business_day(day) is True


@pytest.mark.parametrize(
    "day",
    [
        date(2026, 12, 26),  # Saturday
        date(2026, 12, 27),  # Sunday
        date(2026, 12, 25),  # Christmas (public holiday)
        date(2026, 4, 21),  # Tiradentes (public holiday on a Tuesday)
        date(2026, 2, 16),  # Carnaval (federal optional day)
        date(2026, 12, 24),  # Christmas Eve (federal optional day)
    ],
)
def test_weekend_holiday_and_optional_day_are_not_business_days(day):
    assert is_dou_business_day(day) is False
