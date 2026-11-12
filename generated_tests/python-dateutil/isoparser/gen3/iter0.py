import io
from datetime import date, datetime, time, timedelta
import pytest
from dateutil import tz
from dateutil.parser.isoparser import isoparse, isoparser


class TestIsoparserInit:
    def test_default_init(self):
        parser = isoparser()
        assert parser._sep is None

    @pytest.mark.parametrize("sep", ["T", " ", "-", "_", "a"])
    def test_valid_separators(self, sep):
        parser = isoparser(sep=sep)
        assert parser._sep == sep.encode("ascii")

    @pytest.mark.parametrize("sep", ["", "TT", "1", "9", "é", "\u0080"])
    def test_invalid_separators(self, sep):
        with pytest.raises(
            ValueError, match="Separator must be a single, non-numeric ASCII character"
        ):
            isoparser(sep=sep)


class TestTakesAsciiDecorator:
    @pytest.mark.parametrize(
        "input_val, expected",
        [
            ("2021-05-10", date(2021, 5, 10)),
            (b"2021-05-10", date(2021, 5, 10)),
            (io.StringIO("2021-05-10"), date(2021, 5, 10)),
            (io.BytesIO(b"2021-05-10"), date(2021, 5, 10)),
        ],
    )
    def test_input_types(self, input_val, expected):
        parser = isoparser()
        assert parser.parse_isodate(input_val) == expected

    def test_non_ascii_unicode_raises_value_error(self):
        parser = isoparser()
        with pytest.raises(
            ValueError, match="ISO-8601 strings should contain only ASCII characters"
        ):
            parser.parse_isodate("2021-05-10T12:00:00é")


class TestParseIsodate:
    @pytest.mark.parametrize(
        "datestr, expected",
        [
            ("2021", date(2021, 1, 1)),
            ("2021-05", date(2021, 5, 1)),
            ("202105", date(2021, 5, 1)),
            ("2021-05-10", date(2021, 5, 10)),
            ("20210510", date(2021, 5, 10)),
        ],
    )
    def test_common_date_formats(self, datestr, expected):
        parser = isoparser()
        assert parser.parse_isodate(datestr) == expected

    @pytest.mark.parametrize(
        "datestr, expected",
        [
            ("2021-001", date(2021, 1, 1)),
            ("2021001", date(2021, 1, 1)),
            ("2020-366", date(2020, 12, 31)),
            ("2020366", date(2020, 12, 31)),
        ],
    )
    def test_uncommon_ordinal_dates(self, datestr, expected):
        parser = isoparser()
        assert parser.parse_isodate(datestr) == expected

    @pytest.mark.parametrize(
        "datestr, expected",
        [
            ("2021-W01", date(2021, 1, 4)),
            ("2021W01", date(2021, 1, 4)),
            ("2021-W01-1", date(2021, 1, 4)),
            ("2021W011", date(2021, 1, 4)),
            ("2021-W52-7", date(2022, 1, 2)),
        ],
    )
    def test_uncommon_week_dates(self, datestr, expected):
        parser = isoparser()
        assert parser.parse_isodate(datestr) == expected

    @pytest.mark.parametrize(
        "datestr, match",
        [
            ("202", "ISO string too short"),
            ("2021-1", "Invalid common month"),
            ("2021051", "Invalid common day"),
            ("2021-05-1", "Invalid common day"),
            ("2021-05/10", "Invalid separator in ISO string"),
            ("202105-10", "Invalid ISO format"),
            ("2019-366", "Invalid ordinal day 366 for year 2019"),
            ("2021-000", "Invalid ordinal day 0 for year 2021"),
            ("2021-W00", "Invalid week: 0"),
            ("2021-W54", "Invalid week: 54"),
            ("2021-W01-0", "Invalid weekday: 0"),
            ("2021-W01-8", "Invalid weekday: 8"),
            ("2021-W011", "Inconsistent use of dash separator"),
            ("2021W01-1", "Inconsistent use of dash separator"),
            ("2021-05-10X", "String contains unknown ISO components"),
        ],
    )
    def test_invalid_isodate(self, datestr, match):
        parser = isoparser()
        with pytest.raises(ValueError, match=match):
            parser.parse_isodate(datestr)


class TestParseIsotime:
    @pytest.mark.parametrize(
        "timestr, expected",
        [
            ("12", time(12, 0, 0)),
            ("12:34", time(12, 34, 0)),
            ("1234", time(12, 34, 0)),
            ("12:34:56", time(12, 34, 56)),
            ("123456", time(12, 34, 56)),
            ("12:34:56.123456", time(12, 34, 56, 123456)),
            ("12:34:56,123456", time(12, 34, 56, 123456)),
            ("12:34:56.1", time(12, 34, 56, 100000)),
            ("12:34:56.123456789", time(12, 34, 56, 123456)),
        ],
    )
    def test_valid_isotime(self, timestr, expected):
        parser = isoparser()
        assert parser.parse_isotime(timestr) == expected

    def test_isotime_midnight_24(self):
        parser = isoparser()
        assert parser.parse_isotime("24") == time(0, 0, 0)
        assert parser.parse_isotime("24:00:00") == time(0, 0, 0)

    @pytest.mark.parametrize(
        "timestr, match",
        [
            ("1", "ISO time too short"),
            ("24:01:00", "Hour may only be 24 at 24:00:00.000"),
            ("24:00:00.001", "Hour may only be 24 at 24:00:00.000"),
            ("12:34:56extra", "Unused components in ISO string"),
        ],
    )
    def test_invalid_isotime(self, timestr, match):
        parser = isoparser()
        with pytest.raises(ValueError, match=match):
            parser.parse_isotime(timestr)

    def test_isotime_with_tz(self):
        parser = isoparser()
        t = parser.parse_isotime("12:34:56+02:00")
        assert t == time(12, 34, 56, tzinfo=tz.tzoffset(None, 7200))


class TestParseTzstr:
    @pytest.mark.parametrize("tzstr", ["Z", "z"])
    def test_utc_z(self, tzstr):
        parser = isoparser()
        assert parser.parse_tzstr(tzstr) is tz.UTC

    @pytest.mark.parametrize(
        "tzstr, zero_as_utc, expected",
        [
            ("+00:00", True, tz.UTC),
            ("-00:00", True, tz.UTC),
            ("+0000", True, tz.UTC),
            ("+00", True, tz.UTC),
            ("+00:00", False, tz.tzoffset(None, 0)),
            ("+02:00", True, tz.tzoffset(None, 7200)),
            ("-05:00", True, tz.tzoffset(None, -18000)),
            ("+0530", True, tz.tzoffset(None, 19800)),
            ("-03", True, tz.tzoffset(None, -10800)),
        ],
    )
    def test_tzoffset_valid(self, tzstr, zero_as_utc, expected):
        parser = isoparser()
        assert parser.parse_tzstr(tzstr, zero_as_utc=zero_as_utc) == expected

    @pytest.mark.parametrize(
        "tzstr, match",
        [
            ("02:00", "Time zone offset requires sign"),
            ("+2", "Time zone offset must be 1, 3, 5 or 6 characters"),
            ("+02:000", "Time zone offset must be 1, 3, 5 or 6 characters"),
            ("+24:00", "Invalid hours in time zone offset"),
            ("+02:60", "Invalid minutes in time zone offset"),
        ],
    )
    def test_invalid_tzstr(self, tzstr, match):
        parser = isoparser()
        with pytest.raises(ValueError, match=match):
            parser.parse_tzstr(tzstr)


class TestIsoparse:
    @pytest.mark.parametrize(
        "dt_str, expected",
        [
            ("2021-05-10", datetime(2021, 5, 10, 0, 0)),
            ("2021-05-10T12:34:56", datetime(2021, 5, 10, 12, 34, 56)),
            (
                "2021-05-10T12:34:56.123456",
                datetime(2021, 5, 10, 12, 34, 56, 123456),
            ),
            (
                "2021-05-10T12:34:56Z",
                datetime(2021, 5, 10, 12, 34, 56, tzinfo=tz.UTC),
            ),
            (
                "2021-05-10T12:34:56+02:00",
                datetime(
                    2021, 5, 10, 12, 34, 56, tzinfo=tz.tzoffset(None, 7200)
                ),
            ),
        ],
    )
    def test_isoparse_datetime(self, dt_str, expected):
        parser = isoparser()
        assert parser.isoparse(dt_str) == expected

    def test_isoparse_midnight_24_rollover(self):
        parser = isoparser()
        parsed = parser.isoparse("2021-05-10T24:00:00")
        assert parsed == datetime(2021, 5, 11, 0, 0, 0)

    def test_isoparse_custom_separator(self):
        parser = isoparser(sep=" ")
        assert parser.isoparse("2021-05-10 12:34:56") == datetime(
            2021, 5, 10, 12, 34, 56
        )
        with pytest.raises(
            ValueError, match="String contains unknown ISO components"
        ):
            parser.isoparse("2021-05-10T12:34:56")

    def test_isoparse_any_separator_when_sep_none(self):
        parser = isoparser(sep=None)
        assert parser.isoparse("2021-05-10T12:34:56") == datetime(
            2021, 5, 10, 12, 34, 56
        )
        assert parser.isoparse("2021-05-10 12:34:56") == datetime(
            2021, 5, 10, 12, 34, 56
        )
        assert parser.isoparse("2021-05-10_12:34:56") == datetime(
            2021, 5, 10, 12, 34, 56
        )

    def test_global_isoparse_function(self):
        assert isoparse("2021-05-10T12:34:56") == datetime(
            2021, 5, 10, 12, 34, 56
        )
