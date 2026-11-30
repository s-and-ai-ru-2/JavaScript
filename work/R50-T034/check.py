import datetime
import json
import pathlib
import platform
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC_FILE = ROOT / "Conversions" / "OctToDecimal.js"
TEST_FILE = ROOT / "Conversions" / "test" / "OctToDecimal.test.js"
OUT_FILE = ROOT / "work" / "R50-T034" / "results.json"
SEED = 2601010160
CASE_COUNT = 120


def verify_source_preconditions() -> dict:
    lines = SRC_FILE.read_text(encoding="utf-8").splitlines()
    line_map = {}
    for idx, line in enumerate(lines, start=1):
        if "function octalToDecimal(" in line:
            line_map["function_signature"] = f"Conversions/OctToDecimal.js:{idx}"
        if "let dec = 0" in line:
            line_map["zero_accumulator_init"] = f"Conversions/OctToDecimal.js:{idx}"
        if "while (num > 0)" in line:
            line_map["positive_domain_loop_guard"] = f"Conversions/OctToDecimal.js:{idx}"
        if "const r = num % 10" in line:
            line_map["least_significant_digit_extract"] = f"Conversions/OctToDecimal.js:{idx}"
        if "base = base * 8" in line:
            line_map["radix_eight_weight_step"] = f"Conversions/OctToDecimal.js:{idx}"
        if "return dec" in line:
            line_map["return_statement"] = f"Conversions/OctToDecimal.js:{idx}"

    required = {
        "function_signature",
        "zero_accumulator_init",
        "positive_domain_loop_guard",
        "least_significant_digit_extract",
        "radix_eight_weight_step",
        "return_statement",
    }
    missing = required - set(line_map.keys())
    if missing:
        raise AssertionError(f"Missing expected source constructs: {sorted(missing)}")
    return line_map


def run_property_check_on_module(module_path: pathlib.Path) -> dict:
    js_harness = """
    import { pathToFileURL } from 'node:url';
    const mod = await import(pathToFileURL(process.argv[1]).href);
    const { octalToDecimal } = mod;
    const seed = Number(process.argv[2]);
    const count = Number(process.argv[3]);

    function createSeededGenerator(s) {
      let state = s >>> 0;
      return function nextUint32() {
        state = (state + 0x6d2b79f5) >>> 0;
        let t = Math.imul(state ^ (state >>> 15), 1 | state);
        t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
      };
    }

    const rand = createSeededGenerator(seed);
    const cases = [0, 1, 7, 10, 56, 77, 100, 2365];
    while (cases.length < count) {
      const length = 1 + Math.floor(rand() * 10);
      let decimalEncodedOctal = 0;
      for (let i = 0; i < length; i++) {
        const digit = Math.floor(rand() * 8);
        decimalEncodedOctal = decimalEncodedOctal * 10 + digit;
      }
      cases.push(decimalEncodedOctal);
    }

    const sampleRecords = [];
    for (let idx = 0; idx < cases.length; idx++) {
      const x = cases[idx];
      const actual = octalToDecimal(x);
      const expected = parseInt(String(x), 8);
      const roundTrip = actual.toString(8);
      const head = Math.floor(x / 10);
      const tail = x % 10;
      const hornerExpected = 8 * octalToDecimal(head) + tail;

      if (typeof actual !== 'number' || actual !== expected || roundTrip !== String(x) || actual !== hornerExpected) {
        console.error(JSON.stringify({
          error: 'INVARIANT_VIOLATION',
          input: x,
          expected,
          actual,
          roundTrip,
          hornerExpected
        }));
        process.exit(1);
      }

      if (idx < 12) {
        sampleRecords.append?.();
        sampleRecords.push({
          input: x,
          expected,
          actual,
          roundTripOctalString: roundTrip,
          hornerCheck: hornerExpected,
          pass: true
        });
      }
    }

    console.log(JSON.stringify({
      seed,
      generatedCount: cases.length,
      sampleRecords
    }));
    """
    proc = subprocess.run(
        ["node", "--input-type=module", "-e", js_harness, str(module_path), str(SEED), str(CASE_COUNT)],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or proc.stdout.strip())
    return json.loads(proc.stdout.strip())


def verify_mutation_catches_broken_invariant() -> dict:
    original_code = SRC_FILE.read_text(encoding="utf-8")
    broken_code = original_code.replace("base = base * 8", "base = base * 7", 1)
    if broken_code == original_code:
        raise AssertionError("Failed to inject mutation into temporary copy")

    with tempfile.TemporaryDirectory() as tmpdir:
        mutated_file = pathlib.Path(tmpdir) / "OctToDecimal.broken.mjs"
        mutated_file.write_text(broken_code, encoding="utf-8")
        try:
            run_property_check_on_module(mutated_file)
        except RuntimeError as exc:
            failure_payload = json.loads(str(exc))
            return {
                "mutation": "base = base * 8 -> base = base * 7",
                "detected_failure": True,
                "counterexample": failure_payload,
            }

    raise AssertionError("Invariant check unexpectedly passed on mutated implementation!")


def run_command(cmd: list[str]) -> str:
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if proc.returncode != 0:
        sys.stderr.write(proc.stdout)
        sys.stderr.write(proc.stderr)
        raise SystemExit(proc.returncode)
    return proc.stdout + "\n" + proc.stderr


def main() -> None:
    source_lines = verify_source_preconditions()
    property_summary = run_property_check_on_module(SRC_FILE)
    mutation_verification = verify_mutation_catches_broken_invariant()

    run_command(["npx", "vitest", "run", "Conversions/test/OctToDecimal.test.js"])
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
        "task": "R50-T034",
        "target_file": "Conversions/OctToDecimal.js",
        "test_file": "Conversions/test/OctToDecimal.test.js",
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "source_lines": source_lines,
        "preconditions": [
            {
                "name": "zero_and_non_negative_boundary",
                "citation": source_lines["positive_domain_loop_guard"],
                "rule": "while (num > 0) skips num === 0 and returns dec = 0 (smallest valid input)",
            },
            {
                "name": "base_8_positional_expansion",
                "citation": source_lines["radix_eight_weight_step"],
                "rule": "extracts decimal digit r = num % 10 and accumulates r * 8^k for octal digits 0..7",
            },
        ],
        "invariants": [
            "Base-8 round-trip identity: octalToDecimal(x).toString(8) === String(x) and octalToDecimal(x) === parseInt(String(x), 8)",
            "Horner digit-append homomorphism: octalToDecimal(10 * x + d) === 8 * octalToDecimal(x) + d for d in 0..7",
            "Pure determinism: equal primitive inputs yield identical number results without external mutation",
        ],
        "property_check": property_summary,
        "mutation_verification": mutation_verification,
        "focused_test_command": "npx vitest run Conversions/test/OctToDecimal.test.js",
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
