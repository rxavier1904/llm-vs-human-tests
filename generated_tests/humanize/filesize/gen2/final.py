import pytest

from humanize.filesize import naturalsize, suffixes


def test_suffixes_structure():
    assert "decimal" in suffixes
    assert "binary" in suffixes
    assert "gnu" in suffixes
    assert isinstance(suffixes["decimal"], tuple)
    assert isinstance(suffixes["binary"], tuple)
    assert isinstance(suffixes["gnu"], str)


@pytest.mark.parametrize(
    "value, expected",
    [
        (0, "0 Bytes"),
        (1, "1 Byte"),
        (-1, "-1 Byte"),
        (500, "500 Bytes"),
        (-500, "-500 Bytes"),
        (999, "999 Bytes"),
        (-999, "-999 Bytes"),
        (1000, "1.0 kB"),
        (-1000, "-1.0 kB"),
        (1000000, "1.0 MB"),
        (3000000, "3.0 MB"),
        (10**9, "1.0 GB"),
        (10**12, "1.0 TB"),
        (10**15, "1.0 PB"),
        (10**18, "1.0 EB"),
        (10**21, "1.0 ZB"),
        (10**24, "1000.0 ZB"),
        (10**27, "1000.0 YB"),
    ],
)
def test_naturalsize_decimal(value, expected):
    assert naturalsize(value) == expected


@pytest.mark.parametrize(
    "value, expected",
    [
        (0, "0 Bytes"),
        (1, "1 Byte"),
        (-1, "-1 Byte"),
        (1023, "1023 Bytes"),
        (-1023, "-1023 Bytes"),
        (1024, "1.0 KiB"),
        (-1024, "-1.0 KiB"),
        (3000, "2.9 KiB"),
        (1024**2, "1.0 MiB"),
        (1024**3, "1.0 GiB"),
        (1024**4, "1.0 TiB"),
        (1024**5, "1.0 PiB"),
        (1024**6, "1.0 EiB"),
        (1024**7, "1.0 ZiB"),
        (1024**8, "1.0 YiB"),
        (1024**9, "1024.0 YiB"),
    ],
)
def test_naturalsize_binary(value, expected):
    assert naturalsize(value, binary=True) == expected


@pytest.mark.parametrize(
    "value, expected",
    [
        (0, "0B"),
        (1, "1B"),
        (-1, "-1B"),
        (300, "300B"),
        (1023, "1023B"),
        (-1023, "-1023B"),
        (1024, "1.0K"),
        (-1024, "-1.0K"),
        (3000, "2.9K"),
        (1024**2, "1.0M"),
        (1024**3, "1.0G"),
        (1024**4, "1.0T"),
        (1024**5, "1.0P"),
        (1024**6, "1.0E"),
        (1024**7, "1.0Z"),
        (1024**8, "1.0Y"),
        (1024**9, "1024.0Y"),
    ],
)
def test_naturalsize_gnu(value, expected):
    assert naturalsize(value, gnu=True) == expected
    assert naturalsize(value, binary=True, gnu=True) == expected


@pytest.mark.parametrize(
    "value, format_str, binary, gnu, expected",
    [
        (3000, "%.3f", False, True, "2.930K"),
        (3000000, "%.2f", False, False, "3.00 MB"),
        (1024, "%d", True, False, "1 KiB"),
        (1500, "%.0f", False, False, "2 kB"),
    ],
)
def test_naturalsize_custom_format(value, format_str, binary, gnu, expected):
    assert naturalsize(value, binary=binary, gnu=gnu, format=format_str) == expected


@pytest.mark.parametrize(
    "value, expected",
    [
        ("3000000", "3.0 MB"),
        (3000000.0, "3.0 MB"),
        ("1", "1 Byte"),
        ("0", "0 Bytes"),
    ],
)
def test_naturalsize_input_types(value, expected):
    assert naturalsize(value) == expected


def test_naturalsize_invalid_inputs():
    with pytest.raises(ValueError):
        naturalsize("invalid_string")

    with pytest.raises((TypeError, ValueError)):
        naturalsize(None)
