from datetime import datetime, timedelta
import pytest
from dateutil.tz import tzoffset, tzutc
from dateutil.utils import default_tzinfo, today, within_delta


class TestToday:
    def test_today_naive(self):
        now = datetime.now()
        res = today()
        assert res.tzinfo is None
        assert res.hour == 0
        assert res.minute == 0
        assert res.second == 0
        assert res.microsecond == 0
        assert (res.year, res.month, res.day) == (now.year, now.month, now.day)

    def test_today_with_tzinfo(self):
        tz = tzoffset("EST", -18000)
        now_tz = datetime.now(tz)
        res = today(tzinfo=tz)

        assert res.tzinfo == tz
        assert res.hour == 0
        assert res.minute == 0
        assert res.second == 0
        assert res.microsecond == 0
        assert (res.year, res.month, res.day) == (
            now_tz.year,
            now_tz.month,
            now_tz.day,
        )


class TestDefaultTzinfo:
    def test_default_tzinfo_on_naive_datetime(self):
        tz = tzoffset("EST", -18000)
        dt = datetime(2023, 1, 1, 12, 30, 45)
        res = default_tzinfo(dt, tz)

        assert res.tzinfo == tz
        assert res.year == dt.year
        assert res.month == dt.month
        assert res.day == dt.day
        assert res.hour == dt.hour
        assert res.minute == dt.minute
        assert res.second == dt.second

    def test_default_tzinfo_on_aware_datetime(self):
        original_tz = tzutc()
        new_tz = tzoffset("EST", -18000)
        dt = datetime(2023, 1, 1, 12, 30, tzinfo=original_tz)
        res = default_tzinfo(dt, new_tz)

        assert res.tzinfo == original_tz
        assert res.tzinfo != new_tz
        assert res == dt

    def test_default_tzinfo_with_none_tzinfo(self):
        dt = datetime(2023, 1, 1, 12, 0)
        res = default_tzinfo(dt, None)
        assert res.tzinfo is None
        assert res == dt


class TestWithinDelta:
    def test_within_delta_equal_datetimes(self):
        dt1 = datetime(2023, 5, 10, 10, 0, 0)
        dt2 = datetime(2023, 5, 10, 10, 0, 0)
        delta = timedelta(seconds=5)
        assert within_delta(dt1, dt2, delta) is True

    def test_within_delta_inside_range(self):
        dt1 = datetime(2023, 5, 10, 10, 0, 3)
        dt2 = datetime(2023, 5, 10, 10, 0, 0)
        delta = timedelta(seconds=5)
        assert within_delta(dt1, dt2, delta) is True
        assert within_delta(dt2, dt1, delta) is True

    def test_within_delta_exact_boundary(self):
        dt1 = datetime(2023, 5, 10, 10, 0, 5)
        dt2 = datetime(2023, 5, 10, 10, 0, 0)
        delta = timedelta(seconds=5)
        assert within_delta(dt1, dt2, delta) is True
        assert within_delta(dt2, dt1, delta) is True

    def test_within_delta_outside_range(self):
        dt1 = datetime(2023, 5, 10, 10, 0, 6)
        dt2 = datetime(2023, 5, 10, 10, 0, 0)
        delta = timedelta(seconds=5)
        assert within_delta(dt1, dt2, delta) is False
        assert within_delta(dt2, dt1, delta) is False

    def test_within_delta_negative_delta(self):
        dt1 = datetime(2023, 5, 10, 10, 0, 3)
        dt2 = datetime(2023, 5, 10, 10, 0, 0)
        delta = timedelta(seconds=-5)
        assert within_delta(dt1, dt2, delta) is True

    def test_within_delta_zero_delta(self):
        dt1 = datetime(2023, 5, 10, 10, 0, 0)
        dt2 = datetime(2023, 5, 10, 10, 0, 0)
        dt3 = datetime(2023, 5, 10, 10, 0, 1)
        delta = timedelta(seconds=0)

        assert within_delta(dt1, dt2, delta) is True
        assert within_delta(dt1, dt3, delta) is False
