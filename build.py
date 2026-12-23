#!/usr/bin/env python3
"""Build and verify all SO-ARM1XX parametric SolidCraft parts and assemblies."""
from __future__ import annotations

import argparse
import concurrent.futures
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GROUPS = ["so101", "parallel_gripper", "open_source_leader_arm"]


def discover_scripts(groups: list[str], kind: str) -> list[Path]:
    scripts: list[Path] = []
    for g in groups:
        sdir = ROOT / g / "scripts"
        if not sdir.exists():
            continue
        for p in sorted(sdir.glob("*.py")):
            if p.name.startswith("_"):
                continue
            is_asm = p.name.startswith("assembly_")
            if (kind == "parts" and not is_asm) or (kind == "assemblies" and is_asm):
                scripts.append(p)
    return scripts


def run_one(script: Path, verify: bool) -> tuple[Path, int, str]:
    cmd = [sys.executable, str(script)]
    if verify:
        cmd.append("--verify")
    proc = subprocess.run(cmd, text=True, capture_output=True)
    out = (proc.stdout + proc.stderr).strip()
    return script, proc.returncode, out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--group", choices=GROUPS, action="append", help="Limit to group(s)")
    ap.add_argument("--verify", action="store_true", help="Run parameter rebuild & STEP comparison checks")
    ap.add_argument("--jobs", type=int, default=4, help="Parallel build workers")
    ap.add_argument("--parts-only", action="store_true")
    ap.add_argument("--assemblies-only", action="store_true")
    args = ap.parse_args()

    groups = args.group or GROUPS
    failures = 0

    for phase in ("parts", "assemblies"):
        if phase == "parts" and args.assemblies_only:
            continue
        if phase == "assemblies" and args.parts_only:
            continue
        scripts = discover_scripts(groups, phase)
        if not scripts:
            continue
        print(f"=== Building {len(scripts)} {phase} ===")
        # Run assemblies sequentially so composed assemblies (e.g. SO-101 + Parallel Gripper)
        # never race with sub-assembly saves.
        workers = 1 if phase == "assemblies" else args.jobs
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
            futs = [ex.submit(run_one, s, args.verify) for s in scripts]
            for f in concurrent.futures.as_completed(futs):
                script, rc, out = f.result()
                rel = script.relative_to(ROOT)
                if rc == 0:
                    print(out)
                else:
                    failures += 1
                    print(f"[FAIL] {rel} (rc={rc}):\n{out}")

    print(f"\nDone. Failures: {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
