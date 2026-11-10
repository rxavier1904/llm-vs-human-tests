import datetime
import pytest

from dateutil.easter import (
    EASTER_JULIAN,
    EASTER_ORTHODOX,
    EASTER_WESTERN,
    __all__,
    easter,
)


def test_module_exports_and_constants():
    assert EASTER_JULIAN == 1
    assert EASTER_ORTHODOX == 2
    assert EASTER_WESTERN == 3
    assert set(__all__) == {
        "easter",
        "EASTER_JULIAN",
        "EASTER_ORTHODOX",
        "EASTER_WESTERN",
    }


@pytest.mark.parametrize(
    "year, expected_date",
    [
        (1818, datetime.date(1818, 3, 22)),  # Earliest possible Western Easter
        (1954, datetime.date(1954, 4, 18)),  # Easter 1954
        (1943, datetime.date(1943, 4, 25)),  # Latest possible Western Easter
        (2000, datetime.date(2000, 4, 23)),  # Century leap year
        (2008, datetime.date(2008, 3, 23)),  # Leap year early Easter
        (2020, datetime.date(2020, 4, 12)),
        (2021, datetime.date(2021, 4, 4)),
        (2022, datetime.date(2022, 4, 17)),
        (2023, datetime.date(2023, 4, 9)),
        (2024, datetime.date(2024, 3, 31)),
        (2025, datetime.date(2025, 4, 20)),
        (1583, datetime.date(1583, 4, 10)),  # Lower validity limit for Gregorian
        (4099, datetime.date(4099, 4, 19)),  # Upper validity limit for Gregorian
    ],
)
def test_easter_western(year, expected_date):
    assert easter(year, method=EASTER_WESTERN) == expected_date


def test_easter_default_method():
    assert easter(2023) == datetime.date(2023, 4, 9)
    assert easter(2023) == easter(2023, method=EASTER_WESTERN)


@pytest.mark.parametrize(
    "year, expected_date",
    [
        (1600, datetime.date(1600, 4, 2)),   # Boundary for 'e' offset calculation (y <= 1600)
        (1601, datetime.date(1601, 4, 22)),  # Boundary for 'e' offset calculation (y > 1600)
        (2020, datetime.date(2020, 4, 19)),
        (2021, datetime.date(2021, 5, 2)),
        (2022, datetime.date(2022, 4, 24)),
        (2023, datetime.date(2023, 4, 16)),
        (2024, datetime.date(2024, 5, 5)),
        (2025, datetime.date(2025, 4, 20)),
    ],
)
def test_easter_orthodox(year, expected_date):
    assert easter(year, method=EASTER_ORTHODOX) == expected_date


@pytest.mark.parametrize(
    "year, expected_date",
    [
        (326, datetime.date(326, 4, 3)),     # First year after Council of Nicaea
        (2020, datetime.date(2020, 4, 6)),
        (2021, datetime.date(2021, 4, 19)),
        (2022, datetime.date(2022, 4, 11)),
        (2023, datetime.date(2023, 4, 3)),
        (2024, datetime.date(2024, 4, 22)),
        (2025, datetime.date(2025, 4, 7)),
    ],
)
def test_easter_julian(year, expected_date):
    assert easter(year, method=EASTER_JULIAN) == expected_date


@pytest.mark.parametrize("invalid_method", [0, 4, -1, 100])
def test_easter_invalid_method_raises_value_error(invalid_method):
    with pytest.raises(ValueError, match="invalid method"):
        easter(2023, method=invalid_method)


def test_easter_return_type():
    result = easter(2023)
    assert isinstance(result, datetime.date)
