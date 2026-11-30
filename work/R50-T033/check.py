import datetime
import json
import math
import pathlib
import platform
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC_FILE = ROOT / "Maths" / "ExponentialFunction.js"
TEST_FILE = ROOT / "Maths" / "test" / "ExponentialFunction.test.js"
OUT_FILE = ROOT / "work" / "R50-T033" / "results.json"

SMALL_VALID_CASES = [
    (0, 0),
    (0, 1),
    (0, 5),
    (1, 0),
    (-1, 0),
    (1, 1),
    (1, 2),
    (1, 3),
    (1, 4),
    (1, 5),
    (2, 1),
    (2, 2),
    (2, 3),
    (2, 4),
    (-1, 3),
    (-2, 4),
    (0.5, 3),
    (1, 20),
    (2, 20),
    (-1, 20),
    (3, 25),
    (0.5, 20),
]


def independent_oracle(power: float, n: int) -> float:
    if n == 0:
        return 1.0
    return sum((power ** i) / math.factorial(i) for i in range(n))


def verify_source_preconditions() -> dict:
    lines = SRC_FILE.read_text(encoding="utf-8").splitlines()
    line_map = {}
    for idx, line in enumerate(lines, start=1):
        if "function exponentialFunction(" in line:
            line_map["export_signature"] = f"Maths/ExponentialFunction.js:{idx}"
        if "if (isNaN(power) || isNaN(n) || n < 0)" in line:
            line_map["input_validation_precondition"] = f"Maths/ExponentialFunction.js:{idx}"
        if "if (n === 0)" in line:
            line_map["zero_order_boundary"] = f"Maths/ExponentialFunction.js:{idx}"
        if "for (let i = 0; i < n; i++)" in line:
            line_map["taylor_partial_sum_loop"] = f"Maths/ExponentialFunction.js:{idx}"

    required = {
        "export_signature",
        "input_validation_precondition",
        "zero_order_boundary",
        "taylor_partial_sum_loop",
    }
    missing = required - set(line_map.keys())
    if missing:
        raise AssertionError(f"Missing expected source constructs: {sorted(missing)}")
    return line_map


def run_js_oracle_comparison() -> list:
    js_script = """
    import { exponentialFunction } from './Maths/ExponentialFunction.js';
    const cases = JSON.parse(process.argv[1]);
    const results = cases.map(([power, n]) => ({
      power,
      n,
      actual: exponentialFunction(power, n),
      type: typeof exponentialFunction(power, n)
    }));
    console.log(JSON.stringify(results));
    """
    proc = subprocess.run(
        ["node", "--input-type=module", "-e", js_script, json.dumps(SMALL_VALID_CASES)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    js_outputs = json.loads(proc.stdout.strip())
    verified = []
    for item in js_outputs:
        power = item["power"]
        n = item["n"]
        actual = item["actual"]
        expected = independent_oracle(power, n)
        if item["type"] != "number":
            raise AssertionError(f"Expected number return type for ({power}, {n}), got {item['type']}")
        if not math.isclose(actual, expected, rel_tol=1e-15, abs_tol=1e-15):
            raise AssertionError(f"Mismatch for ({power}, {n}): actual={actual} vs expected={expected}")
        verified.append(
            {
                "input": {"power": power, "n": n},
                "expected": expected,
                "actual": actual,
                "math_exp_reference": math.exp(power),
                "pass": True,
            }
        )
    return verified


def run_command(cmd: list[str]) -> str:
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if proc.returncode != 0:
        sys.stderr.write(proc.stdout)
        sys.stderr.write(proc.stderr)
        raise SystemExit(proc.returncode)
    return proc.stdout + "\n" + proc.stderr


def main() -> None:
    source_lines = verify_source_preconditions()
    case_results = run_js_oracle_comparison()

    focused_out = run_command(["npx", "vitest", "run", "Maths/test/ExponentialFunction.test.js"])
    native_out = run_command(["npm", "test"])

    clean_native = re.sub(r"\x1b\[[0-9;]*m", "", native_out)
    match = re.search(r"Tests\s+(\d+)\s+passed", clean_native)
    if not match:
        raise AssertionError("Could not parse passed test count from npm test output")
    passed_count = int(match.group(1))
    if passed_count <= 0:
        raise AssertionError(f"Expected positive test count, got {passed_count}")

    node_ver = subprocess.check_output(["node", "-v"], text=True).strip()
    npm_ver = subprocess.check_output(["npm", "-v"], text=True).strip()

    report = {
        "task": "R50-T033",
        "target_file": "Maths/ExponentialFunction.js",
        "test_file": "Maths/test/ExponentialFunction.test.js",
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "source_lines": source_lines,
        "preconditions": [
            {
                "name": "numeric_and_non_negative_order",
                "citation": source_lines["input_validation_precondition"],
                "rule": "isNaN(power) || isNaN(n) || n < 0 throws TypeError('Invalid Input')",
            },
            {
                "name": "zero_order_boundary",
                "citation": source_lines["zero_order_boundary"],
                "rule": "n === 0 returns 1 (smallest valid non-negative input pair is power=0, n=0)",
            },
        ],
        "enumerated_case_count": len(case_results),
        "case_results": case_results,
        "focused_test_command": "npx vitest run Maths/test/ExponentialFunction.test.js",
        "native_test_command": "npm test",
        "native_passed_tests": passed_count,
        "tool_versions": {
            "python": platform.python_version(),
            "node": node_ver,
            "npm": npm_ver,
        },
        "status": "PASS",
    }

    OUT_FILE.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
