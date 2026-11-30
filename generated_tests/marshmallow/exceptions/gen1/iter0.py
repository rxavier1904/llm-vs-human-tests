import pytest

from marshmallow.exceptions import (
    SCHEMA,
    FieldInstanceResolutionError,
    MarshmallowError,
    RegistryError,
    StringNotCollectionError,
    ValidationError,
)


def test_schema_constant():
    assert SCHEMA == "_schema"


def test_marshmallow_error():
    assert issubclass(MarshmallowError, Exception)
    err = MarshmallowError("Base error message")
    assert str(err) == "Base error message"


def test_registry_error():
    assert issubclass(RegistryError, NameError)
    err = RegistryError("Registry error")
    assert isinstance(err, NameError)


def test_string_not_collection_error():
    assert issubclass(StringNotCollectionError, MarshmallowError)
    assert issubclass(StringNotCollectionError, TypeError)
    err = StringNotCollectionError("String not collection")
    assert isinstance(err, MarshmallowError)
    assert isinstance(err, TypeError)


def test_field_instance_resolution_error():
    assert issubclass(FieldInstanceResolutionError, MarshmallowError)
    assert issubclass(FieldInstanceResolutionError, TypeError)
    err = FieldInstanceResolutionError("Resolution error")
    assert isinstance(err, MarshmallowError)
    assert isinstance(err, TypeError)


class TestValidationError:
    def test_init_default_values(self):
        err = ValidationError("Invalid value")
        assert err.messages == ["Invalid value"]
        assert err.field_name == SCHEMA
        assert err.data is None
        assert err.valid_data is None
        assert err.kwargs == {}
        assert str(err) == "Invalid value"

    def test_init_with_bytes_message(self):
        err = ValidationError(b"Invalid bytes")
        assert err.messages == [b"Invalid bytes"]

    def test_init_with_list_message(self):
        messages = ["Error 1", "Error 2"]
        err = ValidationError(messages)
        assert err.messages == messages

    def test_init_with_dict_message(self):
        messages = {"email": ["Invalid format"]}
        err = ValidationError(messages)
        assert err.messages == messages

    def test_init_with_custom_attributes(self):
        raw_data = {"name": "invalid"}
        valid_data = {"age": 30}
        extra_info = {"code": 400}

        err = ValidationError(
            message="Invalid field",
            field_name="name",
            data=raw_data,
            valid_data=valid_data,
            **extra_info
        )

        assert err.messages == ["Invalid field"]
        assert err.field_name == "name"
        assert err.data == raw_data
        assert err.valid_data == valid_data
        assert err.kwargs == extra_info

    @pytest.mark.parametrize(
        "message, field_name, expected",
        [
            # Dict message with default schema field returns dict directly
            ({"key": ["error"]}, SCHEMA, {"key": ["error"]}),
            # Non-dict message with default schema field wraps in dict with SCHEMA key
            ("error", SCHEMA, {SCHEMA: ["error"]}),
            (["error1", "error2"], SCHEMA, {SCHEMA: ["error1", "error2"]}),
            # Custom field name wraps messages regardless of message type
            ("error", "username", {"username": ["error"]}),
            (["error"], "username", {"username": ["error"]}),
            ({"subfield": "error"}, "username", {"username": {"subfield": "error"}}),
        ],
    )
    def test_normalized_messages(self, message, field_name, expected):
        err = ValidationError(message, field_name=field_name)
        assert err.normalized_messages() == expected

    def test_empty_message_containers(self):
        err_list = ValidationError([])
        assert err_list.messages == []
        assert err_list.normalized_messages() == {SCHEMA: []}

        err_dict = ValidationError({})
        assert err_dict.messages == {}
        assert err_dict.normalized_messages() == {}
