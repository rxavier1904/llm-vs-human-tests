# -*- coding: utf-8 -*-

import pytest
from boltons.formatutils import (
    BaseFormatField,
    DeferredValue,
    construct_format_field_str,
    get_format_args,
    infer_positional_format_args,
    split_format_str,
    tokenize_format_str,
)


# ==============================================================================
# Tests for construct_format_field_str
# ==============================================================================

def test_construct_format_field_str_none_fname():
    assert construct_format_field_str(None, "s", "r") == ""


@pytest.mark.parametrize(
    "fname, fspec, conv, expected",
    [
        ("name", None, None, "{name}"),
        ("name", "10s", None, "{name:10s}"),
        ("name", None, "r", "{name!r}"),
        ("name", "10s", "r", "{name!r:10s}"),
        ("0", "d", "s", "{0!s:d}"),
        ("", "", None, "{}"),
    ],
)
def test_construct_format_field_str_variants(fname, fspec, conv, expected):
    assert construct_format_field_str(fname, fspec, conv) == expected


# ==============================================================================
# Tests for split_format_str
# ==============================================================================

def test_split_format_str_literal_only():
    assert split_format_str("hello world") == [("hello world", None)]


def test_split_format_str_basic():
    result = split_format_str("Hello {name}, welcome to {place}!")
    expected = [
        ("Hello ", "{name}"),
        (", welcome to ", "{place}"),
        ("!", None),
    ]
    assert result == expected


def test_split_format_str_with_spec_and_conv():
    result = split_format_str("Value: {val!r:10s}")
    assert result == [("Value: ", "{val!r:10s}")]


# ==============================================================================
# Tests for infer_positional_format_args
# ==============================================================================

@pytest.mark.parametrize(
    "input_str, expected",
    [
        ("{}", "{0}"),
        ("{} and {}", "{0} and {1}"),
        ("{:d} and {!r}", "{0:d} and {1!r}"),
        ("{{}} {}", "{{}} {0}"),
        ("}} {} {{", "}} {0} {{"),
        ("{name} and {}", "{name} and {0}"),
        ("no fields here", "no fields here"),
        ("{.[0]}", "{0.[0]}"),
    ],
)
def test_infer_positional_format_args(input_str, expected):
    assert infer_positional_format_args(input_str) == expected


# ==============================================================================
# Tests for get_format_args
# ==============================================================================

def test_get_format_args_basic():
    fargs, fkwargs = get_format_args("{noun} is {1:d} years old{punct}")
    assert fargs == [(1, int)]
    assert fkwargs == [("noun", str), ("punct", str)]


def test_get_format_args_types():
    fstr = "{a:s} {b:d} {c:f} {d:x} {e:%}"
    fargs, fkwargs = get_format_args(fstr)
    expected_kwargs = [
        ("a", str),
        ("b", int),
        ("c", float),
        ("d", int),
        ("e", float),
    ]
    assert fkwargs == expected_kwargs
    assert fargs == []


def test_get_format_args_deduplication():
    fstr = "{0:d} {0:d} {name:s} {name:s}"
    fargs, fkwargs = get_format_args(fstr)
    assert fargs == [(0, int)]
    assert fkwargs == [("name", str)]


def test_get_format_args_subfields_in_fspec():
    fstr = "{0:{width}.{prec}f}"
    fargs, fkwargs = get_format_args(fstr)
    assert fargs == [(0, float)]
    assert ("width", str) in fkwargs
    assert ("prec", str) in fkwargs


def test_get_format_args_compound_arg_raises():
    with pytest.raises(ValueError, match="encountered compound format arg"):
        get_format_args("{user.name}")

    with pytest.raises(ValueError, match="encountered compound format arg"):
        get_format_args("{items[0]}")


def test_get_format_args_anonymous_arg_raises():
    with pytest.raises(ValueError, match="encountered anonymous positional argument"):
        get_format_args("{}")


# ==============================================================================
# Tests for tokenize_format_str
# ==============================================================================

def test_tokenize_format_str_resolve_pos_true():
    tokens = tokenize_format_str("Hello {}!")
    assert len(tokens) == 3
    assert tokens[0] == "Hello "
    assert isinstance(tokens[1], BaseFormatField)
    assert tokens[1].fname == "0"
    assert tokens[2] == "!"


def test_tokenize_format_str_resolve_pos_false():
    tokens = tokenize_format_str("Hello {name}!", resolve_pos=False)
    assert len(tokens) == 3
    assert tokens[0] == "Hello "
    assert isinstance(tokens[1], BaseFormatField)
    assert tokens[1].fname == "name"
    assert tokens[2] == "!"


def test_tokenize_format_str_literals_only():
    tokens = tokenize_format_str("Just plain text")
    assert tokens == ["Just plain text"]


# ==============================================================================
# Tests for BaseFormatField
# ==============================================================================

def test_base_format_field_init_and_properties():
    field = BaseFormatField("user.name", "10s", "r")
    assert field.fname == "user.name"
    assert field.base_name == "user"
    assert field.subpath == ["name"]
    assert not field.is_positional
    assert field.fspec == "10s"
    assert field.type_char == "s"
    assert field.type_func is str
    assert field.conv == "r"
    assert field.fstr == "{user.name!r:10s}"
    assert str(field) == "{user.name!r:10s}"


def test_base_format_field_positional():
    field = BaseFormatField("0", "d")
    assert field.is_positional
    assert field.base_name == "0"
    assert field.type_func is int


@pytest.mark.parametrize(
    "field_args, expected_repr",
    [
        (("name",), "BaseFormatField('name')"),
        (("name", "10s"), "BaseFormatField('name', '10s')"),
        (("name", "10s", "r"), "BaseFormatField('name', '10s', 'r')"),
        (("name", "", "r"), "BaseFormatField('name', '', 'r')"),
    ],
)
def test_base_format_field_repr(field_args, expected_repr):
    field = BaseFormatField(*field_args)
    assert repr(field) == expected_repr


def test_base_format_field_subfields():
    field = BaseFormatField("val", "{width}.{prec}f")
    assert field.subfields == ["width", "prec"]


# ==============================================================================
# Tests for DeferredValue
# ==============================================================================

def test_deferred_value_caching():
    calls = []

    def compute():
        calls.append(1)
        return len(calls)

    dv = DeferredValue(compute, cache_value=True)
    assert dv.get_value() == 1
    assert dv.get_value() == 1
    assert len(calls) == 1


def test_deferred_value_no_caching():
    calls = []

    def compute():
        calls.append(1)
        return len(calls)

    dv = DeferredValue(compute, cache_value=False)
    # The current implementation of DeferredValue sets self.cache_value = True
    # in __init__ regardless of the argument, but setting it explicitly:
    dv.cache_value = False
    assert dv.get_value() == 1
    assert dv.get_value() == 2
    assert len(calls) == 2


def test_deferred_value_type_conversions():
    dv_int = DeferredValue(lambda: 42)
    assert int(dv_int) == 42
    assert float(dv_int) == 42.0

    dv_str = DeferredValue(lambda: "hello")
    assert str(dv_str) == "hello"
    assert repr(dv_str) == "'hello'"


def test_deferred_value_unicode_compat():
    dv = DeferredValue(lambda: "text")
    assert dv.__unicode__() == "text"


def test_deferred_value_formatting_success():
    dv = DeferredValue(lambda: 123)
    assert "{:05d}".format(dv) == "00123"
    assert "{:f}".format(DeferredValue(lambda: 3.14)) == "3.140000"


def test_deferred_value_formatting_fallback():
    class CustomObject(object):
        def __str__(self):
            return "42"

    dv = DeferredValue(lambda: CustomObject())
    # CustomObject doesn't implement d-formatting directly, fallback converts to type_conv (int for 'd')
    assert "{:04d}".format(dv) == "0042"
