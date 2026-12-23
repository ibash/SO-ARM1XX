#!/usr/bin/env python3
"""Full Open-Source Leader Arm SolidCraft assembly (44 printed part instances)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))
from sc_helpers import PartBuilder, run_cli, take_snapshot

PARTS_DIR = REPO_ROOT / "open_source_leader_arm" / "parts"
DEFAULT_OUT = REPO_ROOT / "open_source_leader_arm" / "assemblies" / "open_source_leader_arm.sc"

# Placements transformed into base upright Z-up frame (matching open-source-leader-arm/cad_files/assembly.step)
PLACEMENTS: list[tuple[str, str, list[float]]] = [
    ('washer_round_1', 'washer_round', [0.0, 0.0, -1.0, 52.2, 1.0, 0.0, 0.0, 182.1802, 0.0, -1.0, 0.0, 409.2602]),
    ('bearing_housing_1', 'bearing_housing', [0.0, 0.0, -1.0, -12.9, -1.0, 0.0, 0.0, 10.0, 0.0, 1.0, 0.0, 201.4]),
    ('washer_perpendicular_link_1', 'washer_perpendicular_link', [0.0, 0.0, -1.0, 19.9, 0.0, -1.0, 0.0, 10.0033, -1.0, 0.0, 0.0, 307.7036]),
    ('washer_round_2', 'washer_round', [0.0, 0.0, -1.0, -4.9, 1.0, 0.0, 0.0, 182.1802, 0.0, -1.0, 0.0, 234.9602]),
    ('rotor_1', 'rotor', [1.0, 0.0, 0.0, 34.8963, 0.0, 1.0, 0.0, 10.0414, 0.0, 0.0, 1.0, 328.4]),
    ('link_shoulder_to_elbow_1', 'link_shoulder_to_elbow', [0.0, 0.0, -1.0, -25.7, -1.0, 0.0, 0.0, 154.7133, 0.0, 1.0, 0.0, 229.995]),
    ('handle_base_1', 'handle_base', [0.0, 0.0, 1.0, 31.6, -1.0, 0.0, 0.0, 110.0, 0.0, -1.0, 0.0, 375.7]),
    ('rest_pose_holder_base_1', 'rest_pose_holder_base', [1.0, 0.0, 0.0, -40.0, 0.0, 1.0, 0.0, 10.0159, 0.0, 0.0, 1.0, 81.4]),
    ('link_perpendicular_base_1', 'link_perpendicular_base', [0.0, -1.0, 0.0, -40.0, -1.0, 0.0, 0.0, 60.0, 0.0, 0.0, -1.0, 85.35]),
    ('wire_holder_1', 'wire_holder', [0.0, -1.0, 0.0, 29.2208, 1.0, 0.0, 0.0, -117.3342, 0.0, 0.0, 1.0, 281.4]),
    ('encoder_housing_1', 'encoder_housing', [0.0, 0.0, -1.0, -46.7, 0.0, 1.0, 0.0, -90.0, 1.0, 0.0, 0.0, 111.4]),
    ('wire_holder_2', 'wire_holder', [0.0, -1.0, 0.0, 29.2208, -1.0, 0.0, 0.0, 136.3342, 0.0, 0.0, -1.0, 256.4]),
    ('rotor_2', 'rotor', [0.0, 1.0, 0.0, -39.9585, -1.0, 0.0, 0.0, 10.0037, 0.0, 0.0, 1.0, 64.1]),
    ('link_perpendicular_base_2', 'link_perpendicular_base', [0.0, 0.0, -1.0, 8.85, 0.0, 1.0, 0.0, 10.0, 1.0, 0.0, 0.0, 286.4]),
    ('link_perpendicular_body_1', 'link_perpendicular_body', [1.0, 0.0, 0.0, 34.9018, 0.0, 1.0, 0.0, 10.0007, 0.0, 0.0, 1.0, 345.7005]),
    ('rubberband_housing_1', 'rubberband_housing', [0.0, 0.0, 1.0, -17.25, 0.0, 1.0, 0.0, 9.9528, -1.0, 0.0, 0.0, 277.7488]),
    ('bearing_housing_2', 'bearing_housing', [0.0, 0.0, -1.0, 44.2, 0.0, -1.0, 0.0, 10.0, -1.0, 0.0, 0.0, 375.7]),
    ('rotor_3', 'rotor', [0.0, 0.0, 1.0, 26.7, 1.0, 0.0, 0.0, 9.9962, 0.0, 1.0, 0.0, 375.7414]),
    ('encoder_housing_2', 'encoder_housing', [0.0, 0.0, -1.0, -28.9, 1.0, 0.0, 0.0, 10.0, 0.0, -1.0, 0.0, 301.4]),
    ('washer_perpendicular_link_2', 'washer_perpendicular_link', [-1.0, 0.0, 0.0, -68.6963, 0.0, 1.0, 0.0, 9.9966, 0.0, 0.0, -1.0, 96.4]),
    ('link_perpendicular_body_2', 'link_perpendicular_body', [1.0, 0.0, 0.0, -39.9982, 0.0, 1.0, 0.0, 10.0007, 0.0, 0.0, 1.0, 81.4005]),
    ('encoder_housing_3', 'encoder_housing', [0.0, 1.0, 0.0, -65.1, 1.0, 0.0, 0.0, 10.0, 0.0, 0.0, -1.0, 329.7]),
    ('bearing_housing_3', 'bearing_housing', [0.0, 0.0, -1.0, -30.7, 1.0, 0.0, 0.0, 10.0, 0.0, -1.0, 0.0, 111.4]),
    ('link_perpendicular_body_3', 'link_perpendicular_body', [0.0, 0.0, 1.0, 4.9006, 0.0, -1.0, 0.0, 9.9993, 1.0, 0.0, 0.0, 336.4017]),
    ('base_connector_1', 'base_connector', [0.0, -1.0, 0.0, -40.0, -1.0, 0.0, 0.0, -18.1507, 0.0, 0.0, -1.0, 73.6]),
    ('base_1', 'base', [1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0]),
    ('link_perpendicular_base_3', 'link_perpendicular_base', [1.0, 0.0, 0.0, -15.1, 0.0, -1.0, 0.0, 10.0, 0.0, 0.0, -1.0, 349.65]),
    ('encoder_housing_4', 'encoder_housing', [0.0, 0.0, -1.0, 28.2, 1.0, 0.0, 0.0, 10.0, 0.0, -1.0, 0.0, 475.7]),
    ('rubberband_housing_2', 'rubberband_housing', [0.0, 0.0, -1.0, -21.35, 0.0, 1.0, 0.0, 10.1498, 1.0, 0.0, 0.0, 124.8542]),
    ('rotor_4', 'rotor', [0.0, 0.0, 1.0, -12.6, 1.0, 0.0, 0.0, 9.9962, 0.0, 1.0, 0.0, 336.4414]),
    ('encoder_housing_5', 'encoder_housing', [0.0, -1.0, 0.0, 60.0, -1.0, 0.0, 0.0, 10.0, 0.0, 0.0, -1.0, 65.4]),
    ('link_elbow_to_wrist_1', 'link_elbow_to_wrist', [0.0, 0.0, -1.0, -7.9, -1.0, 0.0, 0.0, 219.9893, 0.0, 1.0, 0.0, 320.7263]),
    ('bearing_housing_4', 'bearing_housing', [-1.0, 0.0, 0.0, 34.9, 0.0, 1.0, 0.0, 10.0, 0.0, 0.0, -1.0, 345.7]),
    ('encoder_housing_6', 'encoder_housing', [0.0, 0.0, -1.0, -11.1, 1.0, 0.0, 0.0, 10.0, 0.0, -1.0, 0.0, 436.4]),
    ('washer_round_3', 'washer_round', [0.0, 0.0, -1.0, -22.7, 0.0, 1.0, 0.0, -23.5603, 1.0, 0.0, 0.0, 283.5802]),
    ('bearing_housing_5', 'bearing_housing', [0.0, 0.0, -1.0, 4.9, -1.0, 0.0, 0.0, 10.0, 0.0, 1.0, 0.0, 336.4]),
    ('bearing_housing_6', 'bearing_housing', [0.0, 1.0, 0.0, -40.0, 1.0, 0.0, 0.0, 10.0, 0.0, 0.0, -1.0, 81.4]),
    ('rotor_5', 'rotor', [0.0, 0.0, 1.0, -30.4, 1.0, 0.0, 0.0, 9.9962, 0.0, 1.0, 0.0, 201.4414]),
    ('link_tooltip_1', 'link_tooltip', [0.0, 0.0, -1.0, 54.2, 1.0, 0.0, 0.0, 38.0801, 0.0, -1.0, 0.0, 375.6278]),
    ('washer_perpendicular_link_3', 'washer_perpendicular_link', [-1.0, 0.0, 0.0, 6.2037, 0.0, 1.0, 0.0, 9.9966, 0.0, 0.0, -1.0, 360.7]),
    ('wire_holder_3', 'wire_holder', [0.0, -1.0, 0.0, 11.4208, -1.0, 0.0, 0.0, 136.3342, 0.0, 0.0, -1.0, 158.9]),
    ('rotor_6', 'rotor', [0.0, 0.0, 1.0, -48.0, 0.0, -1.0, 0.0, 9.9585, 1.0, 0.0, 0.0, 111.3962]),
    ('handle_body_1', 'handle_body', [1.0, 0.0, 0.0, 28.3981, 0.0, 0.0, -1.0, -19.9953, 0.0, 1.0, 0.0, 375.7009]),
    ('rest_pose_holder_body_1', 'rest_pose_holder_body', [0.0, 0.0, 1.0, -18.49990000000001, -0.1736481776669303, 0.984807753012208, 0.0, 84.27054774937295, -0.984807753012208, -0.1736481776669303, 0.0, 220.38320676692635]),
]


def build_assembly() -> PartBuilder:
    pb = PartBuilder("OpenSourceLeaderArm_Assembly")
    for occ_name, part_stem, mat12 in PLACEMENTS:
        part_path = str(PARTS_DIR / f"{part_stem}.sc")
        pb.cmd("component.insert_design", {
            "path": part_path,
            "name": occ_name,
            "matrix": mat12,
        })
    pb.cmd("occurrence.ground", {"occurrence": "base_1", "grounded": True})
    return pb


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--snapshot", type=Path, default=None)
    args = ap.parse_args()

    pb = build_assembly()
    res = pb.build(args.save, param_check="off")
    print(f"[OK] OpenSourceLeaderArm_Assembly -> {args.save} | bodies={res.get('body_count')} vol={res['total']['volume_mm3']:.1f} mm3")

    if args.verify:
        proc = run_cli(["exec", "--in", str(args.save), "inspect.interference", "{}"])
        intf = json.loads(proc.stdout)
        print(f"  [INTERFERENCE] count={intf.get('count')} unchecked={len(intf.get('unchecked', []))}")
        for item in intf.get("interferences", [])[:15]:
            print("   ", item)
    if args.snapshot:
        take_snapshot(args.save, args.snapshot, view="iso", width=960, height=720)


if __name__ == "__main__":
    main()
