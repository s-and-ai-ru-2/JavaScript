#!/usr/bin/env python3
"""Focused verification runner for R50-T038 (Conversions/OuncesToKilograms.js)."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
TARGET_JS = REPO_ROOT / "Conversions" / "OuncesToKilograms.js"
OUT_DIR = Path(__file__).resolve().parent
RESULTS_FILE = OUT_DIR / "results.json"


def run_cmd(cmd: list[str], cwd: Path = REPO_ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, text=True, capture_output=True)


def find_source_lines() -> dict[str, dict[str, object]]:
    """Locate and record source lines in Conversions/OuncesToKilograms.js establishing each precondition."""
    lines = TARGET_JS.read_text(encoding="utf-8").splitlines()
    preconditions: dict[str, dict[str, object]] = {}

    patterns = {
        "function_signature": (
            r"^const ouncesToKilograms\s*=\s*\(oz\)\s*=>",
            "Accepts a single numeric argument oz; missing argument defaults to undefined.",
        ),
        "conversion_and_nan_return_path": (
            r"^\s*return\s+\(oz\s*\*\s*28\.3498\)\s*/\s*1000$",
            "Total return path: multiplies oz by 28.3498 and divides by 1000; undefined or non-numeric oz yields NaN without throwing.",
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
                f"Precondition '{key}' not found in {TARGET_JS.relative_to(REPO_ROOT)}"
            )
        preconditions[key] = {
            "file": "Conversions/OuncesToKilograms.js",
            "line": matched_line,
            "source": matched_text,
            "precondition": description,
        }

    return preconditions


def run_fixture_checks() -> list[dict[str, object]]:
    """Execute literal fixture inputs and failure-path checks in Node."""
    js_script = """
import ouncesToKilograms from './Conversions/OuncesToKilograms.js';

const callerState = { unit: 'oz', lastValid: 1000 };
const results = [];

const cases = [
  {
    name: 'smallest_valid_input',
    inputs: [0],
    expected: 0,
    preconditionLines: ['function_signature', 'conversion_and_nan_return_path'],
  },
  {
    name: 'ordinary_input',
    inputs: [1000],
    expected: 28.3498,
    preconditionLines: ['function_signature', 'conversion_and_nan_return_path'],
  },
  {
    name: 'existing_fixture_60',
    inputs: [60],
    expected: 1.7009879999999997,
    preconditionLines: ['function_signature', 'conversion_and_nan_return_path'],
  },
  {
    name: 'absent_result_undefined',
    inputs: [undefined],
    expected: 'NaN',
    preconditionLines: ['function_signature', 'conversion_and_nan_return_path'],
  },
  {
    name: 'absent_result_non_numeric',
    inputs: ['invalid'],
    expected: 'NaN',
    preconditionLines: ['conversion_and_nan_return_path'],
  },
];

for (const c of cases) {
  const actual = ouncesToKilograms(...c.inputs);
  const actualSerialized = Number.isNaN(actual) ? 'NaN' : actual;
  const passed = c.expected === 'NaN' ? Number.isNaN(actual) : actual === c.expected;
  results.push({
    name: c.name,
    inputs: c.inputs.map((v) => (v === undefined ? 'undefined' : v)),
    expected: c.expected,
    actual: actualSerialized,
    passed,
    preconditionLines: c.preconditionLines,
  });
}

// Verify caller-owned state remains intact and a subsequent ordinary call succeeds
const stateIntact = callerState.unit === 'oz' && callerState.lastValid === 1000;
const afterFailure = ouncesToKilograms(callerState.lastValid);
results.push({
  name: 'subsequent_valid_call_after_failure',
  inputs: [1000],
  expected: 28.3498,
  actual: afterFailure,
  callerStateIntact: stateIntact,
  passed: stateIntact && afterFailure === 28.3498,
  preconditionLines: ['function_signature', 'conversion_and_nan_return_path'],
});

console.log(JSON.stringify(results));
"""
    proc = run_cmd(["node", "--input-type=module", "-e", js_script])
    if proc.returncode != 0:
        raise RuntimeError(f"Node fixture runner failed:\n{proc.stderr}\n{proc.stdout}")

    results = json.loads(proc.stdout.strip())
    for item in results:
        if not item["passed"]:
            raise AssertionError(
                f"Fixture '{item['name']}' failed: expected={item['expected']}, actual={item['actual']}"
            )
    return results


def run_native_tests() -> dict[str, object]:
    """Run the repository test suite for OuncesToKilograms in non-watch mode."""
    cmd = ["npm", "test", "--", "Conversions/test/OuncesToKilogram.test.js"]
    proc = run_cmd(cmd)
    output = proc.stdout + "\n" + proc.stderr
    if proc.returncode != 0:
        raise AssertionError(f"Native test command failed:\n{output}")

    match = re.search(r"Tests\s+(\d+)\s+passed", output)
    test_count = int(match.group(1)) if match else 0
    if test_count <= 0:
        raise AssertionError(f"Expected nonzero passed tests, got {test_count}.\n{output}")

    return {
        "command": "npm test -- Conversions/test/OuncesToKilogram.test.js",
        "exit_code": proc.returncode,
        "test_count": test_count,
    }


def collect_tool_versions() -> dict[str, str]:
    node_ver = run_cmd(["node", "-v"]).stdout.strip()
    npm_ver = run_cmd(["npm", "-v"]).stdout.strip()
    return {
        "python": sys.version.split()[0],
        "node": node_ver,
        "npm": npm_ver,
    }


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    preconditions = find_source_lines()
    fixtures = run_fixture_checks()
    native_tests = run_native_tests()
    tool_versions = collect_tool_versions()

    payload = {
        "task": "R50-T038",
        "target_file": "Conversions/OuncesToKilograms.js",
        "symbol": "ouncesToKilograms",
        "tool_versions": tool_versions,
        "preconditions": preconditions,
        "fixtures": fixtures,
        "native_tests": native_tests,
    }
    RESULTS_FILE.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print(f"Preconditions verified: {len(preconditions)}")
    print(f"Fixture assertions passed: {len(fixtures)}")
    print(f"Native tests passed: {native_tests['test_count']} via `{native_tests['command']}`")
    print(f"Saved evidence to {RESULTS_FILE.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
