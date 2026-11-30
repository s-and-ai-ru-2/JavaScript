#!/usr/bin/env python3
"""Focused repeatability check runner for R50-T045."""

import json
import os
import platform
import subprocess


REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
EVIDENCE_DIR = os.path.dirname(__file__)
RESULT_FILE = os.path.join(EVIDENCE_DIR, "vitest-result.json")
EVIDENCE_FILE = os.path.join(EVIDENCE_DIR, "evidence.json")
TEST_PATTERN = "String/test/CheckRearrangePalindrome.test.js"


def run(command):
    return subprocess.run(command, cwd=REPO_ROOT)


target_command = [
    "npm",
    "exec",
    "--",
    "vitest",
    "run",
    TEST_PATTERN,
    "--reporter=json",
    f"--outputFile={RESULT_FILE}",
]
target_result = run(target_command)

with open(RESULT_FILE, encoding="utf-8") as report_file:
    report = json.load(report_file)

total = report.get("numTotalTests", 0)
passed = report.get("numPassedTests", 0)
failed = report.get("numFailingTests", report.get("numFailedTests", 0))

node_script = r"""
import { palindromeRearranging } from './String/CheckRearrangePalindrome.js'
const fixtures = [
  ['', 'Empty string'],
  ['a', true],
  ['aba', true],
  ['ab', false],
  ['abba', true]
]
const runFixture = () => fixtures.map(([input]) => palindromeRearranging(input))
const firstRun = runFixture()
palindromeRearranging('xxyy')
const isolatedRun = runFixture()
const afterAnotherInput = runFixture()
console.log(JSON.stringify({
  fixtures: fixtures.map(([input, expected]) => ({
    input,
    expected,
    actual: palindromeRearranging(input)
  })),
  firstRun,
  isolatedRun,
  afterAnotherInput
}))
"""
fresh_result = subprocess.run(
    ["node", "--input-type=module", "--eval", node_script],
    cwd=REPO_ROOT,
    capture_output=True,
    text=True,
)
fixture_data = json.loads(fresh_result.stdout)

mismatches = [
    item
    for item in fixture_data["fixtures"]
    if item["expected"] != item["actual"]
]

native_command = "npm test -- --reporter=dot"
native_result = run(native_command.split())

first_expected = ["Empty string", True, True, False, True]
spot_checks = [
    ("five required fixtures", len(fixture_data["fixtures"]) == 5),
    ("literal fixture results", not mismatches),
    ("first fresh run repeatable", fixture_data["firstRun"] == first_expected),
    ("second isolated run repeatable", fixture_data["isolatedRun"] == first_expected),
    (
        "later run unaffected by another input",
        fixture_data["afterAnotherInput"] == first_expected,
    ),
    ("all targeted assertions pass", failed == 0),
]

node_version = subprocess.run(
    ["node", "--version"], capture_output=True, text=True
).stdout.strip()
npm_version = subprocess.run(
    ["npm", "--version"], capture_output=True, text=True
).stdout.strip()

evidence = {
    "task": "R50-T045",
    "file": "String/CheckRearrangePalindrome.js",
    "test_file": TEST_PATTERN,
    "target_command": " ".join(target_command),
    "target_exit_code": target_result.returncode,
    "native_test_command": native_command,
    "native_test_exit_code": native_result.returncode,
    "target_total": total,
    "target_passed": passed,
    "target_failed": failed,
    "fixtures": fixture_data["fixtures"],
    "first_fresh_run": fixture_data["firstRun"],
    "second_isolated_run": fixture_data["isolatedRun"],
    "run_after_another_input": fixture_data["afterAnotherInput"],
    "fixture_mismatches": mismatches,
    "normalization": "none; exact characters and case are significant",
    "observable_dependencies": "none; the function is pure",
    "source_preconditions": {
        "": "String/CheckRearrangePalindrome.js lines 19-20: empty strings return 'Empty string'",
        "a": "String/CheckRearrangePalindrome.js lines 23-31: one odd character count permits rearrangement",
        "aba": "String/CheckRearrangePalindrome.js lines 23-31: character counts yield one odd count",
        "ab": "String/CheckRearrangePalindrome.js lines 23-31: character counts yield two odd counts",
        "abba": "String/CheckRearrangePalindrome.js lines 23-31: all character counts are even",
    },
    "node_version": node_version,
    "npm_version": npm_version,
    "python_version": platform.python_version(),
    "platform": platform.platform(),
    "spot_checks": {name: ok for name, ok in spot_checks},
}

with open(EVIDENCE_FILE, "w", encoding="utf-8") as evidence_file:
    json.dump(evidence, evidence_file, indent=2)

print(f"Tests: total={total} passed={passed} failed={failed}")
for name, ok in spot_checks:
    print(f"{name}: {'OK' if ok else 'FAIL'}")
print(f"Evidence saved to {EVIDENCE_FILE}")

if (
    target_result.returncode != 0
    or failed != 0
    or native_result.returncode != 0
    or mismatches
    or fixture_data["firstRun"] != first_expected
    or fixture_data["isolatedRun"] != first_expected
    or fixture_data["afterAnotherInput"] != first_expected
):
    print("RESULT: FAIL")
    raise SystemExit(1)

print("RESULT: PASS")
