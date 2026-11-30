import pytest
from marshmallow import decorators


def test_constants():
    assert decorators.PRE_DUMP == "pre_dump"
    assert decorators.POST_DUMP == "post_dump"
    assert decorators.PRE_LOAD == "pre_load"
    assert decorators.POST_LOAD == "post_load"
    assert decorators.VALIDATES == "validates"
    assert decorators.VALIDATES_SCHEMA == "validates_schema"


def test_set_hook_direct():
    def fn(self, data):
        return data

    res = decorators.set_hook(fn, "custom_key", kwarg_key="kwarg_val")
    assert res is fn
    assert hasattr(fn, "__marshmallow_hook__")
    assert fn.__marshmallow_hook__ == {"custom_key": {"kwarg_key": "kwarg_val"}}


def test_set_hook_factory():
    def fn(self, data):
        return data

    decorator = decorators.set_hook(None, "custom_key", kwarg_key="kwarg_val")
    res = decorator(fn)
    assert res is fn
    assert hasattr(fn, "__marshmallow_hook__")
    assert fn.__marshmallow_hook__ == {"custom_key": {"kwarg_key": "kwarg_val"}}


def test_set_hook_multiple_calls_preserves_existing():
    def fn(self, data):
        return data

    decorators.set_hook(fn, "key1", foo="bar")
    decorators.set_hook(fn, "key2", baz="qux")

    assert fn.__marshmallow_hook__ == {
        "key1": {"foo": "bar"},
        "key2": {"baz": "qux"},
    }


def test_validates():
    @decorators.validates("email")
    def validate_email(self, data, **kwargs):
        pass

    assert hasattr(validate_email, "__marshmallow_hook__")
    assert validate_email.__marshmallow_hook__ == {
        decorators.VALIDATES: {"field_name": "email"}
    }


def test_validates_schema_bare():
    @decorators.validates_schema
    def schema_validator(self, data, **kwargs):
        pass

    assert schema_validator.__marshmallow_hook__ == {
        (decorators.VALIDATES_SCHEMA, False): {
            "pass_original": False,
            "skip_on_field_errors": True,
        }
    }


def test_validates_schema_with_parentheses():
    @decorators.validates_schema()
    def schema_validator(self, data, **kwargs):
        pass

    assert schema_validator.__marshmallow_hook__ == {
        (decorators.VALIDATES_SCHEMA, False): {
            "pass_original": False,
            "skip_on_field_errors": True,
        }
    }


def test_validates_schema_custom_params():
    @decorators.validates_schema(
        pass_many=True, pass_original=True, skip_on_field_errors=False
    )
    def schema_validator(self, data, **kwargs):
        pass

    assert schema_validator.__marshmallow_hook__ == {
        (decorators.VALIDATES_SCHEMA, True): {
            "pass_original": True,
            "skip_on_field_errors": False,
        }
    }


def test_pre_dump_bare():
    @decorators.pre_dump
    def fn(self, data, **kwargs):
        pass

    assert fn.__marshmallow_hook__ == {(decorators.PRE_DUMP, False): {}}


def test_pre_dump_with_parentheses():
    @decorators.pre_dump()
    def fn(self, data, **kwargs):
        pass

    assert fn.__marshmallow_hook__ == {(decorators.PRE_DUMP, False): {}}


def test_pre_dump_pass_many():
    @decorators.pre_dump(pass_many=True)
    def fn(self, data, **kwargs):
        pass

    assert fn.__marshmallow_hook__ == {(decorators.PRE_DUMP, True): {}}


def test_post_dump_bare():
    @decorators.post_dump
    def fn(self, data, **kwargs):
        pass

    assert fn.__marshmallow_hook__ == {
        (decorators.POST_DUMP, False): {"pass_original": False}
    }


def test_post_dump_with_parentheses():
    @decorators.post_dump()
    def fn(self, data, **kwargs):
        pass

    assert fn.__marshmallow_hook__ == {
        (decorators.POST_DUMP, False): {"pass_original": False}
    }


def test_post_dump_custom_params():
    @decorators.post_dump(pass_many=True, pass_original=True)
    def fn(self, data, **kwargs):
        pass

    assert fn.__marshmallow_hook__ == {
        (decorators.POST_DUMP, True): {"pass_original": True}
    }


def test_pre_load_bare():
    @decorators.pre_load
    def fn(self, data, **kwargs):
        pass

    assert fn.__marshmallow_hook__ == {(decorators.PRE_LOAD, False): {}}


def test_pre_load_with_parentheses():
    @decorators.pre_load()
    def fn(self, data, **kwargs):
        pass

    assert fn.__marshmallow_hook__ == {(decorators.PRE_LOAD, False): {}}


def test_pre_load_pass_many():
    @decorators.pre_load(pass_many=True)
    def fn(self, data, **kwargs):
        pass

    assert fn.__marshmallow_hook__ == {(decorators.PRE_LOAD, True): {}}


def test_post_load_bare():
    @decorators.post_load
    def fn(self, data, **kwargs):
        pass

    assert fn.__marshmallow_hook__ == {
        (decorators.POST_LOAD, False): {"pass_original": False}
    }


def test_post_load_with_parentheses():
    @decorators.post_load()
    def fn(self, data, **kwargs):
        pass

    assert fn.__marshmallow_hook__ == {
        (decorators.POST_LOAD, False): {"pass_original": False}
    }


def test_post_load_custom_params():
    @decorators.post_load(pass_many=True, pass_original=True)
    def fn(self, data, **kwargs):
        pass

    assert fn.__marshmallow_hook__ == {
        (decorators.POST_LOAD, True): {"pass_original": True}
    }


def test_multiple_decorators_on_same_function():
    @decorators.pre_load
    @decorators.post_dump(pass_many=True)
    @decorators.validates("field")
    def multi_hook(self, data, **kwargs):
        pass

    assert multi_hook.__marshmallow_hook__ == {
        (decorators.PRE_LOAD, False): {},
        (decorators.POST_DUMP, True): {"pass_original": False},
        decorators.VALIDATES: {"field_name": "field"},
    }


def test_set_hook_on_object_without_dict_raises_attribute_error():
    obj = object()
    with pytest.raises(AttributeError):
        decorators.set_hook(obj, "key")
