"""Pure conversion functions for CSV tables and JSON object arrays."""

from __future__ import annotations

import csv
import io
import json
import math
from typing import Literal

from tabconv.errors import ConversionError

TableFormat = Literal["csv", "json"]


def _validate_delimiter(delimiter: str) -> None:
    if len(delimiter) != 1 or delimiter in {"\r", "\n", '"'}:
        raise ConversionError(
            "Delimiter must be one character other than a quote or newline."
        )


def csv_to_json(text: str, *, delimiter: str = ",") -> list[dict[str, str]]:
    """Parse a CSV document into a list of dictionaries.

    Every value remains a string. Blank lines between records are ignored, but
    missing or extra fields are rejected instead of being silently discarded.
    """
    _validate_delimiter(delimiter)
    if not text.strip():
        raise ConversionError("CSV input is empty.")

    reader = csv.reader(
        io.StringIO(text.removeprefix("\ufeff")), delimiter=delimiter, strict=True
    )
    try:
        headers = next(reader)
    except StopIteration as exc:
        raise ConversionError("CSV input is empty.") from exc
    except csv.Error as exc:
        raise ConversionError(f"Invalid CSV: {exc}") from exc

    if not headers or any(header == "" for header in headers):
        raise ConversionError("CSV header contains an empty column name.")
    duplicates = sorted({header for header in headers if headers.count(header) > 1})
    if duplicates:
        names = ", ".join(repr(name) for name in duplicates)
        raise ConversionError(f"CSV header contains duplicate column names: {names}.")

    records: list[dict[str, str]] = []
    try:
        for row in reader:
            if not row:
                continue
            if len(row) != len(headers):
                raise ConversionError(
                    f"CSV line {reader.line_num} has {len(row)} fields; "
                    f"expected {len(headers)}."
                )
            records.append(dict(zip(headers, row, strict=True)))
    except csv.Error as exc:
        raise ConversionError(
            f"Invalid CSV near line {reader.line_num}: {exc}"
        ) from exc

    return records


def _reject_json_constant(value: str) -> None:
    raise ConversionError(f"Invalid JSON numeric constant: {value}.")


def _load_json_array(text: str) -> list[dict[str, object]]:
    if not text.strip():
        raise ConversionError("JSON input is empty.")
    try:
        data = json.loads(text, parse_constant=_reject_json_constant)
    except json.JSONDecodeError as exc:
        raise ConversionError(
            f"Invalid JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}."
        ) from exc

    if not isinstance(data, list):
        raise ConversionError("JSON input must be an array of objects.")
    if not data:
        raise ConversionError("JSON array is empty; cannot determine CSV columns.")

    rows: list[dict[str, object]] = []
    for index, row in enumerate(data, start=1):
        if not isinstance(row, dict):
            raise ConversionError(f"JSON array item {index} must be an object.")
        rows.append(row)
    return rows


def _stringify_cell(value: object, *, row: int, column: str) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float) and not math.isfinite(value):
        raise ConversionError(
            f"JSON item {row}, column {column!r} contains a non-finite number."
        )
    if isinstance(value, str | int | float):
        return value if isinstance(value, str) else str(value)
    raise ConversionError(
        f"JSON item {row}, column {column!r} must contain a scalar value; "
        "nested objects and arrays are not supported."
    )


def json_to_csv(text: str, *, delimiter: str = ",") -> str:
    """Convert a JSON array of flat objects into a CSV document.

    The header is the ordered union of all object keys. Missing values and JSON
    ``null`` become empty CSV cells. Nested arrays and objects are rejected.
    """
    _validate_delimiter(delimiter)
    rows = _load_json_array(text)

    fieldnames: list[str] = []
    seen: set[str] = set()
    for row in rows:
        for key in row:
            if key not in seen:
                seen.add(key)
                fieldnames.append(key)

    output = io.StringIO(newline="")
    writer = csv.writer(output, delimiter=delimiter, lineterminator="\n")
    writer.writerow(fieldnames)
    for index, row in enumerate(rows, start=1):
        writer.writerow(
            [
                _stringify_cell(row.get(column), row=index, column=column)
                for column in fieldnames
            ]
        )
    return output.getvalue()


def convert(
    text: str,
    *,
    source_format: TableFormat,
    target_format: TableFormat,
    delimiter: str = ",",
    indent: int = 2,
) -> str:
    """Convert one supported text format into the other."""
    if source_format == target_format:
        raise ConversionError("Input and output formats must be different.")
    if indent < 0:
        raise ConversionError("JSON indentation cannot be negative.")

    if source_format == "csv" and target_format == "json":
        records = csv_to_json(text, delimiter=delimiter)
        return json.dumps(records, ensure_ascii=False, indent=indent) + "\n"
    if source_format == "json" and target_format == "csv":
        return json_to_csv(text, delimiter=delimiter)
    raise ConversionError(
        f"Unsupported conversion: {source_format!r} to {target_format!r}."
    )
