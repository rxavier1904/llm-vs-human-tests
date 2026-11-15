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
    err = MarshmallowError("Base error message")
    assert isinstance(err, Exception)
    assert str(err) == "Base error message"

    with pytest.raises(MarshmallowError):
        raise MarshmallowError("Raised")


def test_validation_error_defaults():
    err = ValidationError("Invalid value")
    assert err.messages == ["Invalid value"]
    assert err.field_name == SCHEMA
    assert err.data is None
    assert err.valid_data is None
    assert err.kwargs == {}
    assert isinstance(err, MarshmallowError)


def test_validation_error_message_types():
    # String message gets wrapped in list
    err_str = ValidationError("Error string")
    assert err_str.messages == ["Error string"]

    # Bytes message gets wrapped in list
    err_bytes = ValidationError(b"Error bytes")
    assert err_bytes.messages == [b"Error bytes"]

    # List message preserved
    list_msg = ["Error 1", "Error 2"]
    err_list = ValidationError(list_msg)
    assert err_list.messages == list_msg

    # Dict message preserved
    dict_msg = {"field": ["Error"]}
    err_dict = ValidationError(dict_msg)
    assert err_dict.messages == dict_msg


def test_validation_error_all_arguments():
    data = {"name": "invalid"}
    valid_data = {"age": 30}
    kwargs = {"code": 400, "custom_key": "custom_val"}

    err = ValidationError(
        message="Detailed error",
        field_name="name",
        data=data,
        valid_data=valid_data,
        **kwargs
    )

    assert err.messages == ["Detailed error"]
    assert err.field_name == "name"
    assert err.data == data
    assert err.valid_data == valid_data
    assert err.kwargs == kwargs


@pytest.mark.parametrize(
    "message, field_name, expected_normalized",
    [
        # Dict messages with default SCHEMA field name return the dict itself
        ({"email": ["Invalid"]}, SCHEMA, {"email": ["Invalid"]}),
        # Non-dict messages with default SCHEMA field name get nested under SCHEMA
        (["Schema error"], SCHEMA, {SCHEMA: ["Schema error"]}),
        ("Schema error str", SCHEMA, {SCHEMA: ["Schema error str"]}),
        # Dict messages with explicit custom field name get nested under field name
        ({"subfield": ["Error"]}, "field", {"field": {"subfield": ["Error"]}}),
        # Non-dict messages with custom field name get nested under field name
        (["Field error"], "field", {"field": ["Field error"]}),
        ("Field error str", "field", {"field": ["Field error str"]}),
    ],
)
def test_validation_error_normalized_messages(
    message, field_name, expected_normalized
):
    err = ValidationError(message, field_name=field_name)
    assert err.normalized_messages() == expected_normalized


def test_registry_error():
    err = RegistryError("Registry lookup failed")
    assert isinstance(err, NameError)
    assert str(err) == "Registry lookup failed"

    with pytest.raises(RegistryError):
        raise RegistryError("Raised")


def test_string_not_collection_error():
    err = StringNotCollectionError("Expected collection, got string")
    assert isinstance(err, MarshmallowError)
    assert isinstance(err, TypeError)
    assert str(err) == "Expected collection, got string"

    with pytest.raises(StringNotCollectionError):
        raise StringNotCollectionError("Raised")


def test_field_instance_resolution_error():
    err = FieldInstanceResolutionError("Invalid field instance")
    assert isinstance(err, MarshmallowError)
    assert isinstance(err, TypeError)
    assert str(err) == "Invalid field instance"

    with pytest.raises(FieldInstanceResolutionError):
        raise FieldInstanceResolutionError("Raised")
