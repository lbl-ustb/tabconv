"""End-to-end tests for the command-line interface."""

import io
import json
from importlib.metadata import PackageNotFoundError
from pathlib import Path

import pytest

from tabconv import cli


def test_csv_file_to_json_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = tmp_path / "input.csv"
    target = tmp_path / "output.json"
    source.write_text("name,score\n小明,95\n", encoding="utf-8")

    assert cli.main([str(source), str(target)]) == 0

    assert json.loads(target.read_text(encoding="utf-8")) == [
        {"name": "小明", "score": "95"}
    ]
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "Converted" in captured.err


def test_json_file_defaults_to_csv_stdout(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = tmp_path / "input.json"
    source.write_text('[{"name":"小明","active":true}]', encoding="utf-8")

    assert cli.main([str(source)]) == 0

    captured = capsys.readouterr()
    assert captured.out == "name,active\n小明,true\n"
    assert captured.err == ""


def test_standard_input_and_tab_delimiter(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr("sys.stdin", io.StringIO("name\tscore\n小明\t95\n"))

    assert cli.main(["--from", "csv", "--delimiter", r"\t", "-"]) == 0

    assert json.loads(capsys.readouterr().out) == [{"name": "小明", "score": "95"}]


def test_explicit_output_format_allows_extensionless_file(tmp_path: Path) -> None:
    source = tmp_path / "input.csv"
    target = tmp_path / "result"
    source.write_text("a\n1\n", encoding="utf-8")

    assert cli.main([str(source), str(target), "--to", "json"]) == 0
    assert json.loads(target.read_text(encoding="utf-8")) == [{"a": "1"}]


@pytest.mark.parametrize(
    ("arguments", "message"),
    [
        (["-"], "--from is required"),
        (["input.txt"], "Cannot infer format"),
        (["--from", "csv", "-", "output.txt"], "Cannot infer format"),
        (
            ["input.csv", "output.csv"],
            "Input and output formats must be different",
        ),
        (["missing.csv"], "Cannot read"),
    ],
)
def test_cli_errors_return_one_and_explain_the_problem(
    arguments: list[str], message: str, capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(arguments) == 1

    captured = capsys.readouterr()
    assert captured.out == ""
    assert f"tabconv: error: {message}" in captured.err


def test_same_input_and_output_path_is_rejected(tmp_path: Path) -> None:
    source = tmp_path / "data.csv"
    source.write_text("a\n1\n", encoding="utf-8")

    assert cli.main([str(source), str(source), "--to", "json"]) == 1
    assert source.read_text(encoding="utf-8") == "a\n1\n"


def test_invalid_utf8_input_is_reported(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = tmp_path / "bad.csv"
    source.write_bytes(b"name\n\xff\n")

    assert cli.main([str(source)]) == 1
    assert "Cannot read" in capsys.readouterr().err


def test_output_write_failure_is_reported(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = tmp_path / "data.csv"
    target = tmp_path / "directory.json"
    source.write_text("a\n1\n", encoding="utf-8")
    target.mkdir()

    assert cli.main([str(source), str(target)]) == 1
    assert "Cannot write" in capsys.readouterr().err


def test_standard_input_decode_error_is_reported(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    class BrokenInput:
        def read(self) -> str:
            raise UnicodeDecodeError("utf-8", b"\xff", 0, 1, "invalid byte")

    monkeypatch.setattr("sys.stdin", BrokenInput())

    assert cli.main(["--from", "csv", "-"]) == 1
    assert "Cannot decode standard input" in capsys.readouterr().err


def test_version_option(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc_info:
        cli.main(["--version"])

    assert exc_info.value.code == 0
    assert capsys.readouterr().out == "tabconv 0.1.0\n"


def test_version_fallback_when_package_metadata_is_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def raise_not_found(_name: str) -> str:
        raise PackageNotFoundError

    monkeypatch.setattr(cli, "version", raise_not_found)
    assert cli._package_version() == "unknown"
