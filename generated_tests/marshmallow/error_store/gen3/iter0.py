import pytest
from marshmallow.error_store import ErrorStore, merge_errors
from marshmallow.exceptions import SCHEMA


class TestMergeErrors:
    def test_merge_errors_falsy_first_argument(self):
        assert merge_errors({}, {"a": ["error"]}) == {"a": ["error"]}
        assert merge_errors([], ["error"]) == ["error"]
        assert merge_errors(None, "error") == "error"

    def test_merge_errors_falsy_second_argument(self):
        assert merge_errors({"a": ["error"]}, {}) == {"a": ["error"]}
        assert merge_errors(["error"], []) == ["error"]
        assert merge_errors("error", None) == "error"

    def test_merge_errors_both_falsy(self):
        assert merge_errors({}, {}) == {}
        assert merge_errors([], []) == []
        assert merge_errors(None, None) is None

    def test_merge_errors_lists(self):
        assert merge_errors(["err1"], ["err2"]) == ["err1", "err2"]
        assert merge_errors(["err1", "err2"], ["err3"]) == ["err1", "err2", "err3"]

    def test_merge_errors_dicts_disjoint(self):
        e1 = {"field1": ["err1"]}
        e2 = {"field2": ["err2"]}
        assert merge_errors(e1, e2) == {"field1": ["err1"], "field2": ["err2"]}

    def test_merge_errors_dicts_overlapping(self):
        e1 = {"field1": ["err1"]}
        e2 = {"field1": ["err2"]}
        assert merge_errors(e1, e2) == {"field1": ["err1", "err2"]}

    def test_merge_errors_dicts_nested(self):
        e1 = {"nested": {"field1": ["err1"]}}
        e2 = {"nested": {"field2": ["err2"]}}
        assert merge_errors(e1, e2) == {
            "nested": {"field1": ["err1"], "field2": ["err2"]}
        }

    def test_merge_errors_list_and_dict(self):
        e1 = ["schema_error"]
        e2 = {"field": ["field_error"]}
        expected = {"field": ["field_error"], SCHEMA: ["schema_error"]}
        assert merge_errors(e1, e2) == expected

    def test_merge_errors_list_and_dict_with_existing_schema(self):
        e1 = ["schema_error_1"]
        e2 = {"field": ["field_error"], SCHEMA: ["schema_error_2"]}
        expected = {"field": ["field_error"], SCHEMA: ["schema_error_1", "schema_error_2"]}
        assert merge_errors(e1, e2) == expected

    def test_merge_errors_dict_and_list(self):
        e1 = {"field": ["field_error"]}
        e2 = ["schema_error"]
        expected = {"field": ["field_error"], SCHEMA: ["schema_error"]}
        assert merge_errors(e1, e2) == expected

    def test_merge_errors_dict_and_list_with_existing_schema(self):
        e1 = {"field": ["field_error"], SCHEMA: ["schema_error_1"]}
        e2 = ["schema_error_2"]
        expected = {"field": ["field_error"], SCHEMA: ["schema_error_1", "schema_error_2"]}
        assert merge_errors(e1, e2) == expected

    def test_merge_errors_scalars(self):
        assert merge_errors("err1", "err2") == ["err1", "err2"]
        assert merge_errors(1, 2) == [1, 2]

    def test_merge_errors_list_and_scalar(self):
        assert merge_errors(["err1"], "err2") == ["err1", "err2"]
        assert merge_errors("err1", ["err2"]) == ["err1", "err2"]

    def test_merge_errors_dict_and_scalar(self):
        e1 = {"field": ["err1"]}
        e2 = "schema_err"
        expected = {"field": ["err1"], SCHEMA: "schema_err"}
        assert merge_errors(e1, e2) == expected

    def test_merge_errors_scalar_and_dict(self):
        e1 = "schema_err"
        e2 = {"field": ["err1"]}
        expected = {"field": ["err1"], SCHEMA: "schema_err"}
        assert merge_errors(e1, e2) == expected


class TestErrorStore:
    def test_initial_state(self):
        store = ErrorStore()
        assert store.errors == {}

    def test_store_error_field_string_message(self):
        store = ErrorStore()
        store.store_error("Invalid value", field_name="username")
        assert store.errors == {"username": "Invalid value"}

    def test_store_error_field_list_message(self):
        store = ErrorStore()
        store.store_error(["Invalid value", "Too short"], field_name="username")
        assert store.errors == {"username": ["Invalid value", "Too short"]}

    def test_store_error_schema_string_message(self):
        store = ErrorStore()
        store.store_error("Invalid schema")
        assert store.errors == {SCHEMA: "Invalid schema"}

    def test_store_error_schema_list_message(self):
        store = ErrorStore()
        store.store_error(["Error 1", "Error 2"])
        assert store.errors == {SCHEMA: ["Error 1", "Error 2"]}

    def test_store_error_schema_dict_message(self):
        store = ErrorStore()
        store.store_error({"field1": "Error 1", "field2": "Error 2"})
        assert store.errors == {"field1": "Error 1", "field2": "Error 2"}

    def test_store_error_with_index(self):
        store = ErrorStore()
        store.store_error("Invalid item", field_name="tags", index=0)
        assert store.errors == {0: {"tags": "Invalid item"}}

    def test_store_error_schema_dict_with_index(self):
        store = ErrorStore()
        store.store_error({"name": "Required"}, index=1)
        assert store.errors == {1: {"name": "Required"}}

    def test_store_error_multiple_fields_accumulation(self):
        store = ErrorStore()
        store.store_error("Required field", field_name="email")
        store.store_error("Too short", field_name="password")
        assert store.errors == {
            "email": "Required field",
            "password": "Too short",
        }

    def test_store_error_same_field_merging(self):
        store = ErrorStore()
        store.store_error("Error 1", field_name="email")
        store.store_error("Error 2", field_name="email")
        assert store.errors == {"email": ["Error 1", "Error 2"]}

    def test_store_error_indexed_and_non_indexed(self):
        store = ErrorStore()
        store.store_error("Invalid item", field_name="item", index=0)
        store.store_error("Invalid list", field_name="items")
        assert store.errors == {
            0: {"item": "Invalid item"},
            "items": "Invalid list",
        }
