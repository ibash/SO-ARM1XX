#!/usr/bin/env python3
"""Parametric SolidCraft recreation of open-source-leader-arm `rotor`."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from sc_helpers import PartBuilder, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/open-source-leader-arm/cad_files/step/rotor.step")
OUT_SC = ROOT / "open_source_leader_arm" / "parts" / "rotor.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("rotor")

    # Coordinate frame matching reference STEP
    pb.param("z0", -2.5, "mm")

    # Lower bearing/magnet housing section
    pb.param("base_od", 11.6, "mm")
    pb.param("base_h", 10.0, "mm")

    # Upper double-D shaft
    pb.param("shaft_od", 8.0, "mm")
    pb.param("shaft_flat_w", 6.0, "mm")
    pb.param("shaft_h", 13.5, "mm")

    # Top blind M3 self-tap/pilot hole
    pb.param("top_hole_d", 2.7, "mm")
    pb.param("top_hole_depth", 8.0, "mm")

    # Bottom stepped magnet/encoder pocket
    pb.param("bot_bore_d", 5.2, "mm")
    pb.param("bot_bore_depth", 2.0, "mm")
    pb.param("mag_pocket_d", 5.15, "mm")
    pb.param("mag_flat_w", 3.088752, "mm")
    pb.param("mag_pocket_depth", 0.5, "mm")

    # 1. Lower cylindrical base
    pb.cylinder(
        height="base_h",
        diameter="base_od",
        base=[0, 0, "z0"],
        operation="new",
        name="lower_base",
        body_name="rotor",
    )

    # 2. Upper double-D shaft (overlapped 1 mm into base before joining)
    pb.cylinder(
        height="shaft_h + 1",
        diameter="shaft_od",
        base=[0, 0, "z0 + base_h - 1"],
        operation="new",
        name="shaft_cyl",
        body_name="shaft_tmp",
    )
    pb.box(
        length="shaft_flat_w",
        width="shaft_od + 2",
        height="shaft_h + 1",
        center=[0, 0, "z0 + base_h + (shaft_h - 1) / 2"],
        operation="new",
        name="shaft_clip",
        body_name="shaft_clip_tmp",
    )
    pb.combine("shaft_tmp", ["shaft_clip_tmp"], operation="intersect", name="shaft_double_d")
    pb.combine("rotor", ["shaft_tmp"], operation="join", name="join_shaft")

    # 3. Top blind pilot hole
    pb.cylinder(
        height="top_hole_depth + 1",
        diameter="top_hole_d",
        base=[0, 0, "z0 + base_h + shaft_h - top_hole_depth"],
        operation="cut",
        targets=["rotor"],
        name="top_blind_hole",
    )

    # 4. Bottom circular magnet bore
    pb.cylinder(
        height="bot_bore_depth + 1",
        diameter="bot_bore_d",
        base=[0, 0, "z0 - 1"],
        operation="cut",
        targets=["rotor"],
        name="bottom_bore",
    )

    # 5. Inner double-D keying recess at top of bottom bore
    pb.cylinder(
        height="mag_pocket_depth + 0.5",
        diameter="mag_pocket_d",
        base=[0, 0, "z0 + bot_bore_depth - 0.5"],
        operation="new",
        name="mag_cyl",
        body_name="mag_tmp",
    )
    pb.box(
        length="mag_flat_w",
        width="mag_pocket_d + 2",
        height="mag_pocket_depth + 0.5",
        center=[0, 0, "z0 + bot_bore_depth + (mag_pocket_depth - 0.5) / 2"],
        operation="new",
        name="mag_clip",
        body_name="mag_clip_tmp",
    )
    pb.combine("mag_tmp", ["mag_clip_tmp"], operation="intersect", name="mag_double_d")
    pb.combine("rotor", ["mag_tmp"], operation="cut", name="cut_mag_recess")

    pb.print_face("rotor", [4.2, 0.0, -2.5])
    pb.appearance(["rotor"], "#9eb6c9")
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build_part,
        OUT_SC,
        ref_step=REF_STEP,
        param_tests=[
            {"shaft_h": "15"},
            {"top_hole_d": "3.0"},
        ],
    )
