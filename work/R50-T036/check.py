#!/usr/bin/env python3
"""Focused verification runner for R50-T036 (Maths/Coordinate.js euclideanDistance)."""

from __future__ import annotations

import json
import math
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
COORDINATE_JS = REPO_ROOT / "Maths" / "Coordinate.js"
OUT_DIR = Path(__file__).resolve().parent
RESULTS_FILE = OUT_DIR / "results.json"


def run_cmd(cmd: list[str], cwd: Path = REPO_ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, text=True, capture_output=True)


def find_source_lines() -> dict[str, dict[str, object]]:
    """Locate and record source lines in Maths/Coordinate.js establishing each precondition."""
    lines = COORDINATE_JS.read_text(encoding="utf-8").splitlines()
    preconditions: dict[str, dict[str, object]] = {}

    patterns = {
        "four_positional_parameters": (
            r"const euclideanDistance\s*=\s*\(longitude1,\s*latitude1,\s*longitude2,\s*latitude2\)",
            "Requires 4 positional numeric arguments (longitude1, latitude1, longitude2, latitude2); fewer arguments yield undefined -> NaN.",
        ),
        "numeric_longitude_delta": (
            r"const width\s*=\s*longitude2\s*-\s*longitude1",
            "Computes horizontal delta (longitude2 - longitude1); non-numeric or missing operands produce NaN.",
        ),
        "numeric_latitude_delta": (
            r"const height\s*=\s*latitude2\s*-\s*latitude1",
            "Computes vertical delta (latitude2 - latitude1); non-numeric or missing operands produce NaN.",
        ),
        "sum_of_squares_helper": (
            r"const sumOfSquares\s*=\s*\(dx,\s*dy\)\s*=>\s*dx\s*\*\s*dx\s*\+\s*dy\s*\*\s*dy",
            "Accumulates squared deltas (dx * dx + dy * dy) without mutating inputs or changing evaluation order.",
        ),
        "euclidean_sqrt_return": (
            r"return Math\.sqrt\(sumOfSquares\(width,\s*height\)\)",
            "Returns non-negative Euclidean distance via Math.sqrt(sumOfSquares(width, height)) (or NaN for invalid inputs).",
        ),
    }

    for key, (pattern, description) in patterns.items():
        matched_line = None
        matched_text = None
        for idx, text in enumerate(lines, start=1):
            if re.search(pattern, text):
                matched_line = idx
                matched_text = text.strip()
                break
        if matched_line is None:
            raise AssertionError(
                f"Precondition '{key}' not found in {COORDINATE_JS.relative_to(REPO_ROOT)}"
            )
        preconditions[key] = {
            "file": "Maths/Coordinate.js",
            "line": matched_line,
            "source": matched_text,
            "precondition": description,
        }

    return preconditions


def run_fixture_checks() -> list[dict[str, object]]:
    """Execute literal fixture inputs against Maths/Coordinate.js in Node."""
    js_script = """
import { euclideanDistance } from './Maths/Coordinate.js';

const cases = [
  {
    name: 'smallest_valid_input',
    inputs: [0, 0, 0, 0],
    expected: 0,
    preconditionLines: ['four_positional_parameters', 'numeric_longitude_delta', 'numeric_latitude_delta', 'sum_of_squares_helper', 'euclidean_sqrt_return'],
  },
  {
    name: 'ordinary_3_4_5_input',
    inputs: [1, 2, 4, 6],
    expected: 5,
    preconditionLines: ['four_positional_parameters', 'numeric_longitude_delta', 'numeric_latitude_delta', 'sum_of_squares_helper', 'euclidean_sqrt_return'],
  },
  {
    name: 'existing_fixture_input',
    inputs: [2, 2, -10, -7],
    expected: 15,
    preconditionLines: ['four_positional_parameters', 'numeric_longitude_delta', 'numeric_latitude_delta', 'sum_of_squares_helper', 'euclidean_sqrt_return'],
  },
  {
    name: 'negative_coordinates_input',
    inputs: [-3, 4, 0, 0],
    expected: 5,
    preconditionLines: ['four_positional_parameters', 'numeric_longitude_delta', 'numeric_latitude_delta', 'sum_of_squares_helper', 'euclidean_sqrt_return'],
  },
  {
    name: 'non_numeric_input_returns_NaN',
    inputs: ['ABC', '123', '', '###'],
    expected: 'NaN',
    preconditionLines: ['numeric_longitude_delta', 'numeric_latitude_delta'],
  },
  {
    name: 'fewer_than_4_args_returns_NaN',
    inputs: [2, 2, -10],
    expected: 'NaN',
    preconditionLines: ['four_positional_parameters', 'numeric_latitude_delta'],
  },
];

const results = cases.map((c) => {
  const actual = euclideanDistance(...c.inputs);
  const actualSerialized = Number.isNaN(actual) ? 'NaN' : actual;
  const passed = c.expected === 'NaN' ? Number.isNaN(actual) : actual === c.expected;
  return {
    name: c.name,
    inputs: c.inputs,
    expected: c.expected,
    actual: actualSerialized,
    passed,
    preconditionKeys: c.preconditionLines,
  };
});

console.log(JSON.stringify(results));
"""
    proc = run_cmd(["node", "--input-type=module", "-e", js_script])
    if proc.returncode != 0:
        raise RuntimeError(f"Node fixture execution failed:\n{proc.stderr}\n{proc.stdout}")

    results = json.loads(proc.stdout.strip())
    for item in results:
        if not item["passed"]:
            raise AssertionError(
                f"Fixture '{item['name']}' failed: inputs={item['inputs']} "
                f"expected={item['expected']} actual={item['actual']}"
            )
    return results


def run_native_tests() -> dict[str, object]:
    """Run the repository test script in non-watch mode and record nonzero test count."""
    cmd = ["npm", "test", "--", "Maths/test/Coordinate.test.js"]
    proc = run_cmd(cmd)
    output = proc.stdout + "\n" + proc.stderr
    if proc.returncode != 0:
        raise RuntimeError(f"Native test command failed ({' '.join(cmd)}):\n{output}")

    match = re.search(r"Tests\s+(\d+)\s+passed", output)
    if not match:
        raise AssertionError(f"Could not parse passed test count from output:\n{output}")

    test_count = int(match.group(1))
    if test_count <= 0:
        raise AssertionError(f"Expected nonzero test count, got {test_count}")

    return {
        "command": "npm test -- Maths/test/Coordinate.test.js",
        "exit_code": proc.returncode,
        "passed_test_count": test_count,
    }


def collect_tool_versions() -> dict[str, str]:
    versions: dict[str, str] = {"python3": sys.version.split()[0]}
    for tool, args in [("node", ["-v"]), ("npm", ["-v"])]:
        proc = run_cmd([tool, *args])
        if proc.returncode != 0:
            raise RuntimeError(f"Failed to query {tool} version: {proc.stderr}")
        versions[tool] = proc.stdout.strip()
    return versions


def main() -> int:
    preconditions = find_source_lines()
    fixture_results = run_fixture_checks()
    native_test_result = run_native_tests()
    tool_versions = collect_tool_versions()

    payload = {
        "task": "R50-T036",
        "target": "Maths/Coordinate.js#euclideanDistance",
        "tool_versions": tool_versions,
        "preconditions": preconditions,
        "fixture_results": fixture_results,
        "native_test": native_test_result,
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_FILE.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print(f"Preconditions verified: {len(preconditions)}")
    print(f"Fixture assertions passed: {len(fixture_results)}")
    print(
        f"Native tests passed: {native_test_result['passed_test_count']} "
        f"via `{native_test_result['command']}`"
    )
    print(f"Saved evidence to {RESULTS_FILE.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"CHECK FAILED: {exc}", file=sys.stderr)
        raise SystemExit(1)
