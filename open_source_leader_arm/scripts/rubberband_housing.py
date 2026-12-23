#!/usr/bin/env python3
"""Parametric SolidCraft recreation of open-source-leader-arm `rubberband_housing`."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from sc_helpers import PartBuilder, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/open-source-leader-arm/cad_files/step/rubberband_housing.step")
OUT_SC = ROOT / "open_source_leader_arm" / "parts" / "rubberband_housing.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("rubberband_housing")

    # Coordinate frame matching reference STEP
    pb.param("cx", 50.0, "mm")
    pb.param("cy", 0.0, "mm")
    pb.param("z0", 0.0, "mm")

    # Housing dimensions
    pb.param("od", 12.0, "mm")
    pb.param("base_wall_h", 5.5, "mm")
    pb.param("prong_h", 2.7, "mm")
    pb.param("cavity_id", 8.0, "mm")
    pb.param("floor_t", 2.0, "mm")
    pb.param("boss_od", 5.0, "mm")
    pb.param("boss_top_z", 5.5, "mm")
    pb.param("bore_d", 3.0, "mm")

    # Top castellated prong width (+X, -X, +Y tabs)
    pb.param("prong_w", 2.7, "mm")

    # Rounded-bottom U-slot on -Y wall
    pb.param("slot_w", 5.0, "mm")
    pb.param("slot_bottom_z", 2.5, "mm")
    pb.param("slot_fillet_r", 1.0, "mm")

    # 1. Outer cylindrical body up to top of prongs (z = 0..8.2)
    pb.cylinder(
        height="base_wall_h + prong_h",
        diameter="od",
        base=["cx", "cy", "z0"],
        operation="new",
        name="outer_body",
        body_name="rubberband_housing",
    )

    # 2. Inner annular cavity (z = 2.0..8.2)
    pb.cylinder(
        height="base_wall_h + prong_h - floor_t + 1",
        diameter="cavity_id",
        base=["cx", "cy", "z0 + floor_t"],
        operation="cut",
        targets=["rubberband_housing"],
        name="inner_cavity",
    )

    # 3. Cut rim notches down to z = base_wall_h (5.5), leaving three 2.7 mm prongs (+X, -X, +Y)
    # 3a. Entire -Y half below y = -prong_w/2
    pb.box(
        length="od + 2",
        width="od / 2 + 1 - prong_w / 2",
        height="prong_h + 1",
        corner=["cx - od / 2 - 1", "cy - od / 2 - 1", "z0 + base_wall_h"],
        operation="cut",
        targets=["rubberband_housing"],
        name="rim_cut_neg_y",
    )
    # 3b. +X/+Y quadrant notch
    pb.box(
        length="od / 2 + 1 - prong_w / 2",
        width="od / 2 + 1 - prong_w / 2",
        height="prong_h + 1",
        corner=["cx + prong_w / 2", "cy + prong_w / 2", "z0 + base_wall_h"],
        operation="cut",
        targets=["rubberband_housing"],
        name="rim_cut_pos_x_pos_y",
    )
    # 3c. -X/+Y quadrant notch
    pb.box(
        length="od / 2 + 1 - prong_w / 2",
        width="od / 2 + 1 - prong_w / 2",
        height="prong_h + 1",
        corner=["cx - od / 2 - 1", "cy + prong_w / 2", "z0 + base_wall_h"],
        operation="cut",
        targets=["rubberband_housing"],
        name="rim_cut_neg_x_pos_y",
    )

    # 4. Center boss inside cavity (overlapped 0.5 mm into floor)
    pb.cylinder(
        height="boss_top_z - floor_t + 0.5",
        diameter="boss_od",
        base=["cx", "cy", "z0 + floor_t - 0.5"],
        operation="join",
        targets=["rubberband_housing"],
        name="center_boss",
    )

    # 5. Center M3 through-hole
    pb.cylinder(
        height="boss_top_z + 2",
        diameter="bore_d",
        base=["cx", "cy", "z0 - 1"],
        operation="cut",
        targets=["rubberband_housing"],
        name="center_bore",
    )

    # 6. Rounded-bottom U-slot through the -Y outer wall (stopping cleanly inside the empty annulus)
    # Inner cavity meets x = +/-2.5 at y = -sqrt(4^2 - 2.5^2) = -3.1225; boss is at r = 2.5 -> stop at y = -(boss_od/2 + 0.3) = -2.8
    pb.param("slot_y_start", "cy - od / 2 - 1", "mm")
    pb.param("slot_y_len", "od / 2 + 1 - (boss_od / 2 + 0.3)", "mm")

    # Lower flat core between fillet centers
    pb.box(
        length="slot_w - 2 * slot_fillet_r",
        width="slot_y_len",
        height="base_wall_h - slot_bottom_z + 1",
        corner=["cx - slot_w / 2 + slot_fillet_r", "slot_y_start", "z0 + slot_bottom_z"],
        operation="cut",
        targets=["rubberband_housing"],
        name="slot_lower_core",
    )
    # Upper full-width opening above fillet centers
    pb.box(
        length="slot_w",
        width="slot_y_len",
        height="base_wall_h - slot_bottom_z - slot_fillet_r + 1",
        corner=["cx - slot_w / 2", "slot_y_start", "z0 + slot_bottom_z + slot_fillet_r"],
        operation="cut",
        targets=["rubberband_housing"],
        name="slot_upper_core",
    )
    # Left & right bottom corner fillet cylinders along +Y
    for side, sign in (("left", "-1"), ("right", "1")):
        pb.cylinder(
            height="slot_y_len",
            radius="slot_fillet_r",
            base=[
                f"cx + ({sign}) * (slot_w / 2 - slot_fillet_r)",
                "slot_y_start",
                "z0 + slot_bottom_z + slot_fillet_r",
            ],
            axis=[0, 1, 0],
            operation="cut",
            targets=["rubberband_housing"],
            name=f"slot_fillet_{side}",
        )

    pb.print_face("rubberband_housing", [54.0, 0.0, 0.0])
    pb.appearance(["rubberband_housing"], "#9eb6c9")
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build_part,
        OUT_SC,
        ref_step=REF_STEP,
        param_tests=[
            {"prong_h": "3.2"},
            {"bore_d": "3.2"},
        ],
    )
