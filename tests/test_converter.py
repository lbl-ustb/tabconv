"""Tests for pure CSV/JSON conversion functions."""

import json

import pytest

from tabconv import ConversionError, convert, csv_to_json, json_to_csv


def test_csv_to_json_preserves_strings_and_unicode() -> None:
    text = "name,age,active\n小明,020,true\n"

    assert csv_to_json(text) == [{"name": "小明", "age": "020", "active": "true"}]


def test_csv_supports_quoted_delimiters_and_newlines() -> None:
    text = 'name,note\n"Li, Ming","line one\nline two"\n'

    assert csv_to_json(text) == [{"name": "Li, Ming", "note": "line one\nline two"}]


def test_csv_supports_bom_custom_delimiter_and_blank_lines() -> None:
    text = "\ufeffname;score\n\n小明;95\n\n"

    assert csv_to_json(text, delimiter=";") == [{"name": "小明", "score": "95"}]


def test_csv_header_only_produces_empty_array() -> None:
    assert csv_to_json("name,age\n") == []


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("", "CSV input is empty"),
        (" \n", "CSV input is empty"),
        ("\ufeff", "CSV input is empty"),
        ('"unterminated', "Invalid CSV"),
        ("a,\n1,2\n", "empty column name"),
        ("a,a,b,a\n1,2,3,4\n", "duplicate column names: 'a'"),
        ("a,b\n1\n", "line 2 has 1 fields; expected 2"),
        ("a,b\n1,2,3\n", "line 2 has 3 fields; expected 2"),
        ('a,b\n"unterminated,2\n', "Invalid CSV"),
    ],
)
def test_csv_rejects_invalid_input(text: str, message: str) -> None:
    with pytest.raises(ConversionError, match=message):
        csv_to_json(text)


@pytest.mark.parametrize("delimiter", ["", "::", "\n", "\r", '"'])
def test_invalid_delimiter_is_rejected(delimiter: str) -> None:
    with pytest.raises(ConversionError, match="Delimiter must be one character"):
        csv_to_json("a,b\n1,2\n", delimiter=delimiter)
    with pytest.raises(ConversionError, match="Delimiter must be one character"):
        json_to_csv('[{"a": 1}]', delimiter=delimiter)


def test_json_to_csv_uses_ordered_union_and_scalar_formatting() -> None:
    text = json.dumps(
        [
            {"name": "A", "active": True, "score": 1.5},
            {"name": "B", "note": None, "count": 2, "active": False},
        ]
    )

    assert json_to_csv(text) == (
        "name,active,score,note,count\nA,true,1.5,,\nB,false,,,2\n"
    )


def test_json_to_csv_quotes_cells_and_supports_unicode() -> None:
    text = '[{"name":"小明","note":"你好,世界"},{"name":"B","note":"两行\\n内容"}]'

    result = json_to_csv(text)

    assert result == 'name,note\n小明,"你好,世界"\nB,"两行\n内容"\n'


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("", "JSON input is empty"),
        ("{", "Invalid JSON at line 1"),
        ('{"name": "A"}', "must be an array"),
        ("[]", "JSON array is empty"),
        ('[{"a": 1}, 2]', "array item 2 must be an object"),
        ('[{"a": []}]', "nested objects and arrays are not supported"),
        ('[{"a": {}}]', "nested objects and arrays are not supported"),
        ('[{"a": NaN}]', "Invalid JSON numeric constant"),
        ('[{"a": 1e400}]', "non-finite number"),
    ],
)
def test_json_rejects_invalid_input(text: str, message: str) -> None:
    with pytest.raises(ConversionError, match=message):
        json_to_csv(text)


def test_convert_csv_to_pretty_json() -> None:
    result = convert("name\n小明\n", source_format="csv", target_format="json")

    assert result == '[\n  {\n    "name": "小明"\n  }\n]\n'


def test_convert_json_to_csv_and_compact_json() -> None:
    assert convert('[{"a": 1}]', source_format="json", target_format="csv") == "a\n1\n"
    assert (
        convert("a\n1\n", source_format="csv", target_format="json", indent=0)
        == '[\n{\n"a": "1"\n}\n]\n'
    )


def test_convert_rejects_same_format_and_negative_indent() -> None:
    with pytest.raises(ConversionError, match="must be different"):
        convert("a\n1\n", source_format="csv", target_format="csv")
    with pytest.raises(ConversionError, match="cannot be negative"):
        convert("a\n1\n", source_format="csv", target_format="json", indent=-1)


def test_convert_rejects_unsupported_formats() -> None:
    with pytest.raises(ConversionError, match="Unsupported conversion"):
        convert(
            "a: 1",
            source_format="yaml",  # type: ignore[arg-type]
            target_format="json",
        )
