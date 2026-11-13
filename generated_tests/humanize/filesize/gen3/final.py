import pytest
from humanize.filesize import naturalsize, suffixes


class TestSuffixes:
    def test_suffixes_structure(self):
        assert "decimal" in suffixes
        assert "binary" in suffixes
        assert "gnu" in suffixes
        assert len(suffixes["decimal"]) == 8
        assert len(suffixes["binary"]) == 8
        assert len(suffixes["gnu"]) == 8

    def test_suffixes_values(self):
        assert suffixes["decimal"] == ("kB", "MB", "GB", "TB", "PB", "EB", "ZB", "YB")
        assert suffixes["binary"] == ("KiB", "MiB", "GiB", "TiB", "PiB", "EiB", "ZiB", "YiB")
        assert suffixes["gnu"] == "KMGTPEZY"


class TestNaturalsizeDecimal:
    @pytest.mark.parametrize(
        "value, expected",
        [
            (0, "0 Bytes"),
            (1, "1 Byte"),
            (-1, "-1 Byte"),
            (999, "999 Bytes"),
            (-999, "-999 Bytes"),
            (1000, "1.0 kB"),
            (1500, "1.5 kB"),
            (1000000, "1.0 MB"),
            (3000000, "3.0 MB"),
            (10**9, "1.0 GB"),
            (10**12, "1.0 TB"),
            (10**15, "1.0 PB"),
            (10**18, "1.0 EB"),
            (10**21, "1.0 ZB"),
            (10**24, "1000.0 ZB"),
            (10**25, "10.0 YB"),
            (10**27, "1000.0 YB"),
            (-1000000, "-1.0 MB"),
        ],
    )
    def test_decimal_values(self, value, expected):
        assert naturalsize(value) == expected


class TestNaturalsizeBinary:
    @pytest.mark.parametrize(
        "value, expected",
        [
            (0, "0 Bytes"),
            (1, "1 Byte"),
            (-1, "-1 Byte"),
            (1023, "1023 Bytes"),
            (1024, "1.0 KiB"),
            (3000, "2.9 KiB"),
            (1024**2, "1.0 MiB"),
            (1024**3, "1.0 GiB"),
            (1024**4, "1.0 TiB"),
            (1024**5, "1.0 PiB"),
            (1024**6, "1.0 EiB"),
            (1024**7, "1.0 ZiB"),
            (1024**8, "1.0 YiB"),
            (1024**9, "1024.0 YiB"),
            (-1024**2, "-1.0 MiB"),
        ],
    )
    def test_binary_values(self, value, expected):
        assert naturalsize(value, binary=True) == expected


class TestNaturalsizeGNU:
    @pytest.mark.parametrize(
        "value, expected",
        [
            (0, "0B"),
            (1, "1B"),
            (-1, "-1B"),
            (300, "300B"),
            (1023, "1023B"),
            (1024, "1.0K"),
            (3000, "2.9K"),
            (1024**2, "1.0M"),
            (1024**3, "1.0G"),
            (1024**4, "1.0T"),
            (1024**5, "1.0P"),
            (1024**6, "1.0E"),
            (1024**7, "1.0Z"),
            (1024**8, "1.0Y"),
            (1024**9, "1024.0Y"),
            (-3000, "-2.9K"),
        ],
    )
    def test_gnu_values(self, value, expected):
        assert naturalsize(value, gnu=True) == expected

    def test_gnu_overrides_binary(self):
        assert naturalsize(3000, binary=False, gnu=True) == "2.9K"
        assert naturalsize(3000, binary=True, gnu=True) == "2.9K"


class TestNaturalsizeCustomFormat:
    @pytest.mark.parametrize(
        "value, fmt, kwargs, expected",
        [
            (3000, "%.3f", {"gnu": True}, "2.930K"),
            (3000, "%.3f", {"binary": True}, "2.930 KiB"),
            (3000, "%.0f", {}, "3 kB"),
            (1000000, "%.2f", {}, "1.00 MB"),
            (1024, "%i", {"binary": True}, "1 KiB"),
        ],
    )
    def test_custom_format_strings(self, value, fmt, kwargs, expected):
        assert naturalsize(value, format=fmt, **kwargs) == expected


class TestNaturalsizeTypesAndEdgeCases:
    @pytest.mark.parametrize(
        "value, expected",
        [
            ("1000", "1.0 kB"),
            ("3000.5", "3.0 kB"),
            (1000.0, "1.0 kB"),
            (1.0, "1 Byte"),
            (0.0, "0 Bytes"),
        ],
    )
    def test_valid_input_types(self, value, expected):
        assert naturalsize(value) == expected

    @pytest.mark.parametrize(
        "invalid_value, expected_exception",
        [
            ("not_a_number", ValueError),
            (None, TypeError),
            ([], TypeError),
            ({}, TypeError),
        ],
    )
    def test_invalid_input_types(self, invalid_value, expected_exception):
        with pytest.raises(expected_exception):
            naturalsize(invalid_value)
