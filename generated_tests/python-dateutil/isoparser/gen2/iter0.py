import io
from datetime import datetime, date, time, timedelta
import pytest
from dateutil import tz
from dateutil.parser.isoparser import isoparse, isoparser


class TestIsoparserInit:
    def test_valid_separators(self):
        assert isoparser(sep="T")._sep == b"T"
        assert isoparser(sep=" ")._sep == b" "
        assert isoparser(sep="_")._sep == b"_"
        assert isoparser(sep=None)._sep is None

    @pytest.mark.parametrize("sep", ["1", "9", "TT", "é", ""])
    def test_invalid_separators(self, sep):
        with pytest.raises(ValueError, match="Separator must be a single"):
            isoparser(sep=sep)


class TestTakesAsciiDecorator:
    def test_stream_input_string(self):
        parser = isoparser()
        stream = io.StringIO("2023-05-17")
        assert parser.isoparse(stream) == datetime(2023, 5, 17)

    def test_stream_input_bytes(self):
        parser = isoparser()
        stream = io.BytesIO(b"2023-05-17")
        assert parser.isoparse(stream) == datetime(2023, 5, 17)

    def test_non_ascii_string_raises_value_error(self):
        parser = isoparser()
        with pytest.raises(ValueError, match="ISO-8601 strings should contain only ASCII"):
            parser.isoparse("2023-05-17T00:00:00ç")

    def test_bytes_input(self):
        parser = isoparser()
        assert parser.isoparse(b"2023-05-17") == datetime(2023, 5, 17)


class TestIsoparseDateCommon:
    @pytest.mark.parametrize(
        "dt_str, expected",
        [
            ("2023", datetime(2023, 1, 1)),
            ("2023-05", datetime(2023, 5, 1)),
            ("202305", datetime(2023, 5, 1)),
            ("2023-05-17", datetime(2023, 5, 17)),
            ("20230517", datetime(2023, 5, 17)),
        ],
    )
    def test_valid_common_dates(self, dt_str, expected):
        assert isoparse(dt_str) == expected

    @pytest.mark.parametrize(
        "dt_str",
        [
            "202",
            "2023-1",
            "2023-05-1",
            "2023-05-17-01",
            "2023/05/17",
        ],
    )
    def test_invalid_common_dates(self, dt_str):
        with pytest.raises(ValueError):
            isoparse(dt_str)


class TestIsoparseDateUncommon:
    @pytest.mark.parametrize(
        "dt_str, expected",
        [
            ("2004-W53", datetime(2004, 12, 27)),
            ("2004W53", datetime(2004, 12, 27)),
            ("2004-W53-7", datetime(2005, 1, 2)),
            ("2004W537", datetime(2005, 1, 2)),
            ("2017-001", datetime(2017, 1, 1)),
            ("2017001", datetime(2017, 1, 1)),
            ("2016-366", datetime(2016, 12, 31)),
            ("2016366", datetime(2016, 12, 31)),
        ],
    )
    def test_valid_uncommon_dates(self, dt_str, expected):
        assert isoparse(dt_str) == expected

    @pytest.mark.parametrize(
        "dt_str",
        [
            "2004-W00",
            "2004-W54",
            "2004-W53-0",
            "2004-W53-8",
            "2004-W531",
            "2004W53-1",
            "2017-000",
            "2017-366",
            "2016-367",
            "201700",
        ],
    )
    def test_invalid_uncommon_dates(self, dt_str):
        with pytest.raises(ValueError):
            isoparse(dt_str)


class TestIsoparseTime:
    @pytest.mark.parametrize(
        "dt_str, expected",
        [
            ("2023-05-17T14", datetime(2023, 5, 17, 14, 0, 0)),
            ("2023-05-17T14:30", datetime(2023, 5, 17, 14, 30, 0)),
            ("2023-05-17T1430", datetime(2023, 5, 17, 14, 30, 0)),
            ("2023-05-17T14:30:45", datetime(2023, 5, 17, 14, 30, 45)),
            ("2023-05-17T143045", datetime(2023, 5, 17, 14, 30, 45)),
            ("2023-05-17T14:30:45.123456", datetime(2023, 5, 17, 14, 30, 45, 123456)),
            ("2023-05-17T14:30:45,123456", datetime(2023, 5, 17, 14, 30, 45, 123456)),
            ("2023-05-17T14:30:45.1", datetime(2023, 5, 17, 14, 30, 45, 100000)),
            ("2023-05-17T14:30:45.123456789", datetime(2023, 5, 17, 14, 30, 45, 123456)),
        ],
    )
    def test_valid_times(self, dt_str, expected):
        assert isoparse(dt_str) == expected

    def test_midnight_24(self):
        assert isoparse("2023-05-17T24:00:00") == datetime(2023, 5, 18, 0, 0, 0)
        assert isoparse("2023-05-17T24") == datetime(2023, 5, 18, 0, 0, 0)

    @pytest.mark.parametrize(
        "dt_str",
        [
            "2023-05-17T24:01:00",
            "2023-05-17T24:00:00.000001",
            "2023-05-17T1",
            "2023-05-17T14:3",
            "2023-05-17T14:30:4",
            "2023-05-17T14:30:45.abc",
        ],
    )
    def test_invalid_times(self, dt_str):
        with pytest.raises(ValueError):
            isoparse(dt_str)


class TestIsoparseTimezone:
    @pytest.mark.parametrize(
        "dt_str, expected_tz",
        [
            ("2023-05-17T14:30:00Z", tz.UTC),
            ("2023-05-17T14:30:00z", tz.UTC),
            ("2023-05-17T14:30:00+00:00", tz.UTC),
            ("2023-05-17T14:30:00-00:00", tz.UTC),
            ("2023-05-17T14:30:00+00", tz.UTC),
            ("2023-05-17T14:30:00+02:00", tz.tzoffset(None, 7200)),
            ("2023-05-17T14:30:00-0500", tz.tzoffset(None, -18000)),
            ("2023-05-17T14:30:00+03", tz.tzoffset(None, 10800)),
        ],
    )
    def test_valid_timezones(self, dt_str, expected_tz):
        res = isoparse(dt_str)
        assert res.tzinfo == expected_tz

    @pytest.mark.parametrize(
        "dt_str",
        [
            "2023-05-17T14:30:00+24:00",
            "2023-05-17T14:30:00+00:60",
            "2023-05-17T14:30:00+12345",
            "2023-05-17T14:30:0012:00",
        ],
    )
    def test_invalid_timezones(self, dt_str):
        with pytest.raises(ValueError):
            isoparse(dt_str)


class TestIsoparserCustomSeparator:
    def test_custom_separator(self):
        parser = isoparser(sep=" ")
        assert parser.isoparse("2023-05-17 14:30:00") == datetime(2023, 5, 17, 14, 30, 0)
        with pytest.raises(ValueError, match="String contains unknown ISO components"):
            parser.isoparse("2023-05-17T14:30:00")

    def test_any_separator_when_none(self):
        parser = isoparser(sep=None)
        assert parser.isoparse("2023-05-17T14:30:00") == datetime(2023, 5, 17, 14, 30, 0)
        assert parser.isoparse("2023-05-17 14:30:00") == datetime(2023, 5, 17, 14, 30, 0)
        assert parser.isoparse("2023-05-17_14:30:00") == datetime(2023, 5, 17, 14, 30, 0)


class TestParseIsodate:
    def test_valid_isodate(self):
        parser = isoparser()
        assert parser.parse_isodate("2023-05-17") == date(2023, 5, 17)

    def test_isodate_with_extra_components_raises(self):
        parser = isoparser()
        with pytest.raises(ValueError, match="String contains unknown ISO components"):
            parser.parse_isodate("2023-05-17T14:30:00")


class TestParseIsotime:
    def test_valid_isotime(self):
        parser = isoparser()
        assert parser.parse_isotime("14:30:45.123456") == time(14, 30, 45, 123456)

    def test_isotime_midnight_24(self):
        parser = isoparser()
        assert parser.parse_isotime("24:00:00") == time(0, 0, 0)

    def test_invalid_isotime_midnight_24(self):
        parser = isoparser()
        with pytest.raises(ValueError, match="Hour may only be 24 at 24:00:00.000"):
            parser.parse_isotime("24:01:00")


class TestParseTzstr:
    def test_zero_as_utc(self):
        parser = isoparser()
        assert parser.parse_tzstr("+00:00", zero_as_utc=True) == tz.UTC
        assert parser.parse_tzstr("+00:00", zero_as_utc=False) == tz.tzoffset(None, 0)

    def test_valid_tzstr(self):
        parser = isoparser()
        assert parser.parse_tzstr("Z") == tz.UTC
        assert parser.parse_tzstr("-03:00") == tz.tzoffset(None, -10800)

    @pytest.mark.parametrize("tzstr", ["+1", "+12345", "03:00", "+25:00", "+00:60"])
    def test_invalid_tzstr(self, tzstr):
        parser = isoparser()
        with pytest.raises(ValueError):
            parser.parse_tzstr(tzstr)
