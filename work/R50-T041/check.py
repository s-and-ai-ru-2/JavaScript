#!/usr/bin/env python3
"""Check runner for R50-T041: ReverseSinglyLinkedList contract tests.

Runs the repo test file with vitest (non-watch), then independently runs the
source on the fixtures and compares expected vs actual. Saves evidence to
work/R50-T041/evidence.json. Exits non-zero if anything fails.
"""
import json
import platform
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
TEST_FILE = "Data-Structures/Linked-List/test/ReverseSinglyLinkedList.test.js"
RESULT_JSON = HERE / "vitest-result.json"
PROBE = HERE / "probe.mjs"

INPUTS = {
    "ordinary": ["A", "B", "C"],
    "empty": None,
    "single": ["A"],
    "repeated": [1, 1, 2],
}

EXPECTED = {
    "ordinary": {
        "values": ["C", "B", "A"],
        "headIsC": True,
        "cNextIsB": True,
        "bNextIsA": True,
        "aNextIsNull": True,
    },
    "empty": {"returnsNull": True},
    "single": {"values": ["A"], "headIsA": True, "aNextIsNull": True},
    "repeated": {
        "values": [2, 1, 1],
        "headIsThird": True,
        "thirdNextIsSecond": True,
        "secondNextIsFirst": True,
        "firstNextIsNull": True,
    },
}

PROBE_SOURCE = r"""
import { ReverseSinglyLinkedList } from '../../Data-Structures/Linked-List/ReverseSinglyLinkedList.js'

const build = (values) => {
  const nodes = values.map((data) => ({ data, next: null }))
  nodes.forEach((node, i) => {
    node.next = nodes[i + 1] || null
  })
  return nodes
}

const walk = (head) => {
  const out = []
  for (let i = 0; head && i < 100; i++) {
    out.push(head.data)
    head = head.next
  }
  return out
}

const solver = new ReverseSinglyLinkedList()
const results = {}

{
  const [a, b, c] = build(['A', 'B', 'C'])
  const head = solver.solution(a)
  results.ordinary = {
    values: walk(head),
    headIsC: head === c,
    cNextIsB: c.next === b,
    bNextIsA: b.next === a,
    aNextIsNull: a.next === null
  }
}

results.empty = { returnsNull: solver.solution(null) === null }

{
  const [a] = build(['A'])
  const head = solver.solution(a)
  results.single = {
    values: walk(head),
    headIsA: head === a,
    aNextIsNull: a.next === null
  }
}

{
  const [first, second, third] = build([1, 1, 2])
  const head = solver.solution(first)
  results.repeated = {
    values: walk(head),
    headIsThird: head === third,
    thirdNextIsSecond: third.next === second,
    secondNextIsFirst: second.next === first,
    firstNextIsNull: first.next === null
  }
}

console.log(JSON.stringify(results))
"""


def run(cmd):
    return subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)


def version(cmd):
    try:
        return run(cmd).stdout.strip()
    except OSError as err:
        return "unavailable: " + str(err)


def main():
    failures = []
    evidence = {}

    evidence["tool_versions"] = {
        "node": version(["node", "-v"]),
        "npm": version(["npm", "-v"]),
        "vitest": version(["npx", "vitest", "--version"]),
        "python": platform.python_version(),
    }

    if not (REPO / "node_modules").exists():
        print("node_modules missing, running npm ci ...")
        install = run(["npm", "ci"])
        evidence["install_command"] = "npm ci"
        if install.returncode != 0:
            failures.append("npm ci failed")

    # Part 1: the repository test file, non-watch mode
    cmd = [
        "npx", "vitest", "run", TEST_FILE,
        "--reporter=json", "--outputFile=" + str(RESULT_JSON),
    ]
    evidence["test_command"] = " ".join(cmd)
    proc = run(cmd)
    evidence["test_exit_code"] = proc.returncode
    if proc.returncode != 0:
        failures.append("vitest exited with code " + str(proc.returncode))

    try:
        data = json.loads(RESULT_JSON.read_text())
        total = data["numTotalTests"]
        passed = data["numPassedTests"]
        failed = data["numFailedTests"]
    except (OSError, KeyError, ValueError) as err:
        total = passed = failed = 0
        failures.append("could not read vitest result: " + str(err))
    evidence["tests"] = {"total": total, "passed": passed, "failed": failed}
    if total == 0:
        failures.append("zero tests were run")
    if failed != 0:
        failures.append(str(failed) + " test(s) failed")

    # Part 2: independent expected-vs-actual on the fixtures
    PROBE.write_text(PROBE_SOURCE)
    probe = run(["node", str(PROBE)])
    actual = {}
    if probe.returncode != 0:
        failures.append("probe failed: " + probe.stderr.strip())
    else:
        actual = json.loads(probe.stdout)

    comparison = {}
    for case, expected in EXPECTED.items():
        got = actual.get(case)
        ok = got == expected
        comparison[case] = {
            "input": INPUTS[case],
            "expected": expected,
            "actual": got,
            "match": ok,
        }
        if not ok:
            failures.append("fixture '" + case + "' mismatch")
    evidence["fixtures"] = comparison

    evidence["result"] = "FAIL" if failures else "PASS"
    evidence["failures"] = failures
    (HERE / "evidence.json").write_text(json.dumps(evidence, indent=2) + "\n")

    print("Command:", evidence["test_command"])
    print("Tests: total={} passed={} failed={}".format(total, passed, failed))
    for case, info in comparison.items():
        print("  {:9} {}".format(case, "OK" if info["match"] else "MISMATCH"))
    print("Evidence saved to work/R50-T041/evidence.json")
    print("RESULT:", evidence["result"])
    for failure in failures:
        print(" -", failure)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
