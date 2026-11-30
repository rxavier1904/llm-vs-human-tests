import pytest
from humanize.filesize import naturalsize, suffixes


class TestNaturalsizeDecimal:
    def test_bytes_singular(self):
        assert naturalsize(1) == "1 Byte"
        assert naturalsize(1.0) == "1 Byte"
        assert naturalsize("1") == "1 Byte"

    def test_bytes_plural(self):
        assert naturalsize(0) == "0 Bytes"
        assert naturalsize(2) == "2 Bytes"
        assert naturalsize(999) == "999 Bytes"

    def test_negative_bytes(self):
        assert naturalsize(-1) == "-1 Byte"
        assert naturalsize(-2) == "-2 Bytes"
        assert naturalsize(-1000) == "-1.0 kB"

    def test_decimal_units(self):
        assert naturalsize(1000) == "1.0 kB"
        assert naturalsize(3000000) == "3.0 MB"
        assert naturalsize(1000000000) == "1.0 GB"

    def test_all_decimal_suffixes(self):
        expected = [
            (1000**1, "1.0 kB"),
            (1000**2, "1.0 MB"),
            (1000**3, "1.0 GB"),
            (1000**4, "1.0 TB"),
            (1000**5, "1.0 PB"),
            (1000**6, "1.0 EB"),
            (1000**7, "1.0 ZB"),
            (10**25, "10.0 YB"),
        ]
        for val, expected_str in expected:
            assert naturalsize(val) == expected_str


class TestNaturalsizeBinary:
    def test_bytes_singular_and_plural(self):
        assert naturalsize(0, binary=True) == "0 Bytes"
        assert naturalsize(1, binary=True) == "1 Byte"
        assert naturalsize(1023, binary=True) == "1023 Bytes"

    def test_binary_units(self):
        assert naturalsize(1024, binary=True) == "1.0 KiB"
        assert naturalsize(3000, binary=True) == "2.9 KiB"
        assert naturalsize(1024 * 1024, binary=True) == "1.0 MiB"

    def test_all_binary_suffixes(self):
        val = 1024
        for suffix in suffixes["binary"]:
            assert naturalsize(val, binary=True) == f"1.0 {suffix}"
            val *= 1024


class TestNaturalsizeGNU:
    def test_gnu_bytes(self):
        assert naturalsize(0, gnu=True) == "0B"
        assert naturalsize(1, gnu=True) == "1B"
        assert naturalsize(300, gnu=True) == "300B"
        assert naturalsize(300, False, True) == "300B"

    def test_gnu_units(self):
        assert naturalsize(1024, gnu=True) == "1.0K"
        assert naturalsize(3000, gnu=True) == "2.9K"
        assert naturalsize(3000, False, True) == "2.9K"
        assert naturalsize(1024 * 1024, gnu=True) == "1.0M"

    def test_gnu_overrides_binary(self):
        assert naturalsize(3000, binary=False, gnu=True) == "2.9K"
        assert naturalsize(3000, binary=True, gnu=True) == "2.9K"

    def test_gnu_negative(self):
        assert naturalsize(-1, gnu=True) == "-1B"
        assert naturalsize(-3000, gnu=True) == "-2.9K"


class TestNaturalsizeFormatting:
    def test_custom_format(self):
        assert naturalsize(3000, False, True, "%.3f") == "2.930K"
        assert naturalsize(3000, format="%.2f") == "3.00 kB"
        assert naturalsize(3000, format="%d") == "3 kB"
        assert naturalsize(1024, binary=True, format="%.0f") == "1 KiB"


class TestNaturalsizeEdgeCases:
    def test_exceeding_max_suffix(self):
        val_decimal = 10**27
        assert naturalsize(val_decimal) == "1000.0 YB"

        val_binary = 1024**9
        assert naturalsize(val_binary, binary=True) == "1024.0 YiB"

        val_gnu = 1024**9
        assert naturalsize(val_gnu, gnu=True) == "1024.0Y"

    def test_float_inputs(self):
        assert naturalsize(1000.5) == "1.0 kB"
        assert naturalsize(0.0) == "0 Bytes"
        assert naturalsize(1.0) == "1 Byte"

    def test_string_inputs(self):
        assert naturalsize("3000000") == "3.0 MB"
        assert naturalsize("1024", binary=True) == "1.0 KiB"

    def test_invalid_inputs(self):
        with pytest.raises(ValueError):
            naturalsize("not_a_number")

        with pytest.raises((TypeError, ValueError)):
            naturalsize(None)


class TestSuffixesData:
    def test_suffixes_dict_keys(self):
        assert "decimal" in suffixes
        assert "binary" in suffixes
        assert "gnu" in suffixes

    def test_suffixes_lengths(self):
        assert len(suffixes["decimal"]) == 8
        assert len(suffixes["binary"]) == 8
        assert len(suffixes["gnu"]) == 8
