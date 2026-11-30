# -*- coding: utf-8 -*-
from datetime import datetime, time, timedelta, timezone
import pytest

from dateutil.utils import default_tzinfo, today, within_delta


# Standard helper timezones
TZ_UTC = timezone.utc
TZ_EST = timezone(timedelta(hours=-5))
TZ_JST = timezone(timedelta(hours=9))


class TestToday:
    def test_today_naive(self, monkeypatch):
        class MockDatetime(datetime):
            @classmethod
            def now(cls, tz=None):
                return datetime(2023, 10, 15, 14, 30, 45)

        monkeypatch.setattr("dateutil.utils.datetime", MockDatetime)

        result = today()

        assert result == datetime(2023, 10, 15, 0, 0, 0)
        assert result.tzinfo is None

    def test_today_aware(self, monkeypatch):
        target_tz = TZ_EST

        class MockDatetime(datetime):
            @classmethod
            def now(cls, tz=None):
                return datetime(2023, 10, 15, 23, 45, 0, tzinfo=tz)

        monkeypatch.setattr("dateutil.utils.datetime", MockDatetime)

        result = today(tzinfo=target_tz)

        assert result == datetime(2023, 10, 15, 0, 0, 0, tzinfo=target_tz)
        assert result.tzinfo == target_tz

    def test_today_timezone_day_boundary(self, monkeypatch):
        # Test timezone causing date shift compared to UTC
        class MockDatetime(datetime):
            @classmethod
            def now(cls, tz=None):
                # 2023-10-15 22:00:00 UTC is 2023-10-16 07:00:00 JST
                if tz == TZ_JST:
                    return datetime(2023, 10, 16, 7, 0, 0, tzinfo=tz)
                return datetime(2023, 10, 15, 22, 0, 0, tzinfo=tz)

        monkeypatch.setattr("dateutil.utils.datetime", MockDatetime)

        result_jst = today(tzinfo=TZ_JST)

        assert result_jst == datetime(2023, 10, 16, 0, 0, 0, tzinfo=TZ_JST)
        assert result_jst.tzinfo == TZ_JST


class TestDefaultTzinfo:
    def test_naive_datetime_attaches_tzinfo(self):
        dt_naive = datetime(2023, 5, 10, 12, 0, 0)
        result = default_tzinfo(dt_naive, TZ_UTC)

        assert result.tzinfo == TZ_UTC
        assert result.year == 2023
        assert result.hour == 12

    def test_aware_datetime_retains_original_tzinfo(self):
        dt_aware = datetime(2023, 5, 10, 12, 0, 0, tzinfo=TZ_EST)
        result = default_tzinfo(dt_aware, TZ_UTC)

        assert result.tzinfo == TZ_EST
        assert result.tzinfo != TZ_UTC
        assert result == dt_aware

    @pytest.mark.parametrize(
        "dt, tz, expected_tz",
        [
            (
                datetime(2020, 1, 1, 0, 0),
                TZ_EST,
                TZ_EST,
            ),
            (
                datetime(2020, 1, 1, 0, 0, tzinfo=TZ_JST),
                TZ_EST,
                TZ_JST,
            ),
            (
                datetime(2020, 1, 1, 0, 0),
                None,
                None,
            ),
        ],
    )
    def test_default_tzinfo_parametrized(self, dt, tz, expected_tz):
        result = default_tzinfo(dt, tz)
        assert result.tzinfo == expected_tz


class TestWithinDelta:
    def test_exact_same_datetime(self):
        dt = datetime(2023, 1, 1, 12, 0, 0)
        assert within_delta(dt, dt, timedelta(0)) is True

    @pytest.mark.parametrize(
        "dt1, dt2, delta, expected",
        [
            # Within range (positive difference)
            (
                datetime(2023, 1, 1, 12, 0, 5),
                datetime(2023, 1, 1, 12, 0, 0),
                timedelta(seconds=10),
                True,
            ),
            # Within range (negative difference)
            (
                datetime(2023, 1, 1, 12, 0, 0),
                datetime(2023, 1, 1, 12, 0, 5),
                timedelta(seconds=10),
                True,
            ),
            # Exact boundary
            (
                datetime(2023, 1, 1, 12, 0, 10),
                datetime(2023, 1, 1, 12, 0, 0),
                timedelta(seconds=10),
                True,
            ),
            # Outside range
            (
                datetime(2023, 1, 1, 12, 0, 11),
                datetime(2023, 1, 1, 12, 0, 0),
                timedelta(seconds=10),
                False,
            ),
            # Negative delta handling (should use absolute value)
            (
                datetime(2023, 1, 1, 12, 0, 5),
                datetime(2023, 1, 1, 12, 0, 0),
                timedelta(seconds=-10),
                True,
            ),
            (
                datetime(2023, 1, 1, 12, 0, 15),
                datetime(2023, 1, 1, 12, 0, 0),
                timedelta(seconds=-10),
                False,
            ),
        ],
    )
    def test_within_delta_cases(self, dt1, dt2, delta, expected):
        assert within_delta(dt1, dt2, delta) is expected

    def test_within_delta_aware_datetimes(self):
        dt1 = datetime(2023, 1, 1, 12, 0, 0, tzinfo=TZ_UTC)
        # 07:00 EST is equivalent to 12:00 UTC
        dt2 = datetime(2023, 1, 1, 7, 0, 2, tzinfo=TZ_EST)

        assert within_delta(dt1, dt2, timedelta(seconds=5)) is True
        assert within_delta(dt1, dt2, timedelta(seconds=1)) is False

    def test_within_delta_mismatched_awareness_raises_type_error(self):
        dt_naive = datetime(2023, 1, 1, 12, 0, 0)
        dt_aware = datetime(2023, 1, 1, 12, 0, 0, tzinfo=TZ_UTC)

        with pytest.raises(TypeError):
            within_delta(dt_naive, dt_aware, timedelta(seconds=10))
