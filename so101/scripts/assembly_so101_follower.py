#!/usr/bin/env python3
"""Full SO-101 Follower Arm SolidCraft assembly (11 printed parts + 6 STS3215 servos)."""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[1]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(SCRIPT_DIR))
from sc_helpers import PartBuilder, run_cli, take_snapshot
from _so101_kinematics import (
    GRIPPER_SERVO,
    SO101_PARTS,
    STS3215_STEP,
    T_to_mat12,
    compute_link_frames,
    insert_shared_arm,
    rpy_xyz_to_T,
)

DEFAULT_OUT = REPO_ROOT / "so101" / "assemblies" / "so101_follower.sc"


def build_assembly(include_servos: bool = True) -> PartBuilder:
    pb = PartBuilder("SO101_Follower_Assembly")
    # Clean ready-to-work pose matching SO-101 showcase posture
    frames = compute_link_frames({
        "shoulder_pan": 0.0,
        "shoulder_lift": -25.0,
        "elbow_flex": 35.0,
        "wrist_flex": 40.0,
        "wrist_roll": 0.0,
        "gripper": 20.0,
    })
    insert_shared_arm(pb, frames, include_servos=include_servos)

    # Follower-specific end-effector: Wrist Roll Follower + Moving Jaw + Servo 6
    T_wrf = frames["gripper_link"] @ rpy_xyz_to_T((0.0, -0.000218214, 0.000949706), (-math.pi, 0.0, 0.0))
    pb.cmd("component.insert_design", {
        "path": str(SO101_PARTS / "wrist_roll_follower.sc"),
        "name": "wrist_roll_follower",
        "matrix": T_to_mat12(T_wrf),
    })

    T_jaw = frames["jaw_link"] @ rpy_xyz_to_T((0.0, 0.0, 0.0189), (0.0, 0.0, 0.0))
    pb.cmd("component.insert_design", {
        "path": str(SO101_PARTS / "moving_jaw.sc"),
        "name": "moving_jaw",
        "matrix": T_to_mat12(T_jaw),
    })

    if include_servos and STS3215_STEP.exists():
        occ_name, link, xyz, rpy = GRIPPER_SERVO
        T_s6 = frames[link] @ rpy_xyz_to_T(xyz, rpy)
        pb.cmd("file.insert_step", {
            "path": str(STS3215_STEP),
            "name": occ_name,
            "matrix": T_to_mat12(T_s6),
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
    print(f"[OK] SO101_Follower_Assembly -> {args.save} | bodies={res.get('body_count')} vol={res['total']['volume_mm3']:.1f} mm3")

    if args.verify:
        proc = run_cli([
            "exec", "--in", str(args.save), "inspect.interference",
            json.dumps({
                "bodies": ["Base", "Upper_arm", "Under_arm", "Moving_Jaw_SO101"],
                "against": ["Base", "Base_motor_holder", "Rotation_Pitch", "Upper_arm", "Under_arm", "Wrist_Roll_Pitch", "Wrist_Roll_Follower_SO101", "Moving_Jaw_SO101"],
            }),
        ])
        intf = json.loads(proc.stdout)
        print(f"  [INTERFERENCE printed links] count={intf.get('count')} unchecked={len(intf.get('unchecked', []))}")
        for x in intf.get("interferences", [])[:10]:
            print(f"    {x['a']} <-> {x['b']} vol={x['volume_mm3']:.2f} mm3")
    if args.snapshot:
        take_snapshot(args.save, args.snapshot, view="iso", width=960, height=720)


if __name__ == "__main__":
    main()
