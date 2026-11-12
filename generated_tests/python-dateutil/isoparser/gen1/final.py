import io
from datetime import date, datetime, time, timedelta
import pytest
from dateutil import tz
from dateutil.parser.isoparser import DEFAULT_ISOPARSER, isoparse, isoparser


class TestIsoparserInit:
    def test_init_default(self):
        parser = isoparser()
        assert parser._sep is None

    def test_init_valid_sep(self):
        parser = isoparser(sep="T")
        assert parser._sep == b"T"
        parser_space = isoparser(sep=" ")
        assert parser_space._sep == b" "

    @pytest.mark.parametrize("sep", ["TT", "1", "9", "é", "\u00e0"])
    def test_init_invalid_sep(self, sep):
        with pytest.raises(
            ValueError, match="Separator must be a single, non-numeric ASCII character"
        ):
            isoparser(sep=sep)


class TestTakesAsciiDecorator:
    def test_string_io_input(self):
        stream = io.StringIO("2023-05-15T14:30:00Z")
        assert isoparse(stream) == datetime(
            2023, 5, 15, 14, 30, 0, tzinfo=tz.UTC
        )

    def test_bytes_io_input(self):
        stream = io.BytesIO(b"2023-05-15T14:30:00Z")
        assert isoparse(stream) == datetime(
            2023, 5, 15, 14, 30, 0, tzinfo=tz.UTC
        )

    def test_bytes_input(self):
        assert isoparse(b"2023-05-15") == datetime(2023, 5, 15)

    def test_non_ascii_unicode(self):
        with pytest.raises(
            ValueError, match="ISO-8601 strings should contain only ASCII characters"
        ):
            isoparse("2023-05-15T14:00:00°")


class TestParseIsoDate:
    @pytest.mark.parametrize(
        "datestr,expected",
        [
            ("2023", date(2023, 1, 1)),
            ("2023-05", date(2023, 5, 1)),
            ("2023-05-15", date(2023, 5, 15)),
            ("20230515", date(2023, 5, 15)),
        ],
    )
    def test_parse_isodate_common(self, datestr, expected):
        parser = isoparser()
        assert parser.parse_isodate(datestr) == expected

    @pytest.mark.parametrize(
        "datestr,expected",
        [
            ("2023-W01", date(2023, 1, 2)),
            ("2023W01", date(2023, 1, 2)),
            ("2023-W01-1", date(2023, 1, 2)),
            ("2023W011", date(2023, 1, 2)),
            ("2023-W52-7", date(2023, 12, 31)),
            ("2023-032", date(2023, 2, 1)),
            ("2023032", date(2023, 2, 1)),
            ("2020-366", date(2020, 12, 31)),
        ],
    )
    def test_parse_isodate_uncommon(self, datestr, expected):
        parser = isoparser()
        assert parser.parse_isodate(datestr) == expected

    @pytest.mark.parametrize(
        "datestr",
        [
            "202",
            "2023-0",
            "2023-13-01",
            "2023-05-32",
            "2023-W00",
            "2023-W54",
            "2023-W01-0",
            "2023-W01-8",
            "2023-366",
            "2023-W011",
            "2023W01-1",
            "2023-05-15EXTRA",
        ],
    )
    def test_parse_isodate_invalid(self, datestr):
        parser = isoparser()
        with pytest.raises(ValueError):
            parser.parse_isodate(datestr)


class TestParseIsoTime:
    @pytest.mark.parametrize(
        "timestr,expected",
        [
            ("14", time(14, 0, 0)),
            ("14:30", time(14, 30, 0)),
            ("1430", time(14, 30, 0)),
            ("14:30:45", time(14, 30, 45)),
            ("143045", time(14, 30, 45)),
            ("14:30:45.123", time(14, 30, 45, 123000)),
            ("14:30:45,123456", time(14, 30, 45, 123456)),
            ("14:30:45.1234567", time(14, 30, 45, 123456)),
            ("24:00:00", time(0, 0, 0)),
            ("24", time(0, 0, 0)),
        ],
    )
    def test_parse_isotime_valid(self, timestr, expected):
        parser = isoparser()
        assert parser.parse_isotime(timestr) == expected

    @pytest.mark.parametrize(
        "timestr",
        [
            "1",
            "25:00:00",
            "14:60:00",
            "14:30:60",
            "24:01:00",
            "24:00:00.000001",
            "14:30:45EXTRA",
        ],
    )
    def test_parse_isotime_invalid(self, timestr):
        parser = isoparser()
        with pytest.raises(ValueError):
            parser.parse_isotime(timestr)


class TestParseTzStr:
    @pytest.mark.parametrize("tzstr", ["Z", "z"])
    def test_parse_tzstr_utc(self, tzstr):
        parser = isoparser()
        assert parser.parse_tzstr(tzstr) == tz.UTC

    @pytest.mark.parametrize(
        "tzstr,expected_offset",
        [
            ("+02:00", 7200),
            ("+0200", 7200),
            ("+02", 7200),
            ("-05:30", -19800),
            ("-0530", -19800),
            ("-05", -18000),
        ],
    )
    def test_parse_tzstr_offset(self, tzstr, expected_offset):
        parser = isoparser()
        parsed_tz = parser.parse_tzstr(tzstr)
        assert parsed_tz == tz.tzoffset(None, expected_offset)

    def test_parse_tzstr_zero_as_utc(self):
        parser = isoparser()
        assert parser.parse_tzstr("+00:00", zero_as_utc=True) == tz.UTC
        assert parser.parse_tzstr("+00:00", zero_as_utc=False) == tz.tzoffset(
            None, 0
        )

    @pytest.mark.parametrize(
        "tzstr",
        [
            "00:00",
            "+1",
            "+010",
            "+01:000",
            "+24:00",
            "+00:60",
            "INVALID",
        ],
    )
    def test_parse_tzstr_invalid(self, tzstr):
        parser = isoparser()
        with pytest.raises(ValueError):
            parser.parse_tzstr(tzstr)


class TestIsoparseDatetime:
    def test_isoparse_module_function(self):
        assert isoparse("2023-05-15T14:30:00") == datetime(
            2023, 5, 15, 14, 30, 0
        )

    @pytest.mark.parametrize(
        "dt_str,expected",
        [
            ("2023-05-15T14:30:45", datetime(2023, 5, 15, 14, 30, 45)),
            ("2023-05-15 14:30:45", datetime(2023, 5, 15, 14, 30, 45)),
            ("20230515T143045", datetime(2023, 5, 15, 14, 30, 45)),
            (
                "2023-05-15T14:30:45Z",
                datetime(2023, 5, 15, 14, 30, 45, tzinfo=tz.UTC),
            ),
            (
                "2023-05-15T14:30:45+03:00",
                datetime(
                    2023, 5, 15, 14, 30, 45, tzinfo=tz.tzoffset(None, 10800)
                ),
            ),
            (
                "2023-05-15T24:00:00",
                datetime(2023, 5, 16, 0, 0, 0),
            ),
            (
                "2023-12-31T24:00:00Z",
                datetime(2024, 1, 1, 0, 0, 0, tzinfo=tz.UTC),
            ),
        ],
    )
    def test_isoparse_valid(self, dt_str, expected):
        assert isoparse(dt_str) == expected

    def test_isoparse_custom_separator(self):
        parser_strict = isoparser(sep="T")
        assert parser_strict.isoparse("2023-05-15T14:30:00") == datetime(
            2023, 5, 15, 14, 30, 0
        )
        with pytest.raises(
            ValueError, match="String contains unknown ISO components"
        ):
            parser_strict.isoparse("2023-05-15 14:30:00")

    def test_isoparse_invalid_components(self):
        with pytest.raises(ValueError):
            isoparse("2023-05-15T14:30:00INVALID")
