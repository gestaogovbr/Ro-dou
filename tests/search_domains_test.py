from datetime import date

import pytest

from utils.search_domains import SearchDate, calculate_from_datetime


@pytest.mark.parametrize(
    "publish_to, expected_from",
    [
        (date(2026, 12, 15), date(2026, 11, 14)),
        (date(2026, 1, 31), date(2025, 12, 30)),
        (date(2026, 3, 29), date(2026, 2, 27)),
        (date(2026, 3, 31), date(2026, 2, 27)),
        (date(2028, 3, 31), date(2028, 2, 28)),
        (date(2026, 5, 31), date(2026, 4, 29)),
        (date(2026, 12, 31), date(2026, 11, 29)),
    ],
)
def test_calculate_from_datetime_mes(publish_to, expected_from):
    assert calculate_from_datetime(publish_to, SearchDate.MES) == expected_from
