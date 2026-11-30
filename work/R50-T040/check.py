#!/usr/bin/env python3
"""Focused mutation-resistance verification runner for R50-T040 (Maths/CoPrimeCheck.js)."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
TARGET_JS = REPO_ROOT / "Maths" / "CoPrimeCheck.js"
GCD_JS = REPO_ROOT / "Maths" / "GetEuclidGCD.js"
OUT_DIR = Path(__file__).resolve().parent
RESULTS_FILE = OUT_DIR / "results.json"


def run_cmd(cmd: list[str], cwd: Path = REPO_ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, text=True, capture_output=True)


def find_source_lines() -> dict[str, dict[str, object]]:
    """Locate and record source lines in Maths/CoPrimeCheck.js establishing each precondition."""
    lines = TARGET_JS.read_text(encoding="utf-8").splitlines()
    preconditions: dict[str, dict[str, object]] = {}

    patterns = {
        "gcd_import": (
            r"^import\s+\{\s*GetEuclidGCD\s*\}\s+from\s+'\./GetEuclidGCD'",
            "Delegates GCD computation to GetEuclidGCD (which validates numeric inputs via CheckInput).",
        ),
        "function_signature": (
            r"^const CoPrimeCheck\s*=\s*\(firstNumber,\s*secondNumber\)\s*=>",
            "Accepts two integer arguments (firstNumber, secondNumber).",
        ),
        "exact_gcd_one_check": (
            r"^\s*return\s+GetEuclidGCD\(firstNumber,\s*secondNumber\)\s*===\s*1$",
            "Protected condition: coprime iff gcd(firstNumber, secondNumber) === 1 (rejects gcd === 0 and gcd > 1).",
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
            "file": "Maths/CoPrimeCheck.js",
            "line": matched_line,
            "source": matched_text,
            "precondition": description,
        }

    return preconditions


def run_original_and_mutant_checks() -> dict[str, object]:
    """Run the same named assertions against a clean copy and a one-line mutant in a temp dir."""
    original_src = TARGET_JS.read_text(encoding="utf-8")
    target_expr = "return GetEuclidGCD(firstNumber, secondNumber) === 1"
    mutant_expr = "return GetEuclidGCD(firstNumber, secondNumber) >= 1"
    if target_expr not in original_src:
        raise AssertionError(f"Expected '{target_expr}' in {TARGET_JS}")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        resolved_import = f"from '{GCD_JS.as_uri()}'"
        orig_copy = tmp / "CoPrimeCheck.orig.mjs"
        mutant_copy = tmp / "CoPrimeCheck.mutant.mjs"

        orig_copy.write_text(
            original_src.replace("from './GetEuclidGCD'", resolved_import),
            encoding="utf-8",
        )
        mutant_copy.write_text(
            original_src.replace("from './GetEuclidGCD'", resolved_import).replace(
                target_expr, mutant_expr, 1
            ),
            encoding="utf-8",
        )

        js_script = f"""
import {{ CoPrimeCheck as origCheck }} from '{orig_copy.as_uri()}';
import {{ CoPrimeCheck as mutantCheck }} from '{mutant_copy.as_uri()}';

const cases = [
  {{ name: 'smallest_coprime_1_1', inputs: [1, 1], expected: true }},
  {{ name: 'unit_coprime_1_2', inputs: [1, 2], expected: true }},
  {{ name: 'composite_9_coprime_with_2', inputs: [2, 9], expected: true }},
  {{ name: 'composite_9_coprime_with_11', inputs: [9, 11], expected: true }},
  {{ name: 'composite_9_not_coprime_with_12', inputs: [9, 12], expected: false }},
  {{ name: 'zero_pair_not_coprime', inputs: [0, 0], expected: false }},
];

const results = cases.map((c) => {{
  const origActual = origCheck(...c.inputs);
  const mutantActual = mutantCheck(...c.inputs);
  return {{
    name: c.name,
    inputs: c.inputs,
    expected: c.expected,
    original_actual: origActual,
    original_passed: origActual === c.expected,
    mutant_actual: mutantActual,
    mutant_passed: mutantActual === c.expected,
  }};
}});

console.log(JSON.stringify(results));
"""
        proc = run_cmd(["node", "--input-type=module", "-e", js_script])
        if proc.returncode != 0:
            raise RuntimeError(f"Node mutation runner failed:\n{proc.stderr}\n{proc.stdout}")

    results = json.loads(proc.stdout.strip())
    orig_all_pass = all(item["original_passed"] for item in results)
    if not orig_all_pass:
        failed = [item["name"] for item in results if not item["original_passed"]]
        raise AssertionError(f"Original CoPrimeCheck failed cases: {failed}")

    killed_cases = [item for item in results if not item["mutant_passed"]]
    if not killed_cases:
        raise AssertionError("Mutant `=== 1 -> >= 1` survived all assertions!")

    return {
        "mutation": {
            "original": target_expr,
            "mutant": mutant_expr,
            "reason": "Changing `=== 1` to `>= 1` accepts pairs with gcd > 1 such as (9, 12) where gcd(9, 12) = 3.",
        },
        "original_all_passed": orig_all_pass,
        "mutant_killed": True,
        "killed_by_cases": [c["name"] for c in killed_cases],
        "cases": results,
    }


def run_native_tests() -> dict[str, object]:
    """Run the repository test suite for CoPrimeCheck in non-watch mode."""
    cmd = ["npm", "test", "--", "Maths/test/CoPrimeCheck.test.js"]
    proc = run_cmd(cmd)
    output = proc.stdout + "\n" + proc.stderr
    if proc.returncode != 0:
        raise AssertionError(f"Native test command failed:\n{output}")

    match = re.search(r"Tests\s+(\d+)\s+passed", output)
    test_count = int(match.group(1)) if match else 0
    if test_count <= 0:
        raise AssertionError(f"Expected nonzero passed tests, got {test_count}.\n{output}")

    return {
        "command": "npm test -- Maths/test/CoPrimeCheck.test.js",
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
    mutation_report = run_original_and_mutant_checks()
    native_tests = run_native_tests()
    tool_versions = collect_tool_versions()

    payload = {
        "task": "R50-T040",
        "target_file": "Maths/CoPrimeCheck.js",
        "symbol": "CoPrimeCheck",
        "tool_versions": tool_versions,
        "preconditions": preconditions,
        "mutation_check": mutation_report,
        "native_tests": native_tests,
    }
    RESULTS_FILE.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print(f"Preconditions verified: {len(preconditions)}")
    print(f"Original cases passed: {len(mutation_report['cases'])}")
    print(f"Mutant killed by: {', '.join(mutation_report['killed_by_cases'])}")
    print(f"Native tests passed: {native_tests['test_count']} via `{native_tests['command']}`")
    print(f"Saved evidence to {RESULTS_FILE.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
