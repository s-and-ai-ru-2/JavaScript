#!/usr/bin/env python3
"""Run task fixtures and the repository's non-watch test script."""
from pathlib import Path
import json
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = Path(__file__).resolve().parent
node_bin = "/Users/akshatbranding/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin"
pnpm_bin = "/Users/akshatbranding/.cache/codex-runtimes/codex-primary-runtime/dependencies/bin/fallback"
env = os.environ.copy()
env["PATH"] = f"{node_bin}:{pnpm_bin}:" + env.get("PATH", "")
env["CI"] = "1"
with (EVIDENCE / "evidence.md").open("w", encoding="utf-8") as out:
    out.write("# R50-T026 check evidence\n\n")
    out.write("Fixtures: (a=2, n=0, m=17) => 1; (a=2, n=10, m=17) => 4.\n")
    out.write("Independent calculations: 2^0 = 1; 2^10 = 1024 = 4 (mod 17).\n")
    out.write("Preconditions: source line 10 establishes n === 0; lines 12-15 establish the positive even-exponent branch.\n")
    for label, command in (
        ("Focused fixture", ["pnpm", "test", "--", "Maths/test/ModularBinaryExponentiationRecursive.test.js"]),
        ("Repository suite", ["pnpm", "test"]),
    ):
        out.write(f"\n## {label}\n\nCommand: `{' '.join(command)}`\n\n```text\n")
        out.flush()
        result = subprocess.run(command, cwd=ROOT, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        out.write("\n".join(result.stdout.splitlines()[-14:]) + "\n```\n")
        if result.returncode:
            sys.exit(result.returncode)
    versions = subprocess.check_output(["node", "--version"], cwd=ROOT, env=env, text=True).strip()
    out.write(f"\nTools: Node {versions}; pnpm {subprocess.check_output(['pnpm','--version'], cwd=ROOT, env=env, text=True).strip()}\n")
print("Task fixture and full repository suite passed; see work/R50-T026/evidence.md")
