#!/usr/bin/env python3
"""Focused verification and complexity runner for R50-T039 (Maths/LiouvilleFunction.js)."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
TARGET_JS = REPO_ROOT / "Maths" / "LiouvilleFunction.js"
OUT_DIR = Path(__file__).resolve().parent
RESULTS_FILE = OUT_DIR / "results.json"


def run_cmd(cmd: list[str], cwd: Path = REPO_ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, text=True, capture_output=True)


def find_source_lines() -> dict[str, dict[str, object]]:
    """Locate and record source lines in Maths/LiouvilleFunction.js establishing each precondition."""
    lines = TARGET_JS.read_text(encoding="utf-8").splitlines()
    preconditions: dict[str, dict[str, object]] = {}

    patterns = {
        "prime_factors_import": (
            r"^import\s+\{\s*PrimeFactors\s*\}\s+from\s+'\./PrimeFactors\.js'",
            "Delegates prime factorization to PrimeFactors(n) in Maths/PrimeFactors.js (trial division up to sqrt(n)).",
        ),
        "function_signature": (
            r"^export const liouvilleFunction\s*=\s*\(number\)\s*=>",
            "Accepts a positive integer argument `number`.",
        ),
        "positive_integer_guard": (
            r"^\s*if\s*\(number\s*<=\s*0\)",
            "Rejects non-positive inputs (number <= 0) by throwing an Error.",
        ),
        "parity_return": (
            r"^\s*return\s+PrimeFactors\(number\)\.length\s*%\s*2\s*===\s*0\s*\?\s*1\s*:\s*-1$",
            "Returns 1 if the number of prime factors (with multiplicity) is even, else -1.",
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
            "file": "Maths/LiouvilleFunction.js",
            "line": matched_line,
            "source": matched_text,
            "precondition": description,
        }

    return preconditions


def run_fixture_and_scaling_checks() -> tuple[list[dict[str, object]], dict[str, object]]:
    """Run literal fixture checks and 3-size x 5-rep scaling experiment in a single Node process."""
    js_script = """
import { liouvilleFunction } from './Maths/LiouvilleFunction.js';

// 1. Literal fixture checks
const fixtureCases = [
  {
    name: 'smallest_valid_input',
    input: 1,
    expected: 1,
    preconditionLines: ['function_signature', 'positive_integer_guard', 'parity_return'],
  },
  {
    name: 'ordinary_composite_input',
    input: 12,
    expected: -1,
    preconditionLines: ['function_signature', 'prime_factors_import', 'parity_return'],
  },
  {
    name: 'ordinary_prime_input',
    input: 7,
    expected: -1,
    preconditionLines: ['function_signature', 'prime_factors_import', 'parity_return'],
  },
];

const fixtures = fixtureCases.map((c) => {
  const actual = liouvilleFunction(c.input);
  return {
    name: c.name,
    input: c.input,
    expected: c.expected,
    actual,
    passed: actual === c.expected,
    preconditionLines: c.preconditionLines,
  };
});

// Verify precondition guard for 0
let zeroError = null;
try {
  liouvilleFunction(0);
} catch (err) {
  zeroError = err.message;
}
fixtures.push({
  name: 'zero_rejected_by_guard',
  input: 0,
  expected: 'Error: Number must be greater than zero.',
  actual: zeroError ? `Error: ${zeroError}` : 'no error',
  passed: zeroError === 'Number must be greater than zero.',
  preconditionLines: ['positive_integer_guard'],
});

// 2. Scaling experiment: 3 increasing prime sizes, 5 repetitions each, warmup excluded
// Warmup V8 JIT outside measurement
for (let w = 0; w < 5; w++) {
  liouvilleFunction(100003);
}

const sizes = [
  { label: 'n_1e6', n: 1000003, expected: -1 },
  { label: 'n_1e8', n: 100000007, expected: -1 },
  { label: 'n_1e9', n: 1000000007, expected: -1 },
];

const repetitions = 5;
const scalingResults = [];

for (const entry of sizes) {
  const timingsNs = [];
  const outputs = [];
  for (let rep = 0; rep < repetitions; rep++) {
    // Fresh primitive input value per repetition
    const freshInput = Number(entry.n);
    const t0 = process.hrtime.bigint();
    const out = liouvilleFunction(freshInput);
    const t1 = process.hrtime.bigint();
    timingsNs.push(Number(t1 - t0));
    outputs.push(out);
  }
  // Check correctness outside the timed interval
  const allCorrect = outputs.every((v) => v === entry.expected);
  const sorted = [...timingsNs].sort((a, b) => a - b);
  const medianNs = sorted[Math.floor(sorted.length / 2)];
  const minNs = sorted[0];
  const maxNs = sorted[sorted.length - 1];
  // Exact trial-division loop iterations in PrimeFactors(n) for prime n: i from 2 while i*i <= n
  const trialDivisionOps = Math.floor(Math.sqrt(entry.n)) - 1;

  scalingResults.push({
    label: entry.label,
    input_n: entry.n,
    expected: entry.expected,
    all_correct: allCorrect,
    repetitions,
    trial_division_iterations: trialDivisionOps,
    timings_ns: timingsNs,
    median_ns: medianNs,
    range_ns: [minNs, maxNs],
  });
}

console.log(JSON.stringify({
  fixtures,
  experiment: {
    input_size_variable: 'n (integer argument `number`)',
    worst_case_claim: 'O(sqrt(n)) time via PrimeFactors(n) trial division (i * i <= n), O(log n) space',
    distinction: 'Measurements exclude Node startup, module loading, and JIT warmup; correctness is checked outside the timed interval.',
    sizes: scalingResults,
  },
}));
"""
    proc = run_cmd(["node", "--input-type=module", "-e", js_script])
    if proc.returncode != 0:
        raise RuntimeError(f"Node runner failed:\n{proc.stderr}\n{proc.stdout}")

    data = json.loads(proc.stdout.strip())
    for item in data["fixtures"]:
        if not item["passed"]:
            raise AssertionError(
                f"Fixture '{item['name']}' failed: expected={item['expected']}, actual={item['actual']}"
            )
    for size_entry in data["experiment"]["sizes"]:
        if not size_entry["all_correct"]:
            raise AssertionError(
                f"Scaling correctness check failed for {size_entry['label']} (n={size_entry['input_n']})"
            )
    return data["fixtures"], data["experiment"]


def run_native_tests() -> dict[str, object]:
    """Run the repository test suite for LiouvilleFunction in non-watch mode."""
    cmd = ["npm", "test", "--", "Maths/test/LiouvilleFunction.test.js"]
    proc = run_cmd(cmd)
    output = proc.stdout + "\n" + proc.stderr
    if proc.returncode != 0:
        raise AssertionError(f"Native test command failed:\n{output}")

    match = re.search(r"Tests\s+(\d+)\s+passed", output)
    test_count = int(match.group(1)) if match else 0
    if test_count <= 0:
        raise AssertionError(f"Expected nonzero passed tests, got {test_count}.\n{output}")

    return {
        "command": "npm test -- Maths/test/LiouvilleFunction.test.js",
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
    fixtures, experiment = run_fixture_and_scaling_checks()
    native_tests = run_native_tests()
    tool_versions = collect_tool_versions()

    payload = {
        "task": "R50-T039",
        "target_file": "Maths/LiouvilleFunction.js",
        "symbol": "liouvilleFunction",
        "tool_versions": tool_versions,
        "preconditions": preconditions,
        "fixtures": fixtures,
        "experiment": experiment,
        "native_tests": native_tests,
    }
    RESULTS_FILE.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print(f"Preconditions verified: {len(preconditions)}")
    print(f"Fixture assertions passed: {len(fixtures)}")
    for s in experiment["sizes"]:
        print(
            f"Scaling {s['label']} (n={s['input_n']}): ops={s['trial_division_iterations']}, "
            f"median={s['median_ns']}ns, range={s['range_ns']}ns, correct={s['all_correct']}"
        )
    print(f"Native tests passed: {native_tests['test_count']} via `{native_tests['command']}`")
    print(f"Saved evidence to {RESULTS_FILE.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
