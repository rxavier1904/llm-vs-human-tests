import pytest
import marshmallow.decorators as decorators
from marshmallow.decorators import (
    PRE_DUMP,
    POST_DUMP,
    PRE_LOAD,
    POST_LOAD,
    VALIDATES,
    VALIDATES_SCHEMA,
    validates,
    validates_schema,
    pre_dump,
    post_dump,
    pre_load,
    post_load,
    set_hook,
)


def test_constants():
    assert PRE_DUMP == "pre_dump"
    assert POST_DUMP == "post_dump"
    assert PRE_LOAD == "pre_load"
    assert POST_LOAD == "post_load"
    assert VALIDATES == "validates"
    assert VALIDATES_SCHEMA == "validates_schema"


class TestValidatesDecorator:
    def test_validates_basic(self):
        @validates("email")
        def validate_email(self, value, **kwargs):
            return value

        assert hasattr(validate_email, "__marshmallow_hook__")
        assert validate_email.__marshmallow_hook__ == {
            VALIDATES: {"field_name": "email"}
        }

    def test_validates_preserves_callable(self):
        @validates("foo")
        def my_func(a, b):
            return a + b

        assert my_func(1, 2) == 3


class TestValidatesSchemaDecorator:
    def test_validates_schema_defaults(self):
        @validates_schema
        def schema_val(self, data, **kwargs):
            pass

        assert hasattr(schema_val, "__marshmallow_hook__")
        assert schema_val.__marshmallow_hook__ == {
            (VALIDATES_SCHEMA, False): {
                "pass_original": False,
                "skip_on_field_errors": True,
            }
        }

    def test_validates_schema_with_parentheses_defaults(self):
        @validates_schema()
        def schema_val(self, data, **kwargs):
            pass

        assert schema_val.__marshmallow_hook__ == {
            (VALIDATES_SCHEMA, False): {
                "pass_original": False,
                "skip_on_field_errors": True,
            }
        }

    def test_validates_schema_with_custom_args(self):
        @validates_schema(pass_many=True, pass_original=True, skip_on_field_errors=False)
        def schema_val(self, data, **kwargs):
            pass

        assert schema_val.__marshmallow_hook__ == {
            (VALIDATES_SCHEMA, True): {
                "pass_original": True,
                "skip_on_field_errors": False,
            }
        }


class TestPreDumpDecorator:
    def test_pre_dump_defaults(self):
        @pre_dump
        def process(self, data, **kwargs):
            return data

        assert hasattr(process, "__marshmallow_hook__")
        assert process.__marshmallow_hook__ == {(PRE_DUMP, False): {}}

    def test_pre_dump_with_parentheses_defaults(self):
        @pre_dump()
        def process(self, data, **kwargs):
            return data

        assert process.__marshmallow_hook__ == {(PRE_DUMP, False): {}}

    def test_pre_dump_pass_many(self):
        @pre_dump(pass_many=True)
        def process(self, data, **kwargs):
            return data

        assert process.__marshmallow_hook__ == {(PRE_DUMP, True): {}}


class TestPostDumpDecorator:
    def test_post_dump_defaults(self):
        @post_dump
        def process(self, data, **kwargs):
            return data

        assert hasattr(process, "__marshmallow_hook__")
        assert process.__marshmallow_hook__ == {
            (POST_DUMP, False): {"pass_original": False}
        }

    def test_post_dump_with_args(self):
        @post_dump(pass_many=True, pass_original=True)
        def process(self, data, **kwargs):
            return data

        assert process.__marshmallow_hook__ == {
            (POST_DUMP, True): {"pass_original": True}
        }


class TestPreLoadDecorator:
    def test_pre_load_defaults(self):
        @pre_load
        def process(self, data, **kwargs):
            return data

        assert hasattr(process, "__marshmallow_hook__")
        assert process.__marshmallow_hook__ == {(PRE_LOAD, False): {}}

    def test_pre_load_pass_many(self):
        @pre_load(pass_many=True)
        def process(self, data, **kwargs):
            return data

        assert process.__marshmallow_hook__ == {(PRE_LOAD, True): {}}


class TestPostLoadDecorator:
    def test_post_load_defaults(self):
        @post_load
        def process(self, data, **kwargs):
            return data

        assert hasattr(process, "__marshmallow_hook__")
        assert process.__marshmallow_hook__ == {
            (POST_LOAD, False): {"pass_original": False}
        }

    def test_post_load_with_args(self):
        @post_load(pass_many=True, pass_original=True)
        def process(self, data, **kwargs):
            return data

        assert process.__marshmallow_hook__ == {
            (POST_LOAD, True): {"pass_original": True}
        }


class TestSetHook:
    def test_set_hook_direct_call(self):
        def dummy():
            pass

        result = set_hook(dummy, "custom_key", foo="bar")
        assert result is dummy
        assert dummy.__marshmallow_hook__ == {"custom_key": {"foo": "bar"}}

    def test_set_hook_without_fn_returns_partial(self):
        decorator = set_hook(None, "custom_key", foo="bar")
        assert callable(decorator)

        def dummy():
            pass

        result = decorator(dummy)
        assert result is dummy
        assert dummy.__marshmallow_hook__ == {"custom_key": {"foo": "bar"}}

    def test_set_hook_preserves_existing_hooks(self):
        def dummy():
            pass

        set_hook(dummy, "key1", option1=True)
        set_hook(dummy, "key2", option2=False)

        assert dummy.__marshmallow_hook__ == {
            "key1": {"option1": True},
            "key2": {"option2": False},
        }


class TestDecoratorCombinationsAndEdgeCases:
    def test_multiple_decorators_on_same_function(self):
        @pre_load
        @post_dump(pass_many=True)
        def process(self, data, **kwargs):
            return data

        assert process.__marshmallow_hook__ == {
            (PRE_LOAD, False): {},
            (POST_DUMP, True): {"pass_original": False},
        }

    def test_decorating_preserves_function_metadata(self):
        @post_load
        def my_function(self, data, **kwargs):
            """My docstring."""
            return data

        assert my_function.__name__ == "my_function"
        assert my_function.__doc__ == "My docstring."

    def test_validates_multiple_fields_different_functions(self):
        @validates("field_a")
        def val_a(self, val):
            pass

        @validates("field_b")
        def val_b(self, val):
            pass

        assert val_a.__marshmallow_hook__ == {VALIDATES: {"field_name": "field_a"}}
        assert val_b.__marshmallow_hook__ == {VALIDATES: {"field_name": "field_b"}}

    def test_same_decorator_overwriting_same_key(self):
        def my_func():
            pass

        set_hook(my_func, (PRE_LOAD, False), tag=1)
        set_hook(my_func, (PRE_LOAD, False), tag=2)

        # Overwrites same key configuration
        assert my_func.__marshmallow_hook__ == {(PRE_LOAD, False): {"tag": 2}}
