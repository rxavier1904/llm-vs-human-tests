import copy
import datetime as dt
import functools
from collections import OrderedDict, namedtuple

import pytest
from marshmallow.base import FieldABC
from marshmallow.exceptions import FieldInstanceResolutionError
from marshmallow.utils import (
    EXCLUDE,
    INCLUDE,
    RAISE,
    _Missing,
    callable_or_raise,
    ensure_text_type,
    from_iso_date,
    from_iso_datetime,
    from_iso_time,
    from_rfc,
    get_fixed_timezone,
    get_func_args,
    get_value,
    is_aware,
    is_collection,
    is_generator,
    is_instance_or_subclass,
    is_iterable_but_not_string,
    is_keyed_tuple,
    isoformat,
    missing,
    pluck,
    pprint,
    rfcformat,
    resolve_field_instance,
    set_value,
    to_iso_date,
    to_iso_time,
)
from marshmallow.warnings import RemovedInMarshmallow4Warning


class DummyField(FieldABC):
    def _serialize(self, value, attr, obj, **kwargs):
        return str(value)

    def _deserialize(self, value, attr, data, **kwargs):
        return str(value)


class CustomObject:
    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)


class KeyLookupObject:
    def __init__(self, d):
        self._d = d

    def __getitem__(self, item):
        return self._d[item]


class CallableClass:
    def __call__(self, a, b=1):
        pass


def test_constants():
    assert EXCLUDE == "exclude"
    assert INCLUDE == "include"
    assert RAISE == "raise"


def test_missing_singleton():
    assert bool(missing) is False
    assert copy.copy(missing) is missing
    assert copy.deepcopy(missing) is missing
    assert repr(missing) == "<marshmallow.missing>"
    assert isinstance(missing, _Missing)


def test_is_generator():
    def gen_func():
        yield 1

    gen_obj = gen_func()

    assert is_generator(gen_func) is True
    assert is_generator(gen_obj) is True
    assert is_generator([1, 2, 3]) is False
    assert is_generator("string") is False


def test_is_iterable_but_not_string():
    assert is_iterable_but_not_string([1, 2]) is True
    assert is_iterable_but_not_string((1, 2)) is True
    assert is_iterable_but_not_string({1, 2}) is True
    assert is_iterable_but_not_string((x for x in range(2))) is True
    assert is_iterable_but_not_string("string") is False
    assert is_iterable_but_not_string(b"bytes") is False
    assert is_iterable_but_not_string(123) is False


def test_is_collection():
    assert is_collection([1, 2]) is True
    assert is_collection((1, 2)) is True
    assert is_collection({"a": 1}) is False
    assert is_collection("string") is False


def test_is_instance_or_subclass():
    assert is_instance_or_subclass(int, object) is True
    assert is_instance_or_subclass(1, int) is True
    assert is_instance_or_subclass("abc", int) is False
    assert is_instance_or_subclass(str, int) is False


def test_is_keyed_tuple():
    Point = namedtuple("Point", ["x", "y"])
    p = Point(1, 2)
    assert is_keyed_tuple(p) is True
    assert is_keyed_tuple((1, 2)) is False
    assert is_keyed_tuple([1, 2]) is False
    assert is_keyed_tuple({"x": 1, "y": 2}) is False


def test_pprint_ordered_dict(capsys):
    d = OrderedDict([("b", 2), ("a", 1)])
    with pytest.warns(RemovedInMarshmallow4Warning):
        pprint(d)
    captured = capsys.readouterr()
    assert '"b": 2' in captured.out
    assert '"a": 1' in captured.out


def test_pprint_regular_dict(capsys):
    d = {"b": 2, "a": 1}
    with pytest.warns(RemovedInMarshmallow4Warning):
        pprint(d)
    captured = capsys.readouterr()
    assert "{'a': 1, 'b': 2}" in captured.out or "{'b': 2, 'a': 1}" in captured.out


def test_is_aware():
    naive = dt.datetime(2023, 1, 1, 12, 0)
    aware = dt.datetime(2023, 1, 1, 12, 0, tzinfo=dt.timezone.utc)
    assert is_aware(naive) is False
    assert is_aware(aware) is True


def test_rfcformat_and_from_rfc():
    d = dt.datetime(2023, 10, 1, 12, 30, 45, tzinfo=dt.timezone.utc)
    formatted = rfcformat(d)
    assert "Sun, 01 Oct 2023 12:30:45" in formatted
    parsed = from_rfc(formatted)
    assert parsed == d


def test_get_fixed_timezone():
    tz1 = get_fixed_timezone(120)
    assert tz1.tzname(None) == "+0200"
    assert tz1.utcoffset(None) == dt.timedelta(minutes=120)

    tz2 = get_fixed_timezone(-300)
    assert tz2.tzname(None) == "-0500"
    assert tz2.utcoffset(None) == dt.timedelta(minutes=-300)

    tz3 = get_fixed_timezone(dt.timedelta(hours=3))
    assert tz3.tzname(None) == "+0300"


def test_from_iso_datetime():
    dt_z = from_iso_datetime("2023-10-01T12:30:45.123456Z")
    assert dt_z == dt.datetime(2023, 10, 1, 12, 30, 45, 123456, tzinfo=dt.timezone.utc)

    dt_offset = from_iso_datetime("2023-10-01T12:30:45+02:00")
    expected_tz = get_fixed_timezone(120)
    assert dt_offset == dt.datetime(2023, 10, 1, 12, 30, 45, tzinfo=expected_tz)

    dt_neg_offset = from_iso_datetime("2023-10-01T12:30:45-0300")
    expected_neg_tz = get_fixed_timezone(-180)
    assert dt_neg_offset == dt.datetime(2023, 10, 1, 12, 30, 45, tzinfo=expected_neg_tz)

    dt_naive = from_iso_datetime("2023-10-01 12:30:45")
    assert dt_naive == dt.datetime(2023, 10, 1, 12, 30, 45)

    with pytest.raises(ValueError, match="Not a valid ISO8601-formatted datetime string"):
        from_iso_datetime("invalid-datetime")


def test_from_iso_time():
    t1 = from_iso_time("12:30:45.123456")
    assert t1 == dt.time(12, 30, 45, 123456)

    t2 = from_iso_time("12:30")
    assert t2 == dt.time(12, 30)

    with pytest.raises(ValueError, match="Not a valid ISO8601-formatted time string"):
        from_iso_time("invalid-time")


def test_from_iso_date():
    d = from_iso_date("2023-10-01")
    assert d == dt.date(2023, 10, 1)

    with pytest.raises(ValueError, match="Not a valid ISO8601-formatted date string"):
        from_iso_date("invalid-date")


def test_isoformat_and_time_date_helpers():
    now = dt.datetime(2023, 10, 1, 12, 30, 45)
    t = dt.time(12, 30, 45)
    d = dt.date(2023, 10, 1)

    assert isoformat(now) == "2023-10-01T12:30:45"
    assert to_iso_time(t) == "12:30:45"
    assert to_iso_date(d) == "2023-10-01"


def test_ensure_text_type():
    assert ensure_text_type(b"hello") == "hello"
    assert ensure_text_type("hello") == "hello"
    assert ensure_text_type(123) == "123"


def test_pluck():
    dlist = [{"id": 1, "name": "foo"}, {"id": 2, "name": "bar"}]
    assert pluck(dlist, "id") == [1, 2]
    assert pluck(dlist, "name") == ["foo", "bar"]


def test_get_value_dict():
    d = {"a": {"b": 42}, "c": 100}
    assert get_value(d, "c") == 100
    assert get_value(d, "a.b") == 42
    assert get_value(d, "a.x", default=None) is None
    assert get_value(d, "x", default="default") == "default"


def test_get_value_object():
    obj = CustomObject(a=CustomObject(b=42), c=100)
    assert get_value(obj, "c") == 100
    assert get_value(obj, "a.b") == 42
    assert get_value(obj, "x", default=missing) is missing


def test_get_value_fallback_getitem_to_getattr():
    obj = KeyLookupObject({"foo": "bar"})
    obj.attr = "value"

    assert get_value(obj, "foo") == "bar"
    assert get_value(obj, "attr") == "value"


def test_set_value():
    d = {}
    set_value(d, "a", 1)
    assert d == {"a": 1}

    set_value(d, "foo.bar.baz", 42)
    assert d == {"a": 1, "foo": {"bar": {"baz": 42}}}


def test_set_value_conflict_raises_error():
    d = {"foo": "not_a_dict"}
    with pytest.raises(ValueError, match="Cannot set foo.bar in foo due to existing value: not_a_dict"):
        set_value(d, "foo.bar", 42)


def test_callable_or_raise():
    func = lambda x: x
    assert callable_or_raise(func) == func

    with pytest.raises(ValueError, match="Object 123 is not callable."):
        callable_or_raise(123)


def test_get_func_args():
    def sample_func(a, b, c=3):
        pass

    class SampleClass:
        def method(self, x, y):
            pass

    partial_func = functools.partial(sample_func, 1)

    assert get_func_args(sample_func) == ["a", "b", "c"]
    assert get_func_args(SampleClass().method) == ["x", "y"]
    assert get_func_args(SampleClass.method) == ["self", "x", "y"]
    assert get_func_args(partial_func) == ["a", "b", "c"]
    assert get_func_args(CallableClass()) == ["a", "b"]


def test_resolve_field_instance():
    instance = DummyField()

    resolved_cls = resolve_field_instance(DummyField)
    assert isinstance(resolved_cls, DummyField)

    resolved_inst = resolve_field_instance(instance)
    assert resolved_inst is instance

    with pytest.raises(FieldInstanceResolutionError):
        resolve_field_instance(int)

    with pytest.raises(FieldInstanceResolutionError):
        resolve_field_instance(123)
