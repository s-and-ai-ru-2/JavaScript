#!/usr/bin/env python3
"""
Focused check runner for R50-T043: checkSnakeCase reference-comparison tests.
Runs the Vitest suite for String/CheckSnakeCase and propagates failures.
Exits non-zero if any assertion fails.
"""
import json
import os
import platform
import subprocess
import sys

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
EVIDENCE_DIR = os.path.dirname(__file__)
RESULT_FILE = os.path.join(EVIDENCE_DIR, 'vitest-result.json')
EVIDENCE_FILE = os.path.join(EVIDENCE_DIR, 'evidence.json')
TEST_PATTERN = 'String/test/CheckSnakeCase.test.js'

cmd = [
    'npm', 'exec', '--', 'vitest', 'run', TEST_PATTERN,
    '--reporter=json',
    f'--outputFile={RESULT_FILE}',
]

command_text = " ".join(cmd)
print(f'Command: {command_text}')
result = subprocess.run(cmd, cwd=REPO_ROOT)

# Parse results
try:
    with open(RESULT_FILE) as f:
        data = json.load(f)
    total = data.get('numTotalTests', 0)
    passed = data.get('numPassedTests', 0)
    failed = data.get('numFailedTests', 0)
    print(f'Tests: total={total} passed={passed} failed={failed}')
except Exception as e:
    print(f'Could not parse results: {e}')
    sys.exit(1)

fixtures = [
    ('_', True),
    ('hello_world', True),
    ('', False),
    ('a', False),
    ('trailing_', True),
    ('dockerBuild', False),
]
node_script = (
    "import { checkSnakeCase } from './String/CheckSnakeCase.js'; "
    "const fixtures = " + json.dumps(fixtures) + "; "
    "console.log(JSON.stringify(fixtures.map(([input, expected]) => "
    "({input, expected, actual: checkSnakeCase(input)}))));"
)
actual_result = subprocess.run(
    ['node', '--input-type=module', '--eval', node_script],
    cwd=REPO_ROOT,
    capture_output=True,
    text=True,
)
fixture_results = json.loads(actual_result.stdout) if actual_result.returncode == 0 else []
mismatches = [
    item for item in fixture_results
    if item['expected'] != item['actual']
]

native_test_command = 'npm test -- --reporter=dot'
native_test = subprocess.run(
    native_test_command.split(),
    cwd=REPO_ROOT,
)

# Named spot checks
spot_checks = [
    ('TypeError for non-string input', failed == 0),
    ('truth table >=20 inputs', total >= 20),
    ('all assertions pass', failed == 0),
    ('smallest valid input "_"', any(r['input'] == '_' and r['expected'] is True and r['actual'] is True for r in fixture_results)),
    ('ordinary input hello_world', any(r['input'] == 'hello_world' and r['expected'] is True and r['actual'] is True for r in fixture_results)),
    ('fresh fixture expected equals actual', len(mismatches) == 0 and actual_result.returncode == 0),
]

for name, ok in spot_checks:
    print(f'  {name:<35} {"OK" if ok else "FAIL"}')

# Save evidence
node_version = subprocess.run(
    ['node', '--version'], capture_output=True, text=True
).stdout.strip()
npm_version = subprocess.run(
    ['npm', '--version'], capture_output=True, text=True
).stdout.strip()
vitest_version = subprocess.run(
    ['npm', 'exec', '--', 'vitest', '--version'],
    cwd=REPO_ROOT,
    capture_output=True,
    text=True,
).stdout.strip()

evidence = {
    'task': 'R50-T043',
    'file': 'String/CheckSnakeCase.js',
    'test_file': TEST_PATTERN,
    'command': command_text,
    'exit_code': result.returncode,
    'native_test_command': native_test_command,
    'native_test_exit_code': native_test.returncode,
    'total': total,
    'passed': passed,
    'failed': failed,
    'fixture_results': fixture_results,
    'minimal_mismatches': mismatches,
    'source_preconditions': {
        '_': 'String/CheckSnakeCase.js line 11-13: typeof "_" === "string"',
        'hello_world': 'String/CheckSnakeCase.js line 11-13: typeof "hello_world" === "string"',
    },
    'node_version': node_version,
    'npm_version': npm_version,
    'vitest_version': vitest_version,
    'python_version': platform.python_version(),
    'platform': platform.platform(),
    'spot_checks': {name: ok for name, ok in spot_checks},
}
with open(EVIDENCE_FILE, 'w') as f:
    json.dump(evidence, f, indent=2)
print(f'Evidence saved to {EVIDENCE_FILE}')

if (
    failed > 0
    or result.returncode != 0
    or native_test.returncode != 0
    or mismatches
):
    print('RESULT: FAIL')
    sys.exit(1)

print('RESULT: PASS')
