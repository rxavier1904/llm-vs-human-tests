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


# --- Tests for construct_format_field_str ---


def test_construct_format_field_str_none():
    assert construct_format_field_str(None, "d", "r") == ""
    assert construct_format_field_str(None, None, None) == ""


def test_construct_format_field_str_basic():
    assert construct_format_field_str("fname", "", None) == "{fname}"
    assert construct_format_field_str("fname", "d", None) == "{fname:d}"
    assert construct_format_field_str("fname", "", "r") == "{fname!r}"
    assert construct_format_field_str("fname", "10s", "s") == "{fname!s:10s}"


# --- Tests for split_format_str ---


def test_split_format_str_literal_only():
    assert split_format_str("just a string") == [("just a string", None)]


def test_split_format_str_fields():
    result = split_format_str("Hello {name}, score: {score:d}!")
    expected = [
        ("Hello ", "{name}"),
        (", score: ", "{score:d}"),
        ("!", None),
    ]
    assert result == expected


def test_split_format_str_empty():
    assert split_format_str("") == []


# --- Tests for infer_positional_format_args ---


def test_infer_positional_format_args_anonymous():
    assert infer_positional_format_args("{} {}") == "{0} {1}"
    assert infer_positional_format_args("{:d} {:f}") == "{0:d} {1:f}"
    assert infer_positional_format_args("{!r} {!s}") == "{0!r} {1!s}"
    assert infer_positional_format_args("{.name} {[0]}") == "{0.name} {1[0]}"


def test_infer_positional_format_args_escaped_braces():
    assert infer_positional_format_args("{{}} {}") == "{{}} {0}"
    assert infer_positional_format_args("{} {{}} {}") == "{0} {{}} {1}"


def test_infer_positional_format_args_explicit_and_mixed():
    assert infer_positional_format_args("{name} {}") == "{name} {0}"
    assert infer_positional_format_args("no args") == "no args"


# --- Tests for get_format_args ---


def test_get_format_args_positional_and_kwargs():
    fstr = "{0} is {1:d} years old and likes {favorite}"
    fargs, fkwargs = get_format_args(fstr)
    assert fargs == [(0, str), (1, int)]
    assert fkwargs == [("favorite", str)]


def test_get_format_args_type_mapping():
    fstr = "{0:d} {1:f} {2:s} {3:x} {4:%}"
    fargs, fkwargs = get_format_args(fstr)
    assert fargs == [(0, int), (1, float), (2, str), (3, int), (4, float)]


def test_get_format_args_deduplication():
    fstr = "{0} {0:d} {name} {name:s}"
    fargs, fkwargs = get_format_args(fstr)
    assert fargs == [(0, str)]
    assert fkwargs == [("name", str)]


def test_get_format_args_subfields():
    fstr = "{0:{width}.{prec}f}"
    fargs, fkwargs = get_format_args(fstr)
    assert (0, float) in fargs
    assert ("width", str) in fkwargs
    assert ("prec", str) in fkwargs


def test_get_format_args_raises_on_compound():
    with pytest.raises(ValueError, match="encountered compound format arg"):
        get_format_args("{user.name}")

    with pytest.raises(ValueError, match="encountered compound format arg"):
        get_format_args("{items[0]}")


def test_get_format_args_raises_on_anonymous():
    with pytest.raises(ValueError, match="encountered anonymous positional argument"):
        get_format_args("{}")

    with pytest.raises(ValueError, match="encountered anonymous positional argument"):
        get_format_args("{:d}")


# --- Tests for tokenize_format_str ---


def test_tokenize_format_str_resolve_pos_true():
    tokens = tokenize_format_str("Hello {}!")
    assert len(tokens) == 3
    assert tokens[0] == "Hello "
    assert isinstance(tokens[1], BaseFormatField)
    assert tokens[1].fname == "0"
    assert tokens[2] == "!"


def test_tokenize_format_str_resolve_pos_false():
    tokens = tokenize_format_str("Hello {}!", resolve_pos=False)
    assert len(tokens) == 3
    assert tokens[0] == "Hello "
    assert isinstance(tokens[1], BaseFormatField)
    assert tokens[1].fname == ""
    assert tokens[2] == "!"


def test_tokenize_format_str_mixed():
    tokens = tokenize_format_str("{name}: {0:d}")
    assert len(tokens) == 3
    assert isinstance(tokens[0], BaseFormatField)
    assert tokens[0].fname == "name"
    assert tokens[1] == ": "
    assert isinstance(tokens[2], BaseFormatField)
    assert tokens[2].fname == "0"


# --- Tests for BaseFormatField ---


def test_base_format_field_init_and_properties():
    field = BaseFormatField("user.name", "10s", "r")
    assert field.fname == "user.name"
    assert field.base_name == "user"
    assert field.subpath == ["name"]
    assert not field.is_positional
    assert field.fspec == "10s"
    assert field.conv == "r"
    assert field.type_char == "s"
    assert field.type_func is str
    assert field.fstr == "{user.name!r:10s}"
    assert str(field) == "{user.name!r:10s}"


def test_base_format_field_positional():
    field = BaseFormatField("0[1]", "d")
    assert field.is_positional
    assert field.base_name == "0"
    assert field.subpath == ["1]"]
    assert field.type_func is int


def test_base_format_field_repr():
    field1 = BaseFormatField("name")
    assert repr(field1) == "BaseFormatField('name')"

    field2 = BaseFormatField("name", "10s")
    assert repr(field2) == "BaseFormatField('name', '10s')"

    field3 = BaseFormatField("name", "10s", "r")
    assert repr(field3) == "BaseFormatField('name', '10s', 'r')"


def test_base_format_field_subfields():
    field = BaseFormatField("val", ">" + "{width}")
    assert "width" in field.subfields


# --- Tests for DeferredValue ---


def test_deferred_value_lazy_evaluation():
    calls = []

    def compute():
        calls.append(1)
        return 42

    dv = DeferredValue(compute)
    assert len(calls) == 0

    assert dv.get_value() == 42
    assert len(calls) == 1

    # Second access uses cached value
    assert dv.get_value() == 42
    assert len(calls) == 1


def test_deferred_value_cache_disabled():
    calls = []

    def compute():
        calls.append(1)
        return len(calls)

    dv = DeferredValue(compute)
    dv.cache_value = False

    assert dv.get_value() == 1
    assert dv.get_value() == 2
    assert len(calls) == 2


def test_deferred_value_conversions():
    dv = DeferredValue(lambda: "123.45")

    assert int(DeferredValue(lambda: 10)) == 10
    assert float(dv) == 123.45
    assert str(dv) == "123.45"
    assert dv.__unicode__() == "123.45"
    assert repr(dv) == repr("123.45")


def test_deferred_value_formatting():
    dv_int = DeferredValue(lambda: 42)
    dv_float = DeferredValue(lambda: 3.14159)

    assert "Value: {}".format(dv_int) == "Value: 42"
    assert "Value: {:05d}".format(dv_int) == "Value: 00042"
    assert "Value: {:.2f}".format(dv_float) == "Value: 3.14"


def test_deferred_value_formatting_fallback():
    class CustomObj(object):
        def __str__(self):
            return "custom"

    dv = DeferredValue(lambda: CustomObj())
    # CustomObj does not support 'd' formatting spec, triggers exception fallback
    assert "{:s}".format(dv) == "custom"
