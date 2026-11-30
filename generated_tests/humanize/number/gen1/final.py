import pytest
from humanize.number import (
    apnumber,
    fractional,
    intcomma,
    intword,
    ordinal,
    scientific,
)


@pytest.mark.parametrize(
    "value, expected",
    [
        (1, "1st"),
        (2, "2nd"),
        (3, "3rd"),
        (4, "4th"),
        (5, "5th"),
        (11, "11th"),
        (12, "12th"),
        (13, "13th"),
        (101, "101st"),
        (102, "102nd"),
        (103, "103rd"),
        (111, "111th"),
        (112, "112th"),
        (113, "113th"),
        (1002, "1002nd"),
        ("1", "1st"),
        ("1002", "1002nd"),
        (1.0, "1st"),
        ("something else", "something else"),
        (None, None),
        ([1, 2], [1, 2]),
    ],
)
def test_ordinal(value, expected):
    assert ordinal(value) == expected


@pytest.mark.parametrize(
    "value, ndigits, expected",
    [
        (100, None, "100"),
        ("1000", None, "1,000"),
        (1_000_000, None, "1,000,000"),
        (1_234_567.25, None, "1,234,567.25"),
        (1234.5454545, 2, "1,234.55"),
        (14308.40, 1, "14,308.4"),
        (-1000, None, "-1,000"),
        ("-1234567.89", None, "-1,234,567.89"),
        (None, None, None),
        ("foo", None, "foo"),
        ([123], None, [123]),
    ],
)
def test_intcomma(value, ndigits, expected):
    if ndigits is None:
        assert intcomma(value) == expected
    else:
        assert intcomma(value, ndigits) == expected


@pytest.mark.parametrize(
    "value, fmt, expected",
    [
        ("100", "%.1f", "100"),
        (999_999, "%.1f", "999999"),
        ("1000000", "%.1f", "1.0 million"),
        (1_200_000_000, "%.1f", "1.2 billion"),
        (10**12, "%.1f", "1.0 trillion"),
        (10**15, "%.1f", "1.0 quadrillion"),
        (10**18, "%.1f", "1.0 quintillion"),
        (10**21, "%.1f", "1.0 sextillion"),
        (10**24, "%.1f", "1.0 septillion"),
        (10**27, "%.1f", "1.0 octillion"),
        (10**30, "%.1f", "1.0 nonillion"),
        (81 * 10**32, "%.1f", "8.1 decillion"),
        (10**100, "%.1f", str(10**100)),
        ("1234000", "%0.3f", "1.234 million"),
        (999_950_000, "%.1f", "1.0 billion"),
        (None, "%.1f", None),
        ("invalid", "%.1f", "invalid"),
    ],
)
def test_intword(value, fmt, expected):
    assert intword(value, format=fmt) == expected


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
        (100, "100"),
        (-1, "-1"),
        ("foo", "foo"),
        (None, None),
    ],
)
def test_apnumber(value, expected):
    assert apnumber(value) == expected


@pytest.mark.parametrize(
    "value, expected",
    [
        (0.3, "3/10"),
        (1.3, "1 3/10"),
        (1 / 3, "1/3"),
        (1, "1"),
        ("1", "1"),
        (1.0, "1"),
        (0, "0/1"),
        ("ten", "ten"),
        (None, None),
    ],
)
def test_fractional(value, expected):
    assert fractional(value) == expected


@pytest.mark.parametrize(
    "value, precision, expected",
    [
        (0.3, 2, "3.00 x 10⁻¹"),
        (500, 2, "5.00 x 10²"),
        (-1000, 2, "1.00 x 10⁻³"),
        (1000, 1, "1.0 x 10³"),
        (1000, 3, "1.000 x 10³"),
        ("99", 2, "9.90 x 10¹"),
        ("foo", 2, "foo"),
        (None, 2, None),
    ],
)
def test_scientific(value, precision, expected):
    assert scientific(value, precision) == expected
