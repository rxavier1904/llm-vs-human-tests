import pytest
import humanize.number as number


class TestOrdinal:
    @pytest.mark.parametrize(
        "value, expected",
        [
            (1, "1st"),
            (2, "2nd"),
            (3, "3rd"),
            (4, "4th"),
            (11, "11th"),
            (12, "12th"),
            (13, "13th"),
            (21, "21st"),
            (22, "22nd"),
            (23, "23rd"),
            (101, "101st"),
            (102, "102nd"),
            (103, "103rd"),
            (111, "111th"),
            (112, "112th"),
            (113, "113th"),
            (1002, "1002nd"),
            (0, "0th"),
            ("1", "1st"),
            ("103", "103rd"),
            (1.0, "1st"),
        ],
    )
    def test_ordinal_valid(self, value, expected):
        assert number.ordinal(value) == expected

    @pytest.mark.parametrize(
        "value",
        [
            "something else",
            None,
            [1, 2],
            {"a": 1},
            "1.2.3",
        ],
    )
    def test_ordinal_invalid(self, value):
        assert number.ordinal(value) == value


class TestIntcomma:
    @pytest.mark.parametrize(
        "value, ndigits, expected",
        [
            (100, None, "100"),
            (1000, None, "1,000"),
            (1000000, None, "1,000,000"),
            (1234567.25, None, "1,234,567.25"),
            (1234.5454545, 2, "1,234.55"),
            (14308.40, 1, "14,308.4"),
            ("1000", None, "1,000"),
            ("1234567.25", None, "1,234,567.25"),
            (-1000, None, "-1,000"),
            (-1234567.89, 1, "-1,234,567.9"),
            (0, None, "0"),
        ],
    )
    def test_intcomma_valid(self, value, ndigits, expected):
        if ndigits is None:
            assert number.intcomma(value) == expected
        else:
            assert number.intcomma(value, ndigits) == expected

    @pytest.mark.parametrize(
        "value",
        [
            "foo",
            None,
            [1, 2, 3],
        ],
    )
    def test_intcomma_invalid(self, value):
        assert number.intcomma(value) == value


class TestIntword:
    @pytest.mark.parametrize(
        "value, format_str, expected",
        [
            (100, "%.1f", "100"),
            ("100", "%.1f", "100"),
            (999999, "%.1f", "999999"),
            ("1000000", "%.1f", "1.0 million"),
            (1_200_000, "%.1f", "1.2 million"),
            (1_200_000_000, "%.1f", "1.2 billion"),
            ("1234000", "%0.3f", "1.234 million"),
            (10**12, "%.1f", "1.0 trillion"),
            (10**15, "%.1f", "1.0 quadrillion"),
            (10**18, "%.1f", "1.0 quintillion"),
            (10**21, "%.1f", "1.0 sextillion"),
            (10**24, "%.1f", "1.0 septillion"),
            (10**27, "%.1f", "1.0 octillion"),
            (10**30, "%.1f", "1.0 nonillion"),
            (10**33, "%.1f", "1.0 decillion"),
            (8100000000000000000000000000000000, "%.1f", "8.1 decillion"),
            (10**100, "%.1f", str(10**100)),
        ],
    )
    def test_intword_valid(self, value, format_str, expected):
        assert number.intword(value, format_str) == expected

    def test_intword_rounding_exponent_bump(self):
        assert number.intword(999_950_000, "%.1f") == "1.0 billion"

    @pytest.mark.parametrize(
        "value",
        [
            "foo",
            None,
            [1000000],
        ],
    )
    def test_intword_invalid(self, value):
        assert number.intword(value) == value


class TestApnumber:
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
            ("0", "zero"),
            (10, "10"),
            (99, "99"),
            (-1, "-1"),
        ],
    )
    def test_apnumber_valid(self, value, expected):
        assert number.apnumber(value) == expected

    @pytest.mark.parametrize(
        "value",
        [
            "foo",
            None,
            [1],
        ],
    )
    def test_apnumber_invalid(self, value):
        assert number.apnumber(value) == value


class TestFractional:
    @pytest.mark.parametrize(
        "value, expected",
        [
            (0.3, "3/10"),
            (1.3, "1 3/10"),
            (1 / 3, "1/3"),
            (1, "1"),
            (1.0, "1"),
            (0, "0/1"),
            (2.5, "2 1/2"),
            ("0.5", "1/2"),
        ],
    )
    def test_fractional_valid(self, value, expected):
        assert number.fractional(value) == expected

    @pytest.mark.parametrize(
        "value",
        [
            "ten",
            None,
            [0.5],
        ],
    )
    def test_fractional_invalid(self, value):
        assert number.fractional(value) == value


class TestScientific:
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
        ],
    )
    def test_scientific_valid(self, value, precision, expected):
        assert number.scientific(value, precision) == expected

    @pytest.mark.parametrize(
        "value",
        [
            "foo",
            None,
            [500],
        ],
    )
    def test_scientific_invalid(self, value):
        assert number.scientific(value) == value
