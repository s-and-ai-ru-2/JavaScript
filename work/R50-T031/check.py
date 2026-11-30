import json
import re
import subprocess
import sys
from pathlib import Path

WORK_DIR = Path("work/R50-T031")
WORK_DIR.mkdir(parents=True, exist_ok=True)


def run_cmd(cmd):
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"FAILED: {' '.join(cmd)}\n{res.stdout}\n{res.stderr}", file=sys.stderr)
        sys.exit(res.returncode)
    return res.stdout, res.stderr


def main():
    node_ver = run_cmd(["node", "--version"])[0].strip()
    npm_ver = run_cmd(["npm", "--version"])[0].strip()
    py_ver = sys.version.split()[0]

    # 1. Run repository native test suite in non-watch mode
    test_cmd = ["npm", "test", "--", "--run", "Dynamic-Programming/tests/CoinChange.test.js"]
    stdout, stderr = run_cmd(test_cmd)
    combined_output = f"{stdout}\n{stderr}"

    match = re.search(r"(\d+)\s+passed", combined_output)
    passed_count = int(match.group(1)) if match else 0
    if passed_count <= 0:
        print(f"FAILED: Expected nonzero passed test count. Output:\n{combined_output}", file=sys.stderr)
        sys.exit(1)

    # 2. Verify explicit contract assertions & exact source line preconditions
    node_script = """
    import assert from 'node:assert/strict';
    import { change } from './Dynamic-Programming/CoinChange.js';

    const fixtures = [
      {
        case: 'smallest_valid_input',
        precondition_source: 'Dynamic-Programming/CoinChange.js:L14-L15 (new Array(amount + 1).fill(0) requires integer amount >= 0; combinations[0] = 1 base case)',
        input: { coins: [1], amount: 0 },
        expected: 1
      },
      {
        case: 'ordinary_input',
        precondition_source: 'Dynamic-Programming/CoinChange.js:L17-L22 (outer coins.length iteration & inner j = coins[i] DP accumulation)',
        input: { coins: [1, 2, 5], amount: 5 },
        expected: 4
      },
      {
        case: 'repeated_coin_boundary',
        precondition_source: 'Dynamic-Programming/CoinChange.js:L17-L20 (indexed coins[i] loop processes duplicate coin entries sequentially without deduplication or mutating coins)',
        input: { coins: [1, 1, 2], amount: 3 },
        expected: 6
      }
    ];

    const results = [];
    for (const item of fixtures) {
      const coinsSnapshot = [...item.input.coins];
      const actual = change(coinsSnapshot, item.input.amount);
      assert.strictEqual(actual, item.expected, `${item.case}: expected ${item.expected}, got ${actual}`);
      assert.deepStrictEqual(coinsSnapshot, item.input.coins, `${item.case}: input coins array mutated`);
      results.push({
        case: item.case,
        precondition_source: item.precondition_source,
        input: item.input,
        expected: item.expected,
        actual,
        input_mutated: false
      });
    }
    console.log(JSON.stringify(results, null, 2));
    """
    contract_stdout, _ = run_cmd(["node", "--input-type=module", "-e", node_script])
    contract_results = json.loads(contract_stdout.strip())

    evidence = {
        "task": "R50-T031",
        "student": "Ishan (2601010160)",
        "tool_versions": {
            "node": node_ver,
            "npm": npm_ver,
            "python3": py_ver
        },
        "native_test_command": " ".join(test_cmd),
        "native_tests_passed": passed_count,
        "contract_results": contract_results
    }

    (WORK_DIR / "results.json").write_text(json.dumps(evidence, indent=2) + "\n")
    print(f"PASS: {passed_count} native tests passed; evidence saved to work/R50-T031/results.json")


if __name__ == "__main__":
    main()
