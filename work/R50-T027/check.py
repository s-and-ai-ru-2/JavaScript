#!/usr/bin/env python3
"""Run the documented heap example and repository's non-watch test script."""
from pathlib import Path
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = Path(__file__).resolve().parent
env = os.environ.copy()
env["PATH"] = "/Users/akshatbranding/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin:/Users/akshatbranding/.cache/codex-runtimes/codex-primary-runtime/dependencies/bin/fallback:" + env.get("PATH", "")
env["CI"] = "1"
with (EVIDENCE / "evidence.md").open("w", encoding="utf-8") as out:
    out.write("# R50-T027 check evidence\n\n")
    out.write("Fixtures: single input [1] => heap [1], extract 1; ordinary input [4, 3, 6, 1, 8, 2] => intermediate [1, 3, 6, 4], final [1, 3, 2, 4, 8, 6], extraction 1, remaining [2, 3, 6, 4, 8].\n")
    out.write("Preconditions: source lines 10-14 specify the public constructor and insert operation; line 39 establishes bubble-up ordering; lines 75-83 establish extract and sink-down behavior.\n")
    for label, command in (("Focused example", ["pnpm", "test", "--", "Data-Structures/Heap/test/BinaryHeap.test.js"]), ("Repository suite", ["pnpm", "test"])):
        out.write(f"\n## {label}\n\nCommand: `{' '.join(command)}`\n\n```text\n")
        out.flush()
        result = subprocess.run(command, cwd=ROOT, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        out.write("\n".join(result.stdout.splitlines()[-14:]) + "\n```\n")
        if result.returncode:
            sys.exit(result.returncode)
    out.write(f"\nTools: Node {subprocess.check_output(['node','--version'], cwd=ROOT, env=env, text=True).strip()}; pnpm {subprocess.check_output(['pnpm','--version'], cwd=ROOT, env=env, text=True).strip()}\n")
print("Documented example and full repository suite passed; see work/R50-T027/evidence.md")
