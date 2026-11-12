# -*- coding: utf-8 -*-

import pytest
import boltons.formatutils as fu
from boltons.formatutils import (
    DeferredValue,
    get_format_args,
    tokenize_format_str,
    construct_format_field_str,
    infer_positional_format_args,
    split_format_str,
    BaseFormatField,
)


# ==========================================
# Tests for construct_format_field_str
# ==========================================

def test_construct_format_field_str_none_fname():
    assert construct_format_field_str(None, "spec", "r") == ""


@pytest.mark.parametrize(
    "fname, fspec, conv, expected",
    [
        ("name", "", None, "{name}"),
        ("name", "10s", None, "{name:10s}"),
        ("name", "", "r", "{name!r}"),
        ("name", "10s", "r", "{name!r:10s}"),
        ("0", "d", "s", "{0!s:d}"),
    ],
)
def test_construct_format_field_str(fname, fspec, conv, expected):
    assert construct_format_field_str(fname, fspec, conv) == expected


# ==========================================
# Tests for split_format_str
# ==========================================

def test_split_format_str():
    fstr = "Hello {name}, your score is {score:02d}!"
    result = split_format_str(fstr)
    expected = [
        ("Hello ", "{name}"),
        (", your score is ", "{score:02d}"),
        ("!", None),
    ]
    assert result == expected


def test_split_format_str_no_fields():
    assert split_format_str("Just text") == [("Just text", None)]


# ==========================================
# Tests for infer_positional_format_args
# ==========================================

@pytest.mark.parametrize(
    "fstr, expected",
    [
        ("{}", "{0}"),
        ("{} and {}", "{0} and {1}"),
        ("{:d} {!r}", "{0:d} {1!r}"),
        ("{.attr} {[0]}", "{0.attr} {1[0]}"),
        ("{{}} {}", "{{}} {0}"),
        ("Escaped {{ inside }} {}", "Escaped {{ inside }} {0}"),
        ("{0} and {}", "{0} and {0}"),  # Explicit mixed with anon increments anon counter
    ],
)
def test_infer_positional_format_args(fstr, expected):
    assert infer_positional_format_args(fstr) == expected


# ==========================================
# Tests for get_format_args
# ==========================================

def test_get_format_args_basic():
    fstr = "{noun} is {1:d} years old{punct}"
    fargs, fkwargs = get_format_args(fstr)
    assert fargs == [(1, int)]
    assert fkwargs == [("noun", str), ("punct", str)]


def test_get_format_args_types():
    fstr = "{0:b} {1:f} {2:s} {3:x}"
    fargs, fkwargs = get_format_args(fstr)
    assert fargs == [(0, int), (1, float), (2, str), (3, int)]
    assert fkwargs == []


def test_get_format_args_deduplication():
    fstr = "{name} {name} {0:d} {0:d}"
    fargs, fkwargs = get_format_args(fstr)
    assert fargs == [(0, int)]
    assert fkwargs == [("name", str)]


def test_get_format_args_nested_spec():
    fstr = "{0:{width}d}"
    fargs, fkwargs = get_format_args(fstr)
    assert fargs == [(0, int)]
    assert fkwargs == [("width", str)]


def test_get_format_args_compound_arg_raises():
    with pytest.raises(ValueError, match="encountered compound format arg"):
        get_format_args("{user.name}")

    with pytest.raises(ValueError, match="encountered compound format arg"):
        get_format_args("{user[0]}")


def test_get_format_args_anonymous_arg_raises():
    with pytest.raises(ValueError, match="encountered anonymous positional argument"):
        get_format_args("{}")


# ==========================================
# Tests for tokenize_format_str
# ==========================================

def test_tokenize_format_str_resolve_pos():
    tokens = tokenize_format_str("Hello {} {name:d}!")
    assert len(tokens) == 5
    assert tokens[0] == "Hello "
    assert isinstance(tokens[1], BaseFormatField)
    assert tokens[1].fname == "0"
    assert tokens[2] == " "
    assert isinstance(tokens[3], BaseFormatField)
    assert tokens[3].fname == "name"
    assert tokens[3].fspec == "d"
    assert tokens[4] == "!"


def test_tokenize_format_str_no_resolve_pos():
    tokens = tokenize_format_str("Hello {}", resolve_pos=False)
    assert len(tokens) == 2
    assert tokens[0] == "Hello "
    assert isinstance(tokens[1], BaseFormatField)
    assert tokens[1].fname == ""


# ==========================================
# Tests for BaseFormatField
# ==========================================

def test_base_format_field_init():
    field = BaseFormatField("user.name", "10s", "r")
    assert field.fname == "user.name"
    assert field.base_name == "user"
    assert field.subpath == ["name"]
    assert field.fspec == "10s"
    assert field.conv == "r"
    assert field.type_char == "s"
    assert field.type_func is str
    assert field.is_positional is False
    assert field.fstr == "{user.name!r:10s}"
    assert str(field) == "{user.name!r:10s}"


def test_base_format_field_positional():
    field_num = BaseFormatField("0", "d")
    assert field_num.is_positional is True
    assert field_num.type_func is int

    field_empty = BaseFormatField("")
    assert field_empty.is_positional is True


def test_base_format_field_subfields():
    field = BaseFormatField("val", "{width}.{precision}f")
    assert "width" in field.subfields
    assert "precision" in field.subfields


def test_base_format_field_repr():
    field1 = BaseFormatField("name")
    assert repr(field1) == "BaseFormatField('name')"

    field2 = BaseFormatField("name", "10s")
    assert repr(field2) == "BaseFormatField('name', '10s')"

    field3 = BaseFormatField("name", "10s", "r")
    assert repr(field3) == "BaseFormatField('name', '10s', 'r')"


# ==========================================
# Tests for DeferredValue
# ==========================================

def test_deferred_value_caching():
    calls = []

    def compute():
        calls.append(1)
        return len(calls)

    dv = DeferredValue(compute, cache_value=True)
    assert len(calls) == 0

    assert dv.get_value() == 1
    assert len(calls) == 1

    # Second call should return cached value
    assert dv.get_value() == 1
    assert len(calls) == 1


def test_deferred_value_uncached():
    calls = []

    def compute():
        calls.append(1)
        return len(calls)

    dv = DeferredValue(compute)
    dv.cache_value = False  # Explicitly disable caching

    assert dv.get_value() == 1
    assert dv.get_value() == 2
    assert len(calls) == 2


def test_deferred_value_magic_methods():
    dv_int = DeferredValue(lambda: 42)
    assert int(dv_int) == 42
    assert float(dv_int) == 42.0
    assert str(dv_int) == "42"
    assert repr(dv_int) == "42"

    # Test __unicode__ method specifically
    if hasattr(dv_int, "__unicode__"):
        assert dv_int.__unicode__() == "42"


def test_deferred_value_formatting():
    dv = DeferredValue(lambda: 3.14159)
    assert "Value: {:.2f}".format(dv) == "Value: 3.14"
    assert "Value: {:10s}".format(DeferredValue(lambda: "hi")) == "Value: hi        "


def test_deferred_value_format_fallback():
    class CustomObj:
        def __str__(self):
            return "custom"

    dv = DeferredValue(lambda: CustomObj())
    # CustomObj does not support 'd' formatting directly, triggering fallback in __format__
    formatted = "{:s}".format(dv)
    assert formatted == "custom"
