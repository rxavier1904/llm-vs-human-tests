import pytest

from marshmallow.exceptions import (
    SCHEMA,
    FieldInstanceResolutionError,
    MarshmallowError,
    RegistryError,
    StringNotCollectionError,
    ValidationError,
)


class TestConstants:
    def test_schema_constant(self):
        assert SCHEMA == "_schema"


class TestMarshmallowError:
    def test_inheritance(self):
        assert issubclass(MarshmallowError, Exception)

    def test_raise_and_catch(self):
        with pytest.raises(MarshmallowError) as exc_info:
            raise MarshmallowError("Base error occurred")
        assert str(exc_info.value) == "Base error occurred"


class TestValidationError:
    def test_inheritance(self):
        assert issubclass(ValidationError, MarshmallowError)

    def test_init_with_string_message(self):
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
        messages = {"email": ["Invalid email format"]}
        err = ValidationError(messages)
        assert err.messages == messages

    def test_init_with_custom_attributes(self):
        data = {"email": "invalid"}
        valid_data = {"name": "John"}
        extra_kwarg = "custom_val"

        err = ValidationError(
            message="Invalid field",
            field_name="email",
            data=data,
            valid_data=valid_data,
            custom_kwarg=extra_kwarg,
        )

        assert err.messages == ["Invalid field"]
        assert err.field_name == "email"
        assert err.data == data
        assert err.valid_data == valid_data
        assert err.kwargs == {"custom_kwarg": "custom_val"}

    @pytest.mark.parametrize(
        "message, field_name, expected_normalized",
        [
            # Case 1: field_name == SCHEMA and messages is dict
            (
                {"field1": ["Error 1"], "field2": ["Error 2"]},
                SCHEMA,
                {"field1": ["Error 1"], "field2": ["Error 2"]},
            ),
            # Case 2: field_name == SCHEMA and messages is list
            (
                ["Schema level error"],
                SCHEMA,
                {SCHEMA: ["Schema level error"]},
            ),
            # Case 3: field_name == SCHEMA and messages is str
            (
                "Schema level error",
                SCHEMA,
                {SCHEMA: ["Schema level error"]},
            ),
            # Case 4: field_name != SCHEMA and messages is list
            (
                ["Must be greater than 0"],
                "age",
                {"age": ["Must be greater than 0"]},
            ),
            # Case 5: field_name != SCHEMA and messages is str
            (
                "Invalid string",
                "name",
                {"name": ["Invalid string"]},
            ),
            # Case 6: field_name != SCHEMA and messages is dict
            (
                {"nested": ["Error in nested"]},
                "user",
                {"user": {"nested": ["Error in nested"]}},
            ),
        ],
    )
    def test_normalized_messages(self, message, field_name, expected_normalized):
        err = ValidationError(message=message, field_name=field_name)
        assert err.normalized_messages() == expected_normalized


class TestRegistryError:
    def test_inheritance(self):
        assert issubclass(RegistryError, NameError)

    def test_raise_and_catch(self):
        with pytest.raises(RegistryError) as exc_info:
            raise RegistryError("Class not found in registry")
        assert isinstance(exc_info.value, NameError)
        assert str(exc_info.value) == "Class not found in registry"


class TestStringNotCollectionError:
    def test_inheritance(self):
        assert issubclass(StringNotCollectionError, MarshmallowError)
        assert issubclass(StringNotCollectionError, TypeError)

    def test_raise_and_catch(self):
        with pytest.raises(StringNotCollectionError) as exc_info:
            raise StringNotCollectionError("Passed string instead of list")
        assert isinstance(exc_info.value, MarshmallowError)
        assert isinstance(exc_info.value, TypeError)


class TestFieldInstanceResolutionError:
    def test_inheritance(self):
        assert issubclass(FieldInstanceResolutionError, MarshmallowError)
        assert issubclass(FieldInstanceResolutionError, TypeError)

    def test_raise_and_catch(self):
        with pytest.raises(FieldInstanceResolutionError) as exc_info:
            raise FieldInstanceResolutionError("Cannot resolve field instance")
        assert isinstance(exc_info.value, MarshmallowError)
        assert isinstance(exc_info.value, TypeError)
