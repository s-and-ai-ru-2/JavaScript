#!/usr/bin/env python3
"""Focused invariant check runner for R50-T044."""

import json
import os
import platform
import subprocess


REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
EVIDENCE_DIR = os.path.dirname(__file__)
RESULT_FILE = os.path.join(EVIDENCE_DIR, "vitest-result.json")
EVIDENCE_FILE = os.path.join(EVIDENCE_DIR, "evidence.json")
TEST_PATTERN = "Conversions/test/MeterToFeetConversion.test.js"
SOURCE_FILE = os.path.join(REPO_ROOT, "Conversions", "MeterToFeetConversion.js")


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
failed = report.get("numFailedTests", 0)

fixtures = [
    {"feet": 0, "expectedMeters": 0},
    {"feet": 10, "expectedMeters": 3.048},
]
node_script = """
import { feetToMeter } from './Conversions/MeterToFeetConversion.js'
const fixtures = [{"feet":0,"expectedMeters":0},{"feet":10,"expectedMeters":3.048}]
let state = 0x5eed1234
const generated = []
for (let index = 0; index < 100; index++) {
  state = (Math.imul(state, 1664525) + 1013904223) >>> 0
  const feet = (state % 10001) / 10
  const meters = feetToMeter(feet)
  generated.push({
    feet,
    meters,
    observedRatio: feet === 0 ? null : meters / feet
  })
}
console.log(JSON.stringify({
  fixtures: fixtures.map(({feet, expectedMeters}) => ({
    feet,
    expectedMeters,
    actualMeters: feetToMeter(feet)
  })),
  generated
}))
"""
fixture_result = subprocess.run(
    ["node", "--input-type=module", "--eval", node_script],
    cwd=REPO_ROOT,
    capture_output=True,
    text=True,
)
fixture_data = json.loads(fixture_result.stdout)

mismatches = [
    item
    for item in fixture_data["fixtures"]
    if item["expectedMeters"] != item["actualMeters"]
]
generated_mismatches = [
    item
    for item in fixture_data["generated"]
    if item["feet"] != 0
    and abs(item["observedRatio"] - 0.3048) > 1e-12
]

native_command = "npm test -- --reporter=dot"
native_result = run(native_command.split())

with open(SOURCE_FILE, encoding="utf-8") as source_file:
    original_source = source_file.read()

mutated_source = original_source.replace(
    "return feet * 0.3048",
    "return feet * 0.305",
)
if mutated_source == original_source:
    raise RuntimeError("Could not prepare a mutation of the conversion constant")

try:
    with open(SOURCE_FILE, "w", encoding="utf-8") as source_file:
        source_file.write(mutated_source)
    mutation_result = run([
        "npm",
        "exec",
        "--",
        "vitest",
        "run",
        TEST_PATTERN,
        "--reporter=dot",
    ])
finally:
    with open(SOURCE_FILE, "w", encoding="utf-8") as source_file:
        source_file.write(original_source)

spot_checks = [
    ("smallest valid fixture 0 feet", any(
        item["feet"] == 0
        and item["expectedMeters"] == 0
        and item["actualMeters"] == 0
        for item in fixture_data["fixtures"]
    )),
    ("ordinary fixture 10 feet", any(
        item["feet"] == 10
        and item["expectedMeters"] == 3.048
        and item["actualMeters"] == 3.048
        for item in fixture_data["fixtures"]
    )),
    ("100 generated cases", len(fixture_data["generated"]) == 100),
    ("invariant holds", not generated_mismatches),
    ("all targeted assertions pass", failed == 0),
    ("mutation is detected", mutation_result.returncode != 0),
]

node_version = subprocess.run(
    ["node", "--version"], capture_output=True, text=True
).stdout.strip()
npm_version = subprocess.run(
    ["npm", "--version"], capture_output=True, text=True
).stdout.strip()

evidence = {
    "task": "R50-T044",
    "file": "Conversions/MeterToFeetConversion.js",
    "test_file": TEST_PATTERN,
    "target_command": " ".join(target_command),
    "target_exit_code": target_result.returncode,
    "native_test_command": native_command,
    "native_test_exit_code": native_result.returncode,
    "target_total": total,
    "target_passed": passed,
    "target_failed": failed,
    "fixtures": fixture_data["fixtures"],
    "generated_case_count": len(fixture_data["generated"]),
    "generated_mismatches": generated_mismatches,
    "mutation_command": "npm exec -- vitest run " + TEST_PATTERN,
    "mutation_exit_code": mutation_result.returncode,
    "source_preconditions": {
        "0": "Conversions/MeterToFeetConversion.js lines 13-14: 0 is a finite non-negative number and multiplication by 0.3048 returns 0",
        "10": "Conversions/MeterToFeetConversion.js lines 13-14: 10 is a finite non-negative number",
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
    or failed > 0
    or native_result.returncode != 0
    or mismatches
    or generated_mismatches
    or mutation_result.returncode == 0
):
    print("RESULT: FAIL")
    raise SystemExit(1)

print("RESULT: PASS")
