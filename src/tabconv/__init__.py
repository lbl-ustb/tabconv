"""Public API for tabconv."""

from tabconv.converter import convert, csv_to_json, json_to_csv
from tabconv.errors import ConversionError

__all__ = ["ConversionError", "convert", "csv_to_json", "json_to_csv"]
