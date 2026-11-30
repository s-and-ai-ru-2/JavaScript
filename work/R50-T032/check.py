import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC_FILE = os.path.join(ROOT, "Maths", "DecimalIsolate.js")
TEST_FILE = os.path.join(ROOT, "Maths", "test", "DecimalIsolate.test.js")
OUT_FILE = os.path.join(os.path.dirname(__file__), "results.json")


def run_cmd(cmd):
    proc = subprocess.run(
        cmd, cwd=ROOT, capture_output=True, text=True, check=False
    )
    return {
        "command": " ".join(cmd),
        "returncode": proc.returncode,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
    }


def main():
    assert os.path.isfile(SRC_FILE), f"Missing source file: {SRC_FILE}"
    assert os.path.isfile(TEST_FILE), f"Missing test file: {TEST_FILE}"

    with open(SRC_FILE, "r", encoding="utf-8") as f:
        src_lines = f.read().splitlines()

    # Locate exact source lines establishing the contract and preconditions
    export_line = None
    regex_line = None
    sentinel_line = None
    for idx, line in enumerate(src_lines, start=1):
        if "export const decimalIsolate" in line:
            export_line = idx
        if r".replace(/^[-\d]+./" in line:
            regex_line = idx
        if "isNaN(answer) === true ? 0 : answer" in line:
            sentinel_line = idx

    assert export_line is not None, "Could not locate decimalIsolate export line"
    assert regex_line is not None, "Could not locate string coercion/regex line"
    assert sentinel_line is not None, "Could not locate NaN sentinel fallback line"

    boundary_table = [
        {
            "partition": "valid_boundary_smallest",
            "input": 0,
            "expected": 0,
            "source_citation": f"Maths/DecimalIsolate.js:{regex_line}-{sentinel_line}",
            "note": "Smallest non-negative valid input; coerced '0' parses to 0",
        },
        {
            "partition": "valid_interior_positive",
            "input": 12.34,
            "expected": 0.34,
            "source_citation": f"Maths/DecimalIsolate.js:{regex_line}",
            "note": "Ordinary positive decimal; leading digits and '.' replaced with '.'",
        },
        {
            "partition": "valid_interior_negative",
            "input": -12.34,
            "expected": 0.34,
            "source_citation": f"Maths/DecimalIsolate.js:{regex_line}",
            "note": "Negative decimal; '-' matched in [-\\d]+ returning unsigned fraction 0.34",
        },
        {
            "partition": "valid_interior_sub_unit",
            "input": 0.5,
            "expected": 0.5,
            "source_citation": f"Maths/DecimalIsolate.js:{regex_line}",
            "note": "Sub-unit decimal on (0, 1) interior",
        },
        {
            "partition": "sentinel_boundary_nan_fallback",
            "input": -5,
            "expected": 0,
            "source_citation": f"Maths/DecimalIsolate.js:{regex_line}-{sentinel_line}",
            "note": "'-5' becomes '.' -> parseFloat('.') is NaN -> sentinel 0",
        },
        {
            "partition": "sentinel_boundary_non_numeric",
            "input": "abc",
            "expected": 0,
            "source_citation": f"Maths/DecimalIsolate.js:{sentinel_line}",
            "note": "Non-numeric string parses to NaN -> sentinel 0",
        },
    ]

    # Verify literal assertions exist in Maths/test/DecimalIsolate.test.js
    with open(TEST_FILE, "r", encoding="utf-8") as f:
        test_content = f.read()

    required_literals = [
        "expect(decimalIsolate(0)).toBe(0)",
        "expect(decimalIsolate(12.34)).toBe(0.34)",
        "expect(decimalIsolate(-12.34)).toBe(0.34)",
        "expect(decimalIsolate(0.5)).toBe(0.5)",
        "expect(decimalIsolate(-5)).toBe(0)",
        "expect(decimalIsolate('abc')).toBe(0)",
    ]
    for lit in required_literals:
        assert lit in test_content, f"Missing required test assertion: {lit}"

    # Verify direct runtime outputs via Node ESM import
    node_eval = (
        "import('./Maths/DecimalIsolate.js').then(m => {"
        "const cases = [[0,0],[12.34,0.34],[-12.34,0.34],[0.5,0.5],[-5,0],['abc',0]];"
        "const out = cases.map(([inp, exp]) => ({input: inp, expected: exp, actual: m.decimalIsolate(inp), pass: Object.is(m.decimalIsolate(inp), exp)}));"
        "console.log(JSON.stringify(out));"
        "})"
    )
    node_res = run_cmd(["node", "-e", node_eval])
    assert node_res["returncode"] == 0, f"Node evaluation failed: {node_res['stderr']}"
    case_results = json.loads(node_res["stdout"].strip())
    for row in case_results:
        assert row["pass"], f"Assertion failed for {row}"

    # Run focused Vitest file in non-watch mode
    focused_test = run_cmd(["npx", "vitest", "run", "Maths/test/DecimalIsolate.test.js"])
    assert focused_test["returncode"] == 0, (
        f"Focused vitest failed:\n{focused_test['stdout']}\n{focused_test['stderr']}"
    )

    # Run native repository test script in non-watch mode (npm test)
    native_test = run_cmd(["npm", "test"])
    assert native_test["returncode"] == 0, (
        f"Native npm test failed:\n{native_test['stdout']}\n{native_test['stderr']}"
    )

    # Extract nonzero test count from vitest output
    clean_out = re.sub(r"\x1b\[[0-9;]*m", "", native_test["stdout"] + "\n" + native_test["stderr"])
    m = re.search(r"Tests\s+(\d+)\s+passed", clean_out)
    passed_tests = int(m.group(1)) if m else 0
    assert passed_tests > 0, f"Expected nonzero passed test count, got output:\n{clean_out[-1000:]}"

    node_ver = run_cmd(["node", "--version"])["stdout"].strip()
    npm_ver = run_cmd(["npm", "--version"])["stdout"].strip()
    py_ver = sys.version.split()[0]

    report = {
        "task": "R50-T032",
        "target_file": "Maths/DecimalIsolate.js",
        "test_file": "Maths/test/DecimalIsolate.test.js",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "source_lines": {
            "export_signature": f"Maths/DecimalIsolate.js:{export_line}",
            "coercion_and_regex": f"Maths/DecimalIsolate.js:{regex_line}",
            "nan_sentinel_guard": f"Maths/DecimalIsolate.js:{sentinel_line}",
        },
        "boundary_table": boundary_table,
        "case_results": case_results,
        "native_test_command": "npm test",
        "native_passed_tests": passed_tests,
        "focused_test_command": "npx vitest run Maths/test/DecimalIsolate.test.js",
        "tool_versions": {
            "python": py_ver,
            "node": node_ver,
            "npm": npm_ver,
        },
        "status": "PASS",
    }

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
