#!/usr/bin/env python3
"""Focused verification runner for R50-T037 (Backtracking/AllCombinationsOfSizeK.js)."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
TARGET_JS = REPO_ROOT / "Backtracking" / "AllCombinationsOfSizeK.js"
OUT_DIR = Path(__file__).resolve().parent
RESULTS_FILE = OUT_DIR / "results.json"


def run_cmd(cmd: list[str], cwd: Path = REPO_ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, text=True, capture_output=True)


def find_source_lines() -> dict[str, dict[str, object]]:
    """Locate and record source lines in Backtracking/AllCombinationsOfSizeK.js establishing each precondition."""
    lines = TARGET_JS.read_text(encoding="utf-8").splitlines()
    preconditions: dict[str, dict[str, object]] = {}

    patterns = {
        "function_signature": (
            r"^function generateCombinations\(n,\s*k\)",
            "Accepts integer upper bound n and target combination size k.",
        ),
        "initial_candidate_value": (
            r"^\s*let currentValue = 1$",
            "Starts candidate enumeration at 1 (range 1..n).",
        ),
        "combination_complete_base_case": (
            r"^\s*if \(currentCombination\.length === k\)",
            "Records a shallow copy when currentCombination reaches size k (also handles k = 0 -> [[]]).",
        ),
        "range_exceeded_prune": (
            r"^\s*if \(currentValue > n\)",
            "Terminates branch without recording when currentValue exceeds n.",
        ),
        "include_branch_transition": (
            r"^\s*currentCombination\.push\(currentValue\+\+\)",
            "Decisive include transition: pushes currentValue and advances candidate before recursing.",
        ),
        "exclude_branch_restore": (
            r"^\s*currentCombination\.pop\(\)",
            "Decisive exclude transition: pops currentValue and recurses without it, followed by currentValue-- restore.",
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
            "file": "Backtracking/AllCombinationsOfSizeK.js",
            "line": matched_line,
            "source": matched_text,
            "precondition": description,
        }

    return preconditions


def run_doc_example_check() -> dict[str, object]:
    """Extract the @example from JSDoc, execute it in Node, and assert its displayed output."""
    source_text = TARGET_JS.read_text(encoding="utf-8")
    match = re.search(
        r"\*\s*@example\s*\n((?:\s*\*.*\n)+?)\s*\*\s*@",
        source_text,
    )
    if not match:
        raise AssertionError("Could not find @example JSDoc block in Backtracking/AllCombinationsOfSizeK.js")

    raw_lines = match.group(1).splitlines()
    code_lines: list[str] = []
    expected_output: str | None = None
    for line in raw_lines:
        stripped = re.sub(r"^\s*\*\s?", "", line)
        out_match = re.match(r"^//\s*Output:\s*(.+)$", stripped)
        if out_match:
            expected_output = out_match.group(1).strip()
        else:
            code_lines.append(stripped)

    if expected_output is None:
        raise AssertionError("Could not find '// Output: ...' assertion in @example block")

    executable_js = "\n".join(code_lines).replace(
        "'./AllCombinationsOfSizeK.js'",
        "'./Backtracking/AllCombinationsOfSizeK.js'",
    )

    proc = run_cmd(["node", "--input-type=module", "-e", executable_js])
    if proc.returncode != 0:
        raise AssertionError(f"JSDoc @example execution failed:\n{proc.stderr}")

    actual_output = proc.stdout.strip()
    if actual_output != expected_output:
        raise AssertionError(
            f"JSDoc @example output mismatch: expected {expected_output!r}, got {actual_output!r}"
        )

    return {
        "expected_output": expected_output,
        "actual_output": actual_output,
        "passed": True,
    }


def run_fixture_checks() -> list[dict[str, object]]:
    """Execute literal fixture inputs against Backtracking/AllCombinationsOfSizeK.js in Node."""
    js_script = """
import { generateCombinations } from './Backtracking/AllCombinationsOfSizeK.js';

const cases = [
  {
    name: 'smallest_valid_input_k0',
    inputs: [1, 0],
    expected: [[]],
    preconditionLines: ['function_signature', 'combination_complete_base_case'],
  },
  {
    name: 'smallest_non_empty_input',
    inputs: [1, 1],
    expected: [[1]],
    preconditionLines: ['function_signature', 'initial_candidate_value', 'combination_complete_base_case', 'include_branch_transition'],
  },
  {
    name: 'ordinary_input_3_2',
    inputs: [3, 2],
    expected: [[1, 2], [1, 3], [2, 3]],
    preconditionLines: ['function_signature', 'initial_candidate_value', 'combination_complete_base_case', 'range_exceeded_prune', 'include_branch_transition', 'exclude_branch_restore'],
  },
  {
    name: 'ordinary_input_4_2',
    inputs: [4, 2],
    expected: [[1, 2], [1, 3], [1, 4], [2, 3], [2, 4], [3, 4]],
    preconditionLines: ['function_signature', 'combination_complete_base_case', 'range_exceeded_prune'],
  },
  {
    name: 'empty_when_k_exceeds_n',
    inputs: [2, 3],
    expected: [],
    preconditionLines: ['range_exceeded_prune'],
  },
];

const results = cases.map((c) => {
  const actual = generateCombinations(...c.inputs);
  const passed = JSON.stringify(actual) === JSON.stringify(c.expected);
  return {
    name: c.name,
    inputs: c.inputs,
    expected: c.expected,
    actual,
    passed,
    preconditionLines: c.preconditionLines,
  };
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
    """Run the repository test suite for AllCombinationsOfSizeK in non-watch mode."""
    cmd = ["npm", "test", "--", "Backtracking/tests/AllCombinationsOfSizeK.test.js"]
    proc = run_cmd(cmd)
    output = proc.stdout + "\n" + proc.stderr
    if proc.returncode != 0:
        raise AssertionError(f"Native test command failed:\n{output}")

    match = re.search(r"Tests\s+(\d+)\s+passed", output)
    test_count = int(match.group(1)) if match else 0
    if test_count <= 0:
        raise AssertionError(f"Expected nonzero passed tests, got {test_count}.\n{output}")

    return {
        "command": "npm test -- Backtracking/tests/AllCombinationsOfSizeK.test.js",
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
    doc_example = run_doc_example_check()
    fixtures = run_fixture_checks()
    native_tests = run_native_tests()
    tool_versions = collect_tool_versions()

    payload = {
        "task": "R50-T037",
        "target_file": "Backtracking/AllCombinationsOfSizeK.js",
        "symbol": "generateCombinations",
        "tool_versions": tool_versions,
        "preconditions": preconditions,
        "doc_example": doc_example,
        "fixtures": fixtures,
        "native_tests": native_tests,
    }
    RESULTS_FILE.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print(f"Preconditions verified: {len(preconditions)}")
    print(f"JSDoc @example verified: output={doc_example['actual_output']}")
    print(f"Fixture assertions passed: {len(fixtures)}")
    print(f"Native tests passed: {native_tests['test_count']} via `{native_tests['command']}`")
    print(f"Saved evidence to {RESULTS_FILE.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
