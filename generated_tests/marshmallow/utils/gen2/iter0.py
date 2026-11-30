import collections
import copy
import datetime as dt
import functools
from collections.abc import Mapping
from typing import NamedTuple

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
    resolve_field_instance,
    rfcformat,
    set_value,
    to_iso_date,
    to_iso_time,
)
from marshmallow.warnings import RemovedInMarshmallow4Warning


class DummyField(FieldABC):
    def _serialize(self, value, attr, obj, **kwargs):
        return value

    def _deserialize(self, value, attr, data, **kwargs):
        return value


class NonField:
    pass


def test_constants():
    assert EXCLUDE == "exclude"
    assert INCLUDE == "include"
    assert RAISE == "raise"


class TestMissing:
    def test_missing_singleton_behavior(self):
        assert bool(missing) is False
        assert repr(missing) == "<marshmallow.missing>"
        assert isinstance(missing, _Missing)

    def test_missing_copy(self):
        assert copy.copy(missing) is missing
        assert copy.deepcopy(missing) is missing


class TestTypeChecks:
    def test_is_generator(self):
        def gen_func():
            yield 1

        gen_obj = gen_func()

        def regular_func():
            return 1

        assert is_generator(gen_func) is True
        assert is_generator(gen_obj) is True
        assert is_generator(regular_func) is False
        assert is_generator([1, 2, 3]) is False

    def test_is_iterable_but_not_string(self):
        assert is_iterable_but_not_string([1, 2]) is True
        assert is_iterable_but_not_string((1, 2)) is True
        assert is_iterable_but_not_string({"a": 1}) is True
        assert is_iterable_but_not_string((x for x in range(2))) is True
        assert is_iterable_but_not_string("string") is False
        assert is_iterable_but_not_string(b"bytes") is False
        assert is_iterable_but_not_string(123) is False

    def test_is_collection(self):
        assert is_collection([1, 2]) is True
        assert is_collection((1, 2)) is True
        assert is_collection({1, 2}) is True
        assert is_collection({"a": 1}) is False
        assert is_collection("string") is False
        assert is_collection(123) is False

    def test_is_instance_or_subclass(self):
        class Parent:
            pass

        class Child(Parent):
            pass

        child_inst = Child()

        assert is_instance_or_subclass(Child, Parent) is True
        assert is_instance_or_subclass(child_inst, Parent) is True
        assert is_instance_or_subclass(Parent, Child) is False
        assert is_instance_or_subclass("str", Parent) is False

    def test_is_keyed_tuple(self):
        Point = NamedTuple("Point", [("x", int), ("y", int)])
        p = Point(1, 2)
        regular_tuple = (1, 2)

        assert is_keyed_tuple(p) is True
        assert is_keyed_tuple(regular_tuple) is False
        assert is_keyed_tuple([1, 2]) is False


def test_pprint_warning_and_output(capsys):
    ordered_dict = collections.OrderedDict([("b", 2), ("a", 1)])
    normal_dict = {"a": 1, "b": 2}

    with pytest.warns(RemovedInMarshmallow4Warning):
        pprint(ordered_dict)
    captured = capsys.readouterr()
    assert '"b": 2' in captured.out

    with pytest.warns(RemovedInMarshmallow4Warning):
        pprint(normal_dict)
    captured = capsys.readouterr()
    assert "'a': 1" in captured.out


class TestDateTimeUtils:
    def test_is_aware(self):
        naive = dt.datetime.now()
        aware = dt.datetime.now(dt.timezone.utc)
        assert is_aware(naive) is False
        assert is_aware(aware) is True

    def test_rfc_formatting_and_parsing(self):
        d = dt.datetime(2023, 10, 25, 14, 30, 0, tzinfo=dt.timezone.utc)
        formatted = rfcformat(d)
        parsed = from_rfc(formatted)
        assert parsed == d

    @pytest.mark.parametrize(
        "offset, expected_name, expected_minutes",
        [
            (120, "+0200", 120),
            (-300, "-0500", -300),
            (dt.timedelta(hours=5, minutes=30), "+0530", 330),
            (dt.timedelta(hours=-3), "-0300", -180),
        ],
    )
    def test_get_fixed_timezone(self, offset, expected_name, expected_minutes):
        tz = get_fixed_timezone(offset)
        assert tz.tzname(None) == expected_name
        assert tz.utcoffset(None) == dt.timedelta(minutes=expected_minutes)

    def test_from_iso_datetime(self):
        parsed = from_iso_datetime("2023-10-25T14:30:05.123456Z")
        assert parsed.year == 2023
        assert parsed.month == 10
        assert parsed.day == 25
        assert parsed.hour == 14
        assert parsed.minute == 30
        assert parsed.second == 5
        assert parsed.microsecond == 123456
        assert parsed.tzinfo == dt.timezone.utc

        parsed_offset = from_iso_datetime("2023-10-25 14:30:05+02:00")
        assert parsed_offset.tzinfo.utcoffset(None) == dt.timedelta(hours=2)

        parsed_negative_offset = from_iso_datetime("2023-10-25T14:30:05-0500")
        assert parsed_negative_offset.tzinfo.utcoffset(None) == dt.timedelta(hours=-5)

        with pytest.raises(ValueError, match="Not a valid ISO8601-formatted datetime"):
            from_iso_datetime("invalid-datetime")

    def test_from_iso_time(self):
        parsed = from_iso_time("14:30:05.500")
        assert parsed == dt.time(14, 30, 5, 500000)

        parsed_short = from_iso_time("14:30")
        assert parsed_short == dt.time(14, 30)

        with pytest.raises(ValueError, match="Not a valid ISO8601-formatted time"):
            from_iso_time("invalid-time")

    def test_from_iso_date(self):
        parsed = from_iso_date("2023-10-25")
        assert parsed == dt.date(2023, 10, 25)

        with pytest.raises(ValueError, match="Not a valid ISO8601-formatted date"):
            from_iso_date("2023/10/25")

    def test_isoformat_conversions(self):
        d = dt.datetime(2023, 10, 25, 14, 30, 0)
        t = dt.time(14, 30, 0)
        date = dt.date(2023, 10, 25)

        assert isoformat(d) == "2023-10-25T14:30:00"
        assert to_iso_time(t) == "14:30:00"
        assert to_iso_date(date) == "2023-10-25"


class TestTextAndDictUtils:
    def test_ensure_text_type(self):
        assert ensure_text_type(b"hello") == "hello"
        assert ensure_text_type("hello") == "hello"
        assert ensure_text_type(123) == "123"

    def test_pluck(self):
        dlist = [{"id": 1, "name": "foo"}, {"id": 2, "name": "bar"}]
        assert pluck(dlist, "id") == [1, 2]
        assert pluck(dlist, "name") == ["foo", "bar"]
        with pytest.raises(KeyError):
            pluck(dlist, "invalid")


class TestGetValue:
    class SubObj:
        def __init__(self, val):
            self.val = val

    class TargetObj:
        def __init__(self):
            self.attr = "attr_value"
            self.nested = TestGetValue.SubObj("nested_value")

        def __getitem__(self, item):
            if item == "item":
                return "item_value"
            raise KeyError(item)

    def test_get_value_dict(self):
        d = {"a": 1, "b": {"c": 2}}
        assert get_value(d, "a") == 1
        assert get_value(d, "b.c") == 2
        assert get_value(d, "nonexistent", default=None) is None
        assert get_value(d, "b.nonexistent", default=missing) is missing

    def test_get_value_object(self):
        obj = self.TargetObj()
        assert get_value(obj, "attr") == "attr_value"
        assert get_value(obj, "item") == "item_value"
        assert get_value(obj, "nested.val") == "nested_value"

    def test_get_value_index(self):
        lst = ["a", "b", "c"]
        assert get_value(lst, 0) == "a"
        assert get_value(lst, 5, default="default") == "default"


class TestSetValue:
    def test_set_value_simple(self):
        d = {}
        set_value(d, "foo", 42)
        assert d == {"foo": 42}

    def test_set_value_nested(self):
        d = {}
        set_value(d, "foo.bar.baz", 100)
        assert d == {"foo": {"bar": {"baz": 100}}}

    def test_set_value_conflict_raises_error(self):
        d = {"foo": 42}
        with pytest.raises(ValueError, match="Cannot set bar in foo"):
            set_value(d, "foo.bar", 100)


def test_callable_or_raise():
    func = lambda x: x
    assert callable_or_raise(func) is func

    with pytest.raises(ValueError, match="Object 'not_callable' is not callable."):
        callable_or_raise("not_callable")


class TestGetFuncArgs:
    def test_function_args(self):
        def fn(a, b, c=1):
            pass

        assert get_func_args(fn) == ["a", "b", "c"]

    def test_partial_function_args(self):
        def fn(a, b, c=1):
            pass

        p = functools.partial(fn, a=10)
        assert get_func_args(p) == ["a", "b", "c"]

    def test_callable_class_args(self):
        class CallableClass:
            def __call__(self, x, y=2):
                pass

        obj = CallableClass()
        assert get_func_args(obj) == ["x", "y"]


class TestResolveFieldInstance:
    def test_resolve_field_instance_success(self):
        inst = DummyField()
        assert resolve_field_instance(DummyField) != inst
        assert isinstance(resolve_field_instance(DummyField), DummyField)
        assert resolve_field_instance(inst) is inst

    def test_resolve_field_instance_failure(self):
        with pytest.raises(FieldInstanceResolutionError):
            resolve_field_instance(NonField)

        with pytest.raises(FieldInstanceResolutionError):
            resolve_field_instance(NonField())
