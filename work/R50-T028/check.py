#!/usr/bin/env python3
"""Run connected-component empty-result fixtures and the repository test script."""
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
    out.write("# R50-T028 check evidence\n\n")
    out.write("Empty fixture: new graph => []; follow-up input with edge (1,2) and isolated node 3 => ['1','3']. Ordinary input with edges (1,2), (3,4), (3,5) => ['1','3'].\n")
    out.write("Preconditions: constructor initializes connections at Graphs/ConnectedComponents.js:3-5; connectedComponents iterates nodes at lines 47-51 and returns the result at line 52. addEdge creates absent nodes at lines 14-19.\n")
    for label, command in (("Focused fixtures", ["pnpm", "test", "--", "Graphs/test/ConnectedComponents.test.js"]), ("Repository suite", ["pnpm", "test"])):
        out.write(f"\n## {label}\n\nCommand: `{' '.join(command)}`\n\n```text\n")
        out.flush()
        result = subprocess.run(command, cwd=ROOT, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        out.write("\n".join(result.stdout.splitlines()[-14:]) + "\n```\n")
        if result.returncode:
            sys.exit(result.returncode)
    out.write(f"\nTools: Node {subprocess.check_output(['node','--version'], cwd=ROOT, env=env, text=True).strip()}; pnpm {subprocess.check_output(['pnpm','--version'], cwd=ROOT, env=env, text=True).strip()}\n")
print("Empty-result fixture and full repository suite passed; see work/R50-T028/evidence.md")
