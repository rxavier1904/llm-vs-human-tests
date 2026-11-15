import copy
import datetime as dt
from collections import OrderedDict
from collections.abc import Mapping
import functools
import pytest

from marshmallow import utils
from marshmallow.base import FieldABC
from marshmallow.exceptions import FieldInstanceResolutionError
from marshmallow.warnings import RemovedInMarshmallow4Warning


class DummyField(FieldABC):
    def _serialize(self, value, attr, obj, **kwargs):
        return value

    def _deserialize(self, value, attr, data, **kwargs):
        return value


class NonField:
    pass


def test_missing_singleton():
    missing = utils.missing
    assert bool(missing) is False
    assert copy.copy(missing) is missing
    assert copy.deepcopy(missing) is missing
    assert repr(missing) == "<marshmallow.missing>"


def test_is_generator():
    def gen_func():
        yield 1

    gen_obj = (x for x in range(5))

    assert utils.is_generator(gen_func) is True
    assert utils.is_generator(gen_obj) is True
    assert utils.is_generator([1, 2, 3]) is False
    assert utils.is_generator("abc") is False


def test_is_iterable_but_not_string():
    def gen_func():
        yield 1

    assert utils.is_iterable_but_not_string([1, 2]) is True
    assert utils.is_iterable_but_not_string((1, 2)) is True
    assert utils.is_iterable_but_not_string({1: 2}) is True
    assert utils.is_iterable_but_not_string(gen_func) is True
    assert utils.is_iterable_but_not_string("string") is False
    assert utils.is_iterable_but_not_string(b"bytes") is False
    assert utils.is_iterable_but_not_string(123) is False


def test_is_collection():
    assert utils.is_collection([1, 2]) is True
    assert utils.is_collection((1, 2)) is True
    assert utils.is_collection({1, 2}) is True
    assert utils.is_collection({"a": 1}) is False
    assert utils.is_collection("string") is False


def test_is_instance_or_subclass():
    class Parent:
        pass

    class Child(Parent):
        pass

    assert utils.is_instance_or_subclass(Child, Parent) is True
    assert utils.is_instance_or_subclass(Child(), Parent) is True
    assert utils.is_instance_or_subclass(Parent, Child) is False
    assert utils.is_instance_or_subclass("not a class", Parent) is False


def test_is_keyed_tuple():
    Point = collections.namedtuple("Point", ["x", "y"])
    p = Point(1, 2)

    assert utils.is_keyed_tuple(p) is True
    assert utils.is_keyed_tuple((1, 2)) is False
    assert utils.is_keyed_tuple([1, 2]) is False


def test_pprint_warning_and_output(capsys):
    with pytest.warns(RemovedInMarshmallow4Warning):
        utils.pprint({"a": 1})

    # Test OrderedDict formatting
    od = OrderedDict([("a", 1), ("b", 2)])
    with pytest.warns(RemovedInMarshmallow4Warning):
        utils.pprint(od)
    captured = capsys.readouterr()
    assert '"a": 1' in captured.out


def test_is_aware():
    naive = dt.datetime.now()
    aware = dt.datetime.now(dt.timezone.utc)
    assert utils.is_aware(naive) is False
    assert utils.is_aware(aware) is True


def test_rfcformat_and_from_rfc():
    d = dt.datetime(2023, 10, 1, 12, 0, 0, tzinfo=dt.timezone.utc)
    rfc_str = utils.rfcformat(d)
    assert isinstance(rfc_str, str)
    parsed = utils.from_rfc(rfc_str)
    assert parsed == d


def test_get_fixed_timezone():
    tz1 = utils.get_fixed_timezone(60)
    assert tz1.tzname(None) == "+0100"
    assert tz1.utcoffset(None) == dt.timedelta(minutes=60)

    tz2 = utils.get_fixed_timezone(-300)
    assert tz2.tzname(None) == "-0500"

    tz3 = utils.get_fixed_timezone(dt.timedelta(hours=2))
    assert tz3.tzname(None) == "+0200"


def test_iso_datetime_parse_and_format():
    now = dt.datetime(2023, 10, 1, 12, 30, 45, 123000, tzinfo=dt.timezone.utc)
    iso_str = utils.isoformat(now)
    assert utils.from_iso_datetime(iso_str) == now

    # Test with zulu timezone
    parsed_z = utils.from_iso_datetime("2023-10-01T12:30:45.123Z")
    assert parsed_z.tzinfo == dt.timezone.utc

    # Test with custom offset
    parsed_offset = utils.from_iso_datetime("2023-10-01T12:30:45+02:00")
    assert parsed_offset.tzinfo.utcoffset(None) == dt.timedelta(hours=2)

    # Test negative offset without colon
    parsed_neg = utils.from_iso_datetime("2023-10-01 12:30:45-0500")
    assert parsed_neg.tzinfo.utcoffset(None) == dt.timedelta(hours=-5)

    with pytest.raises(ValueError, match="Not a valid ISO8601-formatted datetime string"):
        utils.from_iso_datetime("invalid-datetime")


def test_iso_time_parse_and_format():
    t = dt.time(12, 30, 45, 500000)
    formatted = utils.to_iso_time(t)
    parsed = utils.from_iso_time(formatted)
    assert parsed == t

    parsed_short = utils.from_iso_time("12:30")
    assert parsed_short == dt.time(12, 30)

    with pytest.raises(ValueError, match="Not a valid ISO8601-formatted time string"):
        utils.from_iso_time("invalid-time")


def test_iso_date_parse_and_format():
    d = dt.date(2023, 10, 1)
    formatted = utils.to_iso_date(d)
    parsed = utils.from_iso_date(formatted)
    assert parsed == d

    with pytest.raises(ValueError, match="Not a valid ISO8601-formatted date string"):
        utils.from_iso_date("invalid-date")


def test_ensure_text_type():
    assert utils.ensure_text_type("hello") == "hello"
    assert utils.ensure_text_type(b"hello") == "hello"
    assert utils.ensure_text_type(123) == "123"


def test_pluck():
    dlist = [{"id": 1, "name": "foo"}, {"id": 2, "name": "bar"}]
    assert utils.pluck(dlist, "id") == [1, 2]
    assert utils.pluck(dlist, "name") == ["foo", "bar"]


def test_get_value():
    # Dict access
    data = {"a": {"b": 42}, "c": [10, 20]}
    assert utils.get_value(data, "a.b") == 42
    assert utils.get_value(data, "c") == [10, 20]
    assert utils.get_value(data, "nonexistent", default=None) is None

    # Object attribute access
    class Obj:
        def __init__(self):
            self.x = 100
            self.nested = type("SubObj", (), {"y": 200})()

    obj = Obj()
    assert utils.get_value(obj, "x") == 100
    assert utils.get_value(obj, "nested.y") == 200

    # Keyed access fallback to attribute access
    class Hybrid:
        attr = "attribute_value"

        def __getitem__(self, item):
            raise KeyError(item)

    assert utils.get_value(Hybrid(), "attr") == "attribute_value"

    # Integer key access
    assert utils.get_value(["first", "second"], 0) == "first"


def test_set_value():
    d = {}
    utils.set_value(d, "a", 1)
    assert d == {"a": 1}

    utils.set_value(d, "b.c.d", 2)
    assert d == {"a": 1, "b": {"c": {"d": 2}}}

    # Conflict exception
    with pytest.raises(ValueError, match="Cannot set b.c.d in b due to existing value"):
        utils.set_value({"b": 123}, "b.c.d", 2)


def test_callable_or_raise():
    func = lambda x: x
    assert utils.callable_or_raise(func) == func

    with pytest.raises(ValueError, match="Object 123 is not callable."):
        utils.callable_or_raise(123)


def test_get_func_args():
    def simple_func(a, b, c=1):
        pass

    assert utils.get_func_args(simple_func) == ["a", "b", "c"]

    partial_func = functools.partial(simple_func, 10)
    assert utils.get_func_args(partial_func) == ["a", "b", "c"]

    class CallableClass:
        def __call__(self, x, y):
            pass

    assert utils.get_func_args(CallableClass()) == ["x", "y"]


def test_resolve_field_instance():
    # Valid class
    res1 = utils.resolve_field_instance(DummyField)
    assert isinstance(res1, DummyField)

    # Valid instance
    inst = DummyField()
    res2 = utils.resolve_field_instance(inst)
    assert res2 is inst

    # Invalid class
    with pytest.raises(FieldInstanceResolutionError):
        utils.resolve_field_instance(NonField)

    # Invalid instance
    with pytest.raises(FieldInstanceResolutionError):
        utils.resolve_field_instance(NonField())
