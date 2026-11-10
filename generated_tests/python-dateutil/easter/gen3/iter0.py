# -*- coding: utf-8 -*-
import datetime
import pytest

from dateutil.easter import (
    EASTER_JULIAN,
    EASTER_ORTHODOX,
    EASTER_WESTERN,
    easter,
)


def test_constants():
    assert EASTER_JULIAN == 1
    assert EASTER_ORTHODOX == 2
    assert EASTER_WESTERN == 3


def test_default_method():
    assert easter(2024) == easter(2024, EASTER_WESTERN)


def test_return_type():
    res = easter(2024)
    assert isinstance(res, datetime.date)


@pytest.mark.parametrize("invalid_method", [0, 4, -1, 10, 99])
def test_invalid_method_raises_value_error(invalid_method):
    with pytest.raises(ValueError, match="invalid method"):
        easter(2024, method=invalid_method)


@pytest.mark.parametrize(
    "year, expected_date",
    [
        # Standard recent years
        (2020, datetime.date(2020, 4, 12)),
        (2021, datetime.date(2021, 4, 4)),
        (2022, datetime.date(2022, 4, 17)),
        (2023, datetime.date(2023, 4, 9)),
        (2024, datetime.date(2024, 3, 31)),
        (2025, datetime.date(2025, 4, 20)),
        # Minimum possible date in Western Easter (March 22)
        (1818, datetime.date(1818, 3, 22)),
        (2285, datetime.date(2285, 3, 22)),
        # Maximum possible date in Western Easter (April 25)
        (1943, datetime.date(1943, 4, 25)),
        (2038, datetime.date(2038, 4, 25)),
        # Boundary valid years for Western method
        (1583, datetime.date(1583, 4, 10)),
        (4099, datetime.date(4099, 4, 19)),
    ],
)
def test_easter_western(year, expected_date):
    assert easter(year, EASTER_WESTERN) == expected_date


@pytest.mark.parametrize(
    "year, expected_date",
    [
        # Standard recent years
        (2020, datetime.date(2020, 4, 19)),
        (2021, datetime.date(2021, 5, 2)),
        (2022, datetime.date(2022, 4, 24)),
        (2023, datetime.date(2023, 4, 16)),
        (2024, datetime.date(2024, 5, 5)),
        (2025, datetime.date(2025, 4, 20)),
        # Years crossing century boundaries for offset calculation 'e'
        (1583, datetime.date(1583, 4, 14)),
        (1600, datetime.date(1600, 4, 2)),
        (1700, datetime.date(1700, 4, 11)),
        (1800, datetime.date(1800, 4, 20)),
        (1900, datetime.date(1900, 4, 22)),
        (2100, datetime.date(2100, 5, 2)),
    ],
)
def test_easter_orthodox(year, expected_date):
    assert easter(year, EASTER_ORTHODOX) == expected_date


@pytest.mark.parametrize(
    "year, expected_date",
    [
        (500, datetime.date(500, 4, 8)),
        (1000, datetime.date(1000, 4, 27)),
        (1500, datetime.date(1500, 4, 19)),
        (1600, datetime.date(1600, 3, 23)),
        (2023, datetime.date(2023, 4, 3)),
        (2024, datetime.date(2024, 4, 22)),
    ],
)
def test_easter_julian(year, expected_date):
    assert easter(year, EASTER_JULIAN) == expected_date


def test_year_types():
    assert easter(2024) == easter(int(2024))
