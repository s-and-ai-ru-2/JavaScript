#!/usr/bin/env python3
"""Check Minesweeper fixtures, measure scaling, then run the full test script."""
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
    out.write("# R50-T029 check evidence\n\n")
    out.write("Fixtures: [[true]] => [[0]]; ordinary 3x3 board with mines at (0,0) and (1,1) => [[1,2,1],[2,1,1],[1,1,1]]. Preconditions: Search/Minesweeper.js:20-22 iterate rows and cells; lines 24-32 bound each cell's neighbor scan to at most 3x3 positions and exclude the cell itself at line 27.\n")
    for label, command in (("Focused fixtures", ["pnpm", "test", "--", "Search/test/Minesweeper.test.js"]), ("Scaling experiment", ["node", "work/R50-T029/benchmark.mjs"]), ("Repository suite", ["pnpm", "test"])):
        out.write(f"\n## {label}\n\nCommand: `{' '.join(command)}`\n\n```text\n")
        out.flush()
        result = subprocess.run(command, cwd=ROOT, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        captured = result.stdout.splitlines()
        if label != "Scaling experiment":
            captured = captured[-18:]
        out.write("\n".join(captured) + "\n```\n")
        if result.returncode:
            sys.exit(result.returncode)
    out.write(f"\nTools: Node {subprocess.check_output(['node','--version'], cwd=ROOT, env=env, text=True).strip()}; pnpm {subprocess.check_output(['pnpm','--version'], cwd=ROOT, env=env, text=True).strip()}\n")
print("Correctness, scaling experiment and full repository suite passed; see work/R50-T029/evidence.md")
