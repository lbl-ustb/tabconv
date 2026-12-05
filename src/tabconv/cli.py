"""Command-line interface for tabconv."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from tabconv.converter import TableFormat, convert
from tabconv.errors import ConversionError

_SUFFIX_FORMATS: dict[str, TableFormat] = {".csv": "csv", ".json": "json"}


def _package_version() -> str:
    try:
        return version("tabconv")
    except PackageNotFoundError:
        return "unknown"


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser separately so it can be tested."""
    parser = argparse.ArgumentParser(
        prog="tabconv",
        description="Convert a CSV table to JSON, or a JSON object array to CSV.",
    )
    parser.add_argument("input", help="input file path, or '-' for standard input")
    parser.add_argument(
        "output",
        nargs="?",
        default="-",
        help="output file path; defaults to standard output ('-')",
    )
    parser.add_argument(
        "--from",
        dest="source_format",
        choices=("csv", "json"),
        help="input format; inferred from the input extension by default",
    )
    parser.add_argument(
        "--to",
        dest="target_format",
        choices=("csv", "json"),
        help="output format; inferred from the output extension by default",
    )
    parser.add_argument(
        "--delimiter",
        default=",",
        help=r"one-character CSV delimiter; use '\t' for a tab (default: ',')",
    )
    parser.add_argument(
        "--indent",
        type=int,
        default=2,
        help="JSON indentation spaces, ignored for CSV output (default: 2)",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {_package_version()}"
    )
    return parser


def _format_from_path(path: str, *, option: str) -> TableFormat:
    suffix = Path(path).suffix.lower()
    try:
        return _SUFFIX_FORMATS[suffix]
    except KeyError as exc:
        raise ConversionError(
            f"Cannot infer format from {path!r}; use --{option} csv or --{option} json."
        ) from exc


def _resolve_formats(args: argparse.Namespace) -> tuple[TableFormat, TableFormat]:
    source = args.source_format
    target = args.target_format

    if source is None:
        if args.input == "-":
            raise ConversionError("--from is required when reading standard input.")
        source = _format_from_path(args.input, option="from")

    if target is None:
        if args.output == "-":
            target = "json" if source == "csv" else "csv"
        else:
            target = _format_from_path(args.output, option="to")

    if source == target:
        raise ConversionError("Input and output formats must be different.")

    return source, target


def _read_input(path: str) -> str:
    if path == "-":
        try:
            return sys.stdin.read()
        except UnicodeError as exc:
            raise ConversionError(
                f"Cannot decode standard input as UTF-8: {exc}."
            ) from exc

    try:
        return Path(path).read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        raise ConversionError(f"Cannot read {path!r}: {exc}.") from exc


def _write_output(path: str, text: str) -> None:
    if path == "-":
        sys.stdout.write(text)
        return
    try:
        with Path(path).open("w", encoding="utf-8", newline="") as output_file:
            output_file.write(text)
    except OSError as exc:
        raise ConversionError(f"Cannot write {path!r}: {exc}.") from exc


def run(args: argparse.Namespace) -> None:
    """Execute one parsed command."""
    source_format, target_format = _resolve_formats(args)

    if args.input != "-" and args.output != "-":
        input_path = Path(args.input).resolve()
        output_path = Path(args.output).resolve()
        if input_path == output_path:
            raise ConversionError("Input and output paths must be different.")

    text = _read_input(args.input)
    delimiter = "\t" if args.delimiter == r"\t" else args.delimiter
    result = convert(
        text,
        source_format=source_format,
        target_format=target_format,
        delimiter=delimiter,
        indent=args.indent,
    )
    _write_output(args.output, result)
    if args.output != "-":
        print(
            f"Converted {args.input} ({source_format}) -> "
            f"{args.output} ({target_format})",
            file=sys.stderr,
        )


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return a process exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        run(args)
    except ConversionError as exc:
        print(f"tabconv: error: {exc}", file=sys.stderr)
        return 1
    return 0
