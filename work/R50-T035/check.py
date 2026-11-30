import datetime
import json
import math
import pathlib
import platform
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC_FILE = ROOT / "Geometry" / "Circle.js"
TEST_FILE = ROOT / "Geometry" / "test" / "Circle.test.js"
OUT_FILE = ROOT / "work" / "R50-T035" / "results.json"


def verify_source_preconditions() -> dict:
    lines = SRC_FILE.read_text(encoding="utf-8").splitlines()
    line_map = {}
    for idx, line in enumerate(lines, start=1):
        if "export default class Circle" in line:
            line_map["class_declaration"] = f"Geometry/Circle.js:{idx}"
        if "constructor(radius)" in line:
            line_map["constructor_signature"] = f"Geometry/Circle.js:{idx}"
        if "this.radius = radius" in line:
            line_map["radius_assignment"] = f"Geometry/Circle.js:{idx}"
        if "perimeter = () =>" in line:
            line_map["perimeter_method"] = f"Geometry/Circle.js:{idx}"
        if "return this.radius * 2 * Math.PI" in line:
            line_map["perimeter_formula"] = f"Geometry/Circle.js:{idx}"
        if "area = () =>" in line:
            line_map["area_method"] = f"Geometry/Circle.js:{idx}"
        if "return Math.pow(this.radius, 2) * Math.PI" in line:
            line_map["area_formula"] = f"Geometry/Circle.js:{idx}"

    required = {
        "class_declaration",
        "constructor_signature",
        "radius_assignment",
        "perimeter_method",
        "perimeter_formula",
        "area_method",
        "area_formula",
    }
    missing = required - set(line_map.keys())
    if missing:
        raise AssertionError(f"Missing expected source constructs: {sorted(missing)}")
    return line_map


def run_repeatability_and_isolation_checks() -> dict:
    js_script = """
    import Circle from './Geometry/Circle.js';

    const fixtures = [
      { label: 'smallest_valid_zero', radius: 0, expectedPerimeter: 0, expectedArea: 0 },
      { label: 'ordinary_radius_3', radius: 3, expectedPerimeter: 6 * Math.PI, expectedArea: 9 * Math.PI },
      { label: 'ordinary_radius_5', radius: 5, expectedPerimeter: 10 * Math.PI, expectedArea: 25 * Math.PI }
    ];

    const records = [];
    for (const fx of fixtures) {
      // Run 1: fresh isolated instance
      const c1 = new Circle(fx.radius);
      const p1 = c1.perimeter();
      const a1 = c1.area();

      // Run 2: second fresh isolated instance
      const c2 = new Circle(fx.radius);
      const p2 = c2.perimeter();
      const a2 = c2.area();

      // Intervening valid input run
      const other = new Circle(42);
      const otherP = other.perimeter();
      const otherA = other.area();

      // Run 3: fresh instance after intervening run + re-query c1
      const c3 = new Circle(fx.radius);
      const p3 = c3.perimeter();
      const a3 = c3.area();
      const p1Again = c1.perimeter();
      const a1Again = c1.area();

      if (
        p1 !== fx.expectedPerimeter || a1 !== fx.expectedArea ||
        p2 !== p1 || a2 !== a1 ||
        p3 !== p1 || a3 !== a1 ||
        p1Again !== p1 || a1Again !== a1 ||
        c1.radius !== fx.radius ||
        otherP !== 84 * Math.PI || otherA !== 1764 * Math.PI
      ) {
        console.error(JSON.stringify({ error: 'REPEATABILITY_OR_ISOLATION_FAILURE', fixture: fx, p1, p2, p3, a1, a2, a3 }));
        process.exit(1);
      }

      records.push({
        label: fx.label,
        radius: fx.radius,
        expectedPerimeter: fx.expectedPerimeter,
        actualPerimeterRuns: [p1, p2, p3, p1Again],
        expectedArea: fx.expectedArea,
        actualAreaRuns: [a1, a2, a3, a1Again],
        radiusUnmutated: c1.radius === fx.radius,
        pass: true
      });
    }

    console.log(JSON.stringify({
      externalDependencies: [],
      fixturesVerified: records
    }));
    """
    proc = subprocess.run(
        ["node", "--input-type=module", "-e", js_script],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(proc.stdout.strip())


def run_command(cmd: list[str]) -> str:
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if proc.returncode != 0:
        sys.stderr.write(proc.stdout)
        sys.stderr.write(proc.stderr)
        raise SystemExit(proc.returncode)
    return proc.stdout + "\n" + proc.stderr


def main() -> None:
    source_lines = verify_source_preconditions()
    isolation_report = run_repeatability_and_isolation_checks()

    run_command(["npx", "vitest", "run", "Geometry/test/Circle.test.js"])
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
        "task": "R50-T035",
        "target_file": "Geometry/Circle.js",
        "test_file": "Geometry/test/Circle.test.js",
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "source_lines": source_lines,
        "preconditions": [
            {
                "name": "radius_field_storage",
                "citation": source_lines["radius_assignment"],
                "rule": "constructor(radius) stores this.radius = radius without external state; smallest valid non-negative radius is 0",
            },
            {
                "name": "pure_perimeter_computation",
                "citation": source_lines["perimeter_formula"],
                "rule": "perimeter() computes this.radius * 2 * Math.PI with no side effects or mutation",
            },
            {
                "name": "pure_area_computation",
                "citation": source_lines["area_formula"],
                "rule": "area() computes Math.pow(this.radius, 2) * Math.PI with no side effects or mutation",
            },
        ],
        "observable_external_dependencies": "None (pure arithmetic over this.radius and Math.PI)",
        "repeatability_and_isolation": isolation_report,
        "focused_test_command": "npx vitest run Geometry/test/Circle.test.js",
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
