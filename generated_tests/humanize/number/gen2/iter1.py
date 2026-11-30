import pytest
from humanize.number import (
    apnumber,
    fractional,
    intcomma,
    intword,
    ordinal,
    scientific,
)


# ==============================================================================
# Tests for ordinal()
# ==============================================================================
@pytest.mark.parametrize(
    "value, expected",
    [
        (1, "1st"),
        (2, "2nd"),
        (3, "3rd"),
        (4, "4th"),
        (5, "5th"),
        (6, "6th"),
        (7, "7th"),
        (8, "8th"),
        (9, "9th"),
        (10, "10th"),
        (11, "11th"),
        (12, "12th"),
        (13, "13th"),
        (14, "14th"),
        (20, "20th"),
        (21, "21st"),
        (22, "22nd"),
        (23, "23rd"),
        (100, "100th"),
        (101, "101st"),
        (102, "102nd"),
        (103, "103rd"),
        (111, "111th"),
        (112, "112th"),
        (113, "113th"),
        (1002, "1002nd"),
        ("1", "1st"),
        ("103", "103rd"),
        (1.0, "1st"),
    ],
)
def test_ordinal_valid_values(value, expected):
    assert ordinal(value) == expected


@pytest.mark.parametrize(
    "invalid_input",
    [
        "something else",
        None,
        [1, 2, 3],
        {},
        object(),
    ],
)
def test_ordinal_invalid_values(invalid_input):
    assert ordinal(invalid_input) == invalid_input


# ==============================================================================
# Tests for intcomma()
# ==============================================================================
@pytest.mark.parametrize(
    "value, ndigits, expected",
    [
        (100, None, "100"),
        (1000, None, "1,000"),
        ("1000", None, "1,000"),
        (1000000, None, "1,000,000"),
        (-1000000, None, "-1,000,000"),
        (1234567.25, None, "1,234,567.25"),
        (-1234567.25, None, "-1,234,567.25"),
        (1234.5454545, 2, "1,234.55"),
        (14308.40, 1, "14,308.4"),
        (1000000.0, 2, "1,000,000.00"),
        (0, None, "0"),
        (0.0, None, "0.0"),
    ],
)
def test_intcomma_valid_values(value, ndigits, expected):
    if ndigits is not None:
        assert intcomma(value, ndigits) == expected
    else:
        assert intcomma(value) == expected


@pytest.mark.parametrize(
    "invalid_input",
    [
        "foo",
        None,
        [1000],
        {},
    ],
)
def test_intcomma_invalid_values(invalid_input):
    assert intcomma(invalid_input) == invalid_input


# ==============================================================================
# Tests for intword()
# ==============================================================================
@pytest.mark.parametrize(
    "value, fmt, expected",
    [
        (100, "%.1f", "100"),
        ("100", "%.1f", "100"),
        (999999, "%.1f", "999999"),
        (1_000_000, "%.1f", "1.0 million"),
        ("1000000", "%.1f", "1.0 million"),
        (1_200_000, "%.1f", "1.2 million"),
        (1_200_000_000, "%.1f", "1.2 billion"),
        (1_200_000_000_000, "%.1f", "1.2 trillion"),
        (1_200_000_000_000_000, "%.1f", "1.2 quadrillion"),
        (1_200_000_000_000_000_000, "%.1f", "1.2 quintillion"),
        (1_200_000_000_000_000_000_000, "%.1f", "1.2 sextillion"),
        (1_200_000_000_000_000_000_000_000, "%.1f", "1.2 septillion"),
        (1_200_000_000_000_000_000_000_000_000, "%.1f", "1.2 octillion"),
        (1_200_000_000_000_000_000_000_000_000_000, "%.1f", "1.2 nonillion"),
        (8100000000000000000000000000000000, "%.1f", "8.1 decillion"),
        (10**33, "%.1f", "1.0 decillion"),
        (10**100, "%.1f", str(10**100)),
        ("1234000", "%0.3f", "1.234 million"),
        (999_950_000, "%.1f", "1.0 billion"),
    ],
)
def test_intword_valid_values(value, fmt, expected):
    assert intword(value, format=fmt) == expected


def test_intword_out_of_range():
    large_val = 10**101
    assert intword(large_val) == str(large_val)


@pytest.mark.parametrize(
    "invalid_input",
    [
        "foo",
        None,
        [1_000_000],
        {},
    ],
)
def test_intword_invalid_values(invalid_input):
    assert intword(invalid_input) == invalid_input


# ==============================================================================
# Tests for apnumber()
# ==============================================================================
@pytest.mark.parametrize(
    "value, expected",
    [
        (0, "zero"),
        (1, "one"),
        (2, "two"),
        (3, "three"),
        (4, "four"),
        (5, "five"),
        (6, "six"),
        (7, "seven"),
        (8, "eight"),
        (9, "nine"),
        ("7", "seven"),
        (10, "10"),
        (99, "99"),
        (-1, "-1"),
        (10.0, "10"),
    ],
)
def test_apnumber_valid_values(value, expected):
    assert apnumber(value) == expected


@pytest.mark.parametrize(
    "invalid_input",
    [
        "foo",
        None,
        [1],
        {},
    ],
)
def test_apnumber_invalid_values(invalid_input):
    assert apnumber(invalid_input) == invalid_input


# ==============================================================================
# Tests for fractional()
# ==============================================================================
@pytest.mark.parametrize(
    "value, expected",
    [
        (0.3, "3/10"),
        (1.3, "1 3/10"),
        (1 / 3, "1/3"),
        (1, "1"),
        (1.0, "1"),
        ("0.5", "1/2"),
        ("2.5", "2 1/2"),
        (0, "0/1"),
        (0.0, "0/1"),
    ],
)
def test_fractional_valid_values(value, expected):
    assert fractional(value) == expected


@pytest.mark.parametrize(
    "invalid_input",
    [
        "ten",
        None,
        [0.5],
        {},
    ],
)
def test_fractional_invalid_values(invalid_input):
    assert fractional(invalid_input) == invalid_input


# ==============================================================================
# Tests for scientific()
# ==============================================================================
@pytest.mark.parametrize(
    "value, precision, expected",
    [
        (0.3, 2, "3.00 x 10⁻¹"),
        (500, 2, "5.00 x 10²"),
        (-1000, 2, "1.00 x 10⁻³"),
        (1000, 1, "1.0 x 10³"),
        (1000, 3, "1.000 x 10³"),
        ("99", 2, "9.90 x 10¹"),
        (0, 2, "0.00 x 10⁰"),
        (100000, 0, "1 x 10⁵"),
    ],
)
def test_scientific_valid_values(value, precision, expected):
    assert scientific(value, precision=precision) == expected


@pytest.mark.parametrize(
    "invalid_input",
    [
        "foo",
        None,
        [100],
        {},
    ],
)
def test_scientific_invalid_values(invalid_input):
    assert scientific(invalid_input) == invalid_input
