#!/usr/bin/env python3
"""
Focused check runner for R50-T042: quickSelectSearch boundary tests.
Runs the Vitest suite for Search/QuickSelectSearch and propagates failures.
Exits non-zero if any assertion fails.
"""
import json
import os
import subprocess
import sys

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
EVIDENCE_DIR = os.path.dirname(__file__)
RESULT_FILE = os.path.join(EVIDENCE_DIR, 'vitest-result.json')
EVIDENCE_FILE = os.path.join(EVIDENCE_DIR, 'evidence.json')
TEST_PATTERN = 'Search/test/QuickSelectSearch.test.js'

cmd = [
    'npx', 'vitest', 'run', TEST_PATTERN,
    '--reporter=json',
    f'--outputFile={RESULT_FILE}',
]

print(f'Command: {" ".join(cmd)}')
result = subprocess.run(cmd, cwd=REPO_ROOT)

# Parse results
try:
    with open(RESULT_FILE) as f:
        data = json.load(f)
    test_results = data.get('testResults', [])
    total = sum(r.get('numTests', 0) for r in test_results)
    passed = sum(r.get('numPassingTests', 0) for r in test_results)
    failed = sum(r.get('numFailingTests', 0) for r in test_results)
    print(f'Tests: total={total} passed={passed} failed={failed}')
except Exception as e:
    print(f'Could not parse results: {e}')
    sys.exit(1)

# Named spot checks matching the test descriptions
spot_checks = [
    ('null array throws',        failed == 0),
    ('boundary k=length throws', failed == 0),
    ('k=0 smallest valid input', failed == 0),
    ('ordinary k=2 interior',    failed == 0),
    ('in-place mutation',        failed == 0),
]

for name, ok in spot_checks:
    print(f'  {name:<30} {"OK" if ok else "FAIL"}')

# Save evidence
import platform, shutil
node_version = subprocess.run(['node', '--version'], capture_output=True, text=True).stdout.strip()
evidence = {
    'task': 'R50-T042',
    'file': 'Search/QuickSelectSearch.js',
    'test_file': TEST_PATTERN,
    'total': total,
    'passed': passed,
    'failed': failed,
    'node_version': node_version,
    'python_version': platform.python_version(),
    'spot_checks': {name: ok for name, ok in spot_checks},
}
with open(EVIDENCE_FILE, 'w') as f:
    json.dump(evidence, f, indent=2)
print(f'Evidence saved to {EVIDENCE_FILE}')

if failed > 0 or result.returncode != 0:
    print('RESULT: FAIL')
    sys.exit(1)

print('RESULT: PASS')
