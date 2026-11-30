import pytest

from marshmallow.decorators import (
    POST_DUMP,
    POST_LOAD,
    PRE_DUMP,
    PRE_LOAD,
    VALIDATES,
    VALIDATES_SCHEMA,
    post_dump,
    post_load,
    pre_dump,
    pre_load,
    set_hook,
    validates,
    validates_schema,
)


def test_constants():
    assert PRE_DUMP == "pre_dump"
    assert POST_DUMP == "post_dump"
    assert PRE_LOAD == "pre_load"
    assert POST_LOAD == "post_load"
    assert VALIDATES == "validates"
    assert VALIDATES_SCHEMA == "validates_schema"


class TestValidatesDecorator:
    def test_validates_field(self):
        @validates("email")
        def validate_email(self, value, **kwargs):
            pass

        assert hasattr(validate_email, "__marshmallow_hook__")
        assert VALIDATES in validate_email.__marshmallow_hook__
        assert validate_email.__marshmallow_hook__[VALIDATES] == {
            "field_name": "email"
        }

    def test_validates_returns_original_function(self):
        def my_fn(self, value):
            pass

        decorated = validates("foo")(my_fn)
        assert decorated is my_fn


class TestValidatesSchemaDecorator:
    def test_validates_schema_default(self):
        @validates_schema
        def schema_validator(self, data, **kwargs):
            pass

        key = (VALIDATES_SCHEMA, False)
        assert hasattr(schema_validator, "__marshmallow_hook__")
        assert key in schema_validator.__marshmallow_hook__
        assert schema_validator.__marshmallow_hook__[key] == {
            "pass_original": False,
            "skip_on_field_errors": True,
        }

    def test_validates_schema_with_args(self):
        @validates_schema(
            pass_many=True, pass_original=True, skip_on_field_errors=False
        )
        def schema_validator(self, data, **kwargs):
            pass

        key = (VALIDATES_SCHEMA, True)
        assert hasattr(schema_validator, "__marshmallow_hook__")
        assert key in schema_validator.__marshmallow_hook__
        assert schema_validator.__marshmallow_hook__[key] == {
            "pass_original": True,
            "skip_on_field_errors": False,
        }

    def test_validates_schema_called_with_empty_parentheses(self):
        @validates_schema()
        def schema_validator(self, data, **kwargs):
            pass

        key = (VALIDATES_SCHEMA, False)
        assert hasattr(schema_validator, "__marshmallow_hook__")
        assert key in schema_validator.__marshmallow_hook__
        assert schema_validator.__marshmallow_hook__[key] == {
            "pass_original": False,
            "skip_on_field_errors": True,
        }


class TestPreDumpDecorator:
    def test_pre_dump_default(self):
        @pre_dump
        def fn(self, data, **kwargs):
            pass

        key = (PRE_DUMP, False)
        assert hasattr(fn, "__marshmallow_hook__")
        assert key in fn.__marshmallow_hook__
        assert fn.__marshmallow_hook__[key] == {}

    def test_pre_dump_pass_many(self):
        @pre_dump(pass_many=True)
        def fn(self, data, **kwargs):
            pass

        key = (PRE_DUMP, True)
        assert hasattr(fn, "__marshmallow_hook__")
        assert key in fn.__marshmallow_hook__
        assert fn.__marshmallow_hook__[key] == {}


class TestPostDumpDecorator:
    def test_post_dump_default(self):
        @post_dump
        def fn(self, data, **kwargs):
            pass

        key = (POST_DUMP, False)
        assert hasattr(fn, "__marshmallow_hook__")
        assert key in fn.__marshmallow_hook__
        assert fn.__marshmallow_hook__[key] == {"pass_original": False}

    def test_post_dump_with_args(self):
        @post_dump(pass_many=True, pass_original=True)
        def fn(self, data, **kwargs):
            pass

        key = (POST_DUMP, True)
        assert hasattr(fn, "__marshmallow_hook__")
        assert key in fn.__marshmallow_hook__
        assert fn.__marshmallow_hook__[key] == {"pass_original": True}


class TestPreLoadDecorator:
    def test_pre_load_default(self):
        @pre_load
        def fn(self, data, **kwargs):
            pass

        key = (PRE_LOAD, False)
        assert hasattr(fn, "__marshmallow_hook__")
        assert key in fn.__marshmallow_hook__
        assert fn.__marshmallow_hook__[key] == {}

    def test_pre_load_pass_many(self):
        @pre_load(pass_many=True)
        def fn(self, data, **kwargs):
            pass

        key = (PRE_LOAD, True)
        assert hasattr(fn, "__marshmallow_hook__")
        assert key in fn.__marshmallow_hook__
        assert fn.__marshmallow_hook__[key] == {}


class TestPostLoadDecorator:
    def test_post_load_default(self):
        @post_load
        def fn(self, data, **kwargs):
            pass

        key = (POST_LOAD, False)
        assert hasattr(fn, "__marshmallow_hook__")
        assert key in fn.__marshmallow_hook__
        assert fn.__marshmallow_hook__[key] == {"pass_original": False}

    def test_post_load_with_args(self):
        @post_load(pass_many=True, pass_original=True)
        def fn(self, data, **kwargs):
            pass

        key = (POST_LOAD, True)
        assert hasattr(fn, "__marshmallow_hook__")
        assert key in fn.__marshmallow_hook__
        assert fn.__marshmallow_hook__[key] == {"pass_original": True}


class TestSetHook:
    def test_set_hook_direct(self):
        def fn():
            pass

        result = set_hook(fn, "custom_key", foo="bar")
        assert result is fn
        assert hasattr(fn, "__marshmallow_hook__")
        assert fn.__marshmallow_hook__["custom_key"] == {"foo": "bar"}

    def test_set_hook_factory(self):
        def fn():
            pass

        decorator = set_hook(None, "custom_key", baz="qux")
        result = decorator(fn)
        assert result is fn
        assert hasattr(fn, "__marshmallow_hook__")
        assert fn.__marshmallow_hook__["custom_key"] == {"baz": "qux"}

    def test_multiple_decorators_on_same_function(self):
        @pre_load
        @post_load(pass_many=True)
        def fn(self, data, **kwargs):
            pass

        assert hasattr(fn, "__marshmallow_hook__")
        hooks = fn.__marshmallow_hook__
        assert (PRE_LOAD, False) in hooks
        assert (POST_LOAD, True) in hooks
        assert hooks[(PRE_LOAD, False)] == {}
        assert hooks[(POST_LOAD, True)] == {"pass_original": False}

    def test_set_hook_on_object_without_dict_raises_error(self):
        class Immutable:
            __slots__ = ()

        obj = Immutable()
        with pytest.raises(AttributeError):
            set_hook(obj, "key")
