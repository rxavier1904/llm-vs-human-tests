from datetime import datetime, time, timedelta, timezone
import pytest

from dateutil.utils import default_tzinfo, today, within_delta


class TestToday:
    def test_today_naive(self):
        now = datetime.now()
        res = today()
        assert res.tzinfo is None
        assert res.time() == time(0, 0, 0, 0)
        assert res.date() == now.date()

    def test_today_with_tzinfo(self):
        tz = timezone(timedelta(hours=-3))
        now = datetime.now(tz)
        res = today(tzinfo=tz)
        assert res.tzinfo == tz
        assert res.timetz() == time(0, 0, 0, 0, tzinfo=tz)
        assert res.date() == now.date()

    def test_today_utc(self):
        tz = timezone.utc
        now = datetime.now(tz)
        res = today(tzinfo=tz)
        assert res.tzinfo == timezone.utc
        assert res.timetz() == time(0, 0, 0, 0, tzinfo=timezone.utc)
        assert res.date() == now.date()


class TestDefaultTzinfo:
    def test_naive_datetime(self):
        dt = datetime(2023, 1, 1, 12, 30)
        tz = timezone.utc
        res = default_tzinfo(dt, tz)
        assert res.tzinfo == tz
        assert res.year == 2023
        assert res.month == 1
        assert res.day == 1
        assert res.hour == 12
        assert res.minute == 30

    def test_aware_datetime_remains_unchanged(self):
        original_tz = timezone(timedelta(hours=2))
        new_tz = timezone.utc
        dt = datetime(2023, 1, 1, 12, 30, tzinfo=original_tz)
        res = default_tzinfo(dt, new_tz)
        assert res.tzinfo == original_tz
        assert res.tzinfo != new_tz

    def test_naive_datetime_with_none_tzinfo(self):
        dt = datetime(2023, 1, 1, 12, 30)
        res = default_tzinfo(dt, None)
        assert res.tzinfo is None
        assert res == dt


class TestWithinDelta:
    @pytest.mark.parametrize(
        "dt1, dt2, delta, expected",
        [
            # Equal datetimes
            (
                datetime(2023, 1, 1, 12, 0, 0),
                datetime(2023, 1, 1, 12, 0, 0),
                timedelta(seconds=10),
                True,
            ),
            # dt1 > dt2 within delta
            (
                datetime(2023, 1, 1, 12, 0, 5),
                datetime(2023, 1, 1, 12, 0, 0),
                timedelta(seconds=10),
                True,
            ),
            # dt1 < dt2 within delta
            (
                datetime(2023, 1, 1, 12, 0, 0),
                datetime(2023, 1, 1, 12, 0, 5),
                timedelta(seconds=10),
                True,
            ),
            # Exactly on upper boundary
            (
                datetime(2023, 1, 1, 12, 0, 10),
                datetime(2023, 1, 1, 12, 0, 0),
                timedelta(seconds=10),
                True,
            ),
            # Exactly on lower boundary
            (
                datetime(2023, 1, 1, 12, 0, 0),
                datetime(2023, 1, 1, 12, 0, 10),
                timedelta(seconds=10),
                True,
            ),
            # Outside delta (positive difference)
            (
                datetime(2023, 1, 1, 12, 0, 11),
                datetime(2023, 1, 1, 12, 0, 0),
                timedelta(seconds=10),
                False,
            ),
            # Outside delta (negative difference)
            (
                datetime(2023, 1, 1, 12, 0, 0),
                datetime(2023, 1, 1, 12, 0, 11),
                timedelta(seconds=10),
                False,
            ),
            # Negative delta handling (abs check)
            (
                datetime(2023, 1, 1, 12, 0, 5),
                datetime(2023, 1, 1, 12, 0, 0),
                -timedelta(seconds=10),
                True,
            ),
            # Microsecond precision within delta
            (
                datetime(2023, 1, 1, 12, 0, 0, 500),
                datetime(2023, 1, 1, 12, 0, 0, 0),
                timedelta(microseconds=1000),
                True,
            ),
            # Microsecond precision outside delta
            (
                datetime(2023, 1, 1, 12, 0, 0, 1500),
                datetime(2023, 1, 1, 12, 0, 0, 0),
                timedelta(microseconds=1000),
                False,
            ),
            # Zero delta with equal datetimes
            (
                datetime(2023, 1, 1, 12, 0, 0),
                datetime(2023, 1, 1, 12, 0, 0),
                timedelta(0),
                True,
            ),
            # Zero delta with unequal datetimes
            (
                datetime(2023, 1, 1, 12, 0, 1),
                datetime(2023, 1, 1, 12, 0, 0),
                timedelta(0),
                False,
            ),
        ],
    )
    def test_within_delta(self, dt1, dt2, delta, expected):
        assert within_delta(dt1, dt2, delta) is expected

    def test_within_delta_aware_datetimes(self):
        tz = timezone.utc
        dt1 = datetime(2023, 1, 1, 12, 0, 5, tzinfo=tz)
        dt2 = datetime(2023, 1, 1, 12, 0, 0, tzinfo=tz)
        delta = timedelta(seconds=10)
        assert within_delta(dt1, dt2, delta) is True
