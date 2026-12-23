#!/usr/bin/env python3
"""Combined SO-101 Follower Arm + Parallel Gripper SolidCraft assembly."""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "so101" / "scripts"))
from sc_helpers import PartBuilder, run_cli, take_snapshot
from _so101_kinematics import (
    STS3215_STEP,
    T_to_mat12,
    compute_link_frames,
    insert_shared_arm,
    rpy_xyz_to_T,
)

GRIPPER_ASM = REPO_ROOT / "parallel_gripper" / "assemblies" / "parallel_gripper.sc"
DEFAULT_OUT = REPO_ROOT / "parallel_gripper" / "assemblies" / "so101_with_parallel_gripper.sc"


def build_assembly(include_servos: bool = True) -> PartBuilder:
    pb = PartBuilder("SO101_With_ParallelGripper_Assembly")
    frames = compute_link_frames({
        "shoulder_pan": 0.0,
        "shoulder_lift": -25.0,
        "elbow_flex": 35.0,
        "wrist_flex": 40.0,
        "wrist_roll": 0.0,
    })
    insert_shared_arm(pb, frames, include_servos=include_servos)

    # Mount ParallelGripper_Assembly onto SO-101 wrist_roll output horn (gripper_link origin).
    # In parallel_gripper.sc, CameraHolder's Ø21.5 wrist-flange bottom sits at (0, 0, -44.0) with
    # fingers pointing along +Z. Flipping 180 deg around X maps +Z_gripper -> -Z_gripper_link
    # (pointing forward away from wrist) and shifts Z_gripper=-44.0 to Z_gripper_link=0.0.
    T_mount = np.array([
        [1.0,  0.0,  0.0,   0.0],
        [0.0, -1.0,  0.0,   0.0],
        [0.0,  0.0, -1.0, -44.0],
        [0.0,  0.0,  0.0,   1.0],
    ], dtype=float)
    T_pg = frames["gripper_link"] @ T_mount
    pb.cmd("component.insert_design", {
        "path": str(GRIPPER_ASM),
        "name": "parallel_gripper",
        "matrix": T_to_mat12(T_pg),
    })

    # Optional 6th STS3215 servo inside the Parallel Gripper (in main_frame coords, center at (0, 12.5, -16.5))
    if include_servos and STS3215_STEP.exists():
        # In gripper STEP: servo spans X=[-12.37,12.36], Y=[-10.11,35.12], Z_ours=[-33.6, 2.1], horn at (0,0)
        # STS3215_03a.step spans X=[-22.7,22.7], Y=[-12.4,12.4], Z=[-19.4,20.2] (output shaft at X=+11.3?, Z=+20.2)
        T_servo_local = rpy_xyz_to_T((0.0, 0.0125, -0.0155), (0.0, 0.0, math.pi / 2))
        pb.cmd("file.insert_step", {
            "path": str(STS3215_STEP),
            "name": "servo_6_parallel_gripper",
            "matrix": T_to_mat12(T_pg @ T_servo_local),
        })

    return pb


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--no-servos", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--snapshot", type=Path, default=None)
    args = ap.parse_args()

    pb = build_assembly(include_servos=not args.no_servos)
    res = pb.build(args.save, param_check="off")
    print(f"[OK] SO101_With_ParallelGripper_Assembly -> {args.save} | bodies={res.get('body_count')} vol={res['total']['volume_mm3']:.1f} mm3")

    if args.verify:
        proc = run_cli([
            "exec", "--in", str(args.save), "inspect.interference",
            json.dumps({
                "bodies": ["Wrist_Roll_Pitch"],
                "against": ["CameraHolder", "MainFrame", "Clamp", "Clamp (2)"],
            }),
        ])
        intf = json.loads(proc.stdout)
        print(f"  [INTERFERENCE wrist-to-gripper] count={intf.get('count')} unchecked={len(intf.get('unchecked', []))}")
        for x in intf.get("interferences", [])[:10]:
            print(f"    {x['a']} <-> {x['b']} vol={x['volume_mm3']:.2f} mm3")
    if args.snapshot:
        take_snapshot(args.save, args.snapshot, view="iso", width=960, height=720)


if __name__ == "__main__":
    main()
