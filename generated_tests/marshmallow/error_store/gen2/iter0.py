import pytest
from marshmallow.exceptions import SCHEMA
from marshmallow.error_store import ErrorStore, merge_errors


class TestMergeErrors:
    @pytest.mark.parametrize(
        "e1, e2, expected",
        [
            ({}, {"a": ["err"]}, {"a": ["err"]}),
            ([], ["err"], ["err"]),
            ({"a": ["err"]}, {}, {"a": ["err"]}),
            (["err"], [], ["err"]),
            (None, {"a": ["err"]}, {"a": ["err"]}),
            ({"a": ["err"]}, None, {"a": ["err"]}),
            (False, {"a": ["err"]}, {"a": ["err"]}),
            ({"a": ["err"]}, False, {"a": ["err"]}),
        ],
    )
    def test_merge_with_falsy(self, e1, e2, expected):
        assert merge_errors(e1, e2) == expected

    def test_merge_lists(self):
        assert merge_errors(["e1"], ["e2"]) == ["e1", "e2"]

    def test_merge_list_and_dict(self):
        assert merge_errors(["e1"], {"field": ["e2"]}) == {
            "field": ["e2"],
            SCHEMA: ["e1"],
        }
        assert merge_errors(["e1"], {"field": ["e2"], SCHEMA: ["e3"]}) == {
            "field": ["e2"],
            SCHEMA: ["e1", "e3"],
        }

    def test_merge_list_and_primitive(self):
        assert merge_errors(["e1"], "e2") == ["e1", "e2"]

    def test_merge_dict_and_list(self):
        assert merge_errors({"field": ["e1"]}, ["e2"]) == {
            "field": ["e1"],
            SCHEMA: ["e2"],
        }
        assert merge_errors({"field": ["e1"], SCHEMA: ["e3"]}, ["e2"]) == {
            "field": ["e1"],
            SCHEMA: ["e3", "e2"],
        }

    def test_merge_dicts(self):
        e1 = {"f1": ["err1"], "f2": ["err2"]}
        e2 = {"f2": ["err3"], "f3": ["err4"]}
        expected = {"f1": ["err1"], "f2": ["err2", "err3"], "f3": ["err4"]}
        assert merge_errors(e1, e2) == expected

    def test_merge_nested_dicts(self):
        e1 = {"user": {"name": ["required"]}}
        e2 = {"user": {"name": ["too short"], "email": ["invalid"]}}
        expected = {"user": {"name": ["required", "too short"], "email": ["invalid"]}}
        assert merge_errors(e1, e2) == expected

    def test_merge_dict_and_primitive(self):
        assert merge_errors({"f1": ["err1"]}, "err2") == {
            "f1": ["err1"],
            SCHEMA: "err2",
        }

    def test_merge_primitive_and_list(self):
        assert merge_errors("e1", ["e2"]) == ["e1", "e2"]

    def test_merge_primitive_and_dict(self):
        assert merge_errors("e1", {"f1": ["e2"]}) == {
            "f1": ["e2"],
            SCHEMA: "e1",
        }

    def test_merge_primitives(self):
        assert merge_errors("e1", "e2") == ["e1", "e2"]


class TestErrorStore:
    def test_init(self):
        store = ErrorStore()
        assert store.errors == {}

    def test_store_field_error(self):
        store = ErrorStore()
        store.store_error(["Invalid value"], field_name="email")
        assert store.errors == {"email": ["Invalid value"]}

    def test_store_multiple_field_errors(self):
        store = ErrorStore()
        store.store_error(["Invalid value"], field_name="email")
        store.store_error(["Required"], field_name="email")
        store.store_error(["Too short"], field_name="username")
        assert store.errors == {
            "email": ["Invalid value", "Required"],
            "username": ["Too short"],
        }

    def test_store_schema_error_string(self):
        store = ErrorStore()
        store.store_error("Invalid schema")
        assert store.errors == {SCHEMA: "Invalid schema"}

    def test_store_schema_error_list(self):
        store = ErrorStore()
        store.store_error(["Invalid schema"])
        assert store.errors == {SCHEMA: ["Invalid schema"]}

    def test_store_schema_error_dict(self):
        store = ErrorStore()
        store.store_error({"email": ["Invalid"]})
        assert store.errors == {"email": ["Invalid"]}

    def test_store_error_with_index(self):
        store = ErrorStore()
        store.store_error(["Invalid value"], field_name="email", index=0)
        assert store.errors == {0: {"email": ["Invalid value"]}}

    def test_store_error_with_index_schema(self):
        store = ErrorStore()
        store.store_error("Invalid item", index=1)
        assert store.errors == {1: {SCHEMA: "Invalid item"}}

    def test_store_error_multiple_indices(self):
        store = ErrorStore()
        store.store_error(["Invalid value"], field_name="email", index=0)
        store.store_error(["Required"], field_name="name", index=0)
        store.store_error(["Invalid value"], field_name="email", index=1)
        assert store.errors == {
            0: {"email": ["Invalid value"], "name": ["Required"]},
            1: {"email": ["Invalid value"]},
        }

    def test_store_error_nested_index_and_schema_dict(self):
        store = ErrorStore()
        store.store_error({"age": ["Must be > 0"]}, index=2)
        assert store.errors == {2: {"age": ["Must be > 0"]}}
