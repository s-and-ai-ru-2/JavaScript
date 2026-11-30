#!/usr/bin/env python3
"""Focused runner for R50-T049. Exits non-zero if any step or assertion fails."""

import json
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TEST = "Data-Structures/Linked-List/test/AddTwoNumbers.test.js"
log = {"task": "R50-T049", "steps": []}


def run(cmd, cwd=ROOT):
    print("$", " ".join(cmd), flush=True)
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    print(p.stdout + p.stderr)
    log["steps"].append({"command": " ".join(cmd), "exit": p.returncode})
    return p


def save():
    text = json.dumps(log, indent=2) + "\n"
    (HERE / "results.json").write_text(text)
    subprocess.run(["npx", "--no-install", "prettier", "--write",
                    str(HERE / "results.json")],
                   cwd=ROOT, capture_output=True)


def require(ok, message):
    if not ok:
        log["status"] = "FAIL: " + message
        save()
        sys.exit(log["status"])


def vitest(label, args):
    """Run vitest and record the real test counts from its JSON report."""
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "report.json"
        p = run(args + ["--reporter=default", "--reporter=json",
                        "--outputFile.json=" + str(report)])
        require(report.exists(), label + ": no test report")
        data = json.loads(report.read_text())
    counts = {"total": data["numTotalTests"],
              "passed": data["numPassedTests"],
              "failed": data["numFailedTests"]}
    log[label] = counts
    require(p.returncode == 0, label + ": tests failed")
    require(counts["total"] > 0, label + ": zero tests ran")


log["tools"] = {
    "python": platform.python_version(),
    "node": run(["node", "--version"]).stdout.strip(),
    "npm": run(["npm", "--version"]).stdout.strip(),
}
require(run(["npm", "ci"]).returncode == 0, "npm ci failed")
vitest("focused_tests", ["npx", "vitest", "run", TEST])
p = run(["node", "work/R50-T049/benchmark.mjs"])
require(p.returncode == 0, "benchmark.mjs failed")
log["experiment"] = json.loads(p.stdout)
vitest("repository_tests", ["npm", "test", "--"])
log["status"] = "PASS"
save()
print("PASS", json.dumps(log["focused_tests"]),
      json.dumps(log["repository_tests"]))
