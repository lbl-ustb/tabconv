"""Smoke test run against a built wheel or source distribution in CI."""

import json
import subprocess
import sys

from tabconv import convert

json_text = convert("name,score\n小明,95\n", source_format="csv", target_format="json")
assert json.loads(json_text) == [{"name": "小明", "score": "95"}]
assert convert(json_text, source_format="json", target_format="csv") == (
    "name,score\n小明,95\n"
)

completed = subprocess.run(
    [sys.executable, "-m", "tabconv", "--version"],
    check=True,
    capture_output=True,
    text=True,
)
assert completed.stdout.strip() == "tabconv 0.1.0"
print("Package import, conversion, and python -m tabconv all passed.")
