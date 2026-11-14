import pytest
from marshmallow.error_store import ErrorStore, merge_errors
from marshmallow.exceptions import SCHEMA


class TestMergeErrors:
    @pytest.mark.parametrize(
        "errors1,errors2,expected",
        [
            # Falsy values
            ({}, {"a": ["err"]}, {"a": ["err"]}),
            ([], {"a": ["err"]}, {"a": ["err"]}),
            ({"a": ["err"]}, {}, {"a": ["err"]}),
            ({"a": ["err"]}, [], {"a": ["err"]}),
            (None, "err", "err"),
            ("err", None, "err"),
            (None, None, None),
            # List + List
            (["err1"], ["err2"], ["err1", "err2"]),
            # List + Dict
            (["err1"], {"a": ["err2"]}, {"a": ["err2"], SCHEMA: ["err1"]}),
            (["err1"], {SCHEMA: ["err2"]}, {SCHEMA: ["err2", "err1"]}),
            # List + Scalar
            (["err1"], "err2", ["err1", "err2"]),
            # Dict + List
            ({"a": ["err1"]}, ["err2"], {"a": ["err1"], SCHEMA: ["err2"]}),
            ({SCHEMA: ["err1"]}, ["err2"], {SCHEMA: ["err1", "err2"]}),
            # Dict + Dict (Disjoint)
            ({"a": ["err1"]}, {"b": ["err2"]}, {"a": ["err1"], "b": ["err2"]}),
            # Dict + Dict (Overlapping keys)
            ({"a": ["err1"]}, {"a": ["err2"]}, {"a": ["err1", "err2"]}),
            # Dict + Dict (Nested)
            (
                {"a": {"b": ["err1"]}},
                {"a": {"b": ["err2"]}},
                {"a": {"b": ["err1", "err2"]}},
            ),
            # Dict + Scalar
            ({"a": ["err1"]}, "err2", {"a": ["err1"], SCHEMA: "err2"}),
            ({SCHEMA: ["err1"]}, "err2", {SCHEMA: ["err1", "err2"]}),
            # Scalar + List
            ("err1", ["err2"], ["err1", "err2"]),
            # Scalar + Dict
            ("err1", {"a": ["err2"]}, {"a": ["err2"], SCHEMA: "err1"}),
            ("err1", {SCHEMA: ["err2"]}, {SCHEMA: ["err2", "err1"]}),
            # Scalar + Scalar
            ("err1", "err2", ["err1", "err2"]),
        ],
    )
    def test_merge_errors_behavior(self, errors1, errors2, expected):
        assert merge_errors(errors1, errors2) == expected


class TestErrorStore:
    def test_init(self):
        store = ErrorStore()
        assert store.errors == {}

    def test_store_error_field_name(self):
        store = ErrorStore()

        store.store_error(["Invalid field"], field_name="name")
        assert store.errors == {"name": ["Invalid field"]}

        store.store_error(["Required field"], field_name="name")
        assert store.errors == {"name": ["Invalid field", "Required field"]}

        store.store_error(["Invalid age"], field_name="age")
        assert store.errors == {
            "name": ["Invalid field", "Required field"],
            "age": ["Invalid age"],
        }

    def test_store_error_schema_level_non_dict(self):
        store = ErrorStore()

        # String message at SCHEMA level
        store.store_error("Invalid schema")
        assert store.errors == {SCHEMA: "Invalid schema"}

        # List message at SCHEMA level
        store.store_error(["Another schema error"])
        assert store.errors == {SCHEMA: ["Invalid schema", "Another schema error"]}

    def test_store_error_schema_level_dict(self):
        store = ErrorStore()

        # Dict message at SCHEMA level (default field_name) should merge at top-level
        store.store_error({"field1": ["Error 1"], "field2": ["Error 2"]})
        assert store.errors == {"field1": ["Error 1"], "field2": ["Error 2"]}

        store.store_error({"field1": ["Error 3"]})
        assert store.errors == {"field1": ["Error 1", "Error 3"], "field2": ["Error 2"]}

    def test_store_error_with_index(self):
        store = ErrorStore()

        store.store_error("Invalid item 0", field_name="name", index=0)
        assert store.errors == {0: {"name": "Invalid item 0"}}

        store.store_error("Invalid item 1", field_name="name", index=1)
        assert store.errors == {
            0: {"name": "Invalid item 0"},
            1: {"name": "Invalid item 1"},
        }

        store.store_error("Another error 0", field_name="name", index=0)
        assert store.errors == {
            0: {"name": ["Invalid item 0", "Another error 0"]},
            1: {"name": "Invalid item 1"},
        }

    def test_store_error_dict_message_with_index(self):
        store = ErrorStore()

        store.store_error({"name": ["Invalid name"]}, index=0)
        assert store.errors == {0: {"name": ["Invalid name"]}}

        store.store_error({"age": ["Invalid age"]}, index=0)
        assert store.errors == {0: {"name": ["Invalid name"], "age": ["Invalid age"]}}
