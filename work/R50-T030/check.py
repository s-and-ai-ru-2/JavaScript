#!/usr/bin/env python3
"""Run PermutationinString fixtures, mutation check and repository test script."""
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
    out.write("# R50-T030 check evidence\n\n")
    out.write("Fixtures: ('a','a') => true; ('ab','eidab') => true because the final length-two window is 'ab'. Source preconditions: function signature and length guard at lines 15-16; initial window counts at 21-24; sliding window and count update at 26-34, especially line 32.\n")
    for label, command in (("Focused fixtures", ["pnpm", "test", "--", "Dynamic-Programming/Sliding-Window/test/PermutationinString.test.js"]), ("Mutation experiment", ["node", "work/R50-T030/mutation-check.mjs"]), ("Repository suite", ["pnpm", "test"])):
        out.write(f"\n## {label}\n\nCommand: `{' '.join(command)}`\n\n```text\n")
        out.flush()
        result = subprocess.run(command, cwd=ROOT, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        out.write("\n".join(result.stdout.splitlines()[-18:]) + "\n```\n")
        if result.returncode:
            sys.exit(result.returncode)
    out.write(f"\nTools: Node {subprocess.check_output(['node','--version'], cwd=ROOT, env=env, text=True).strip()}; pnpm {subprocess.check_output(['pnpm','--version'], cwd=ROOT, env=env, text=True).strip()}\n")
print("Regression, mutation experiment and full repository suite passed; see work/R50-T030/evidence.md")
