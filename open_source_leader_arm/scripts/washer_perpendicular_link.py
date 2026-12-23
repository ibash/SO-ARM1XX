#!/usr/bin/env python3
"""Parametric SolidCraft recreation of open-source-leader-arm `washer_perpendicular_link`."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from sc_helpers import PartBuilder, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/open-source-leader-arm/cad_files/step/washer_perpendicular_link.step")
OUT_SC = ROOT / "open_source_leader_arm" / "parts" / "washer_perpendicular_link.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("washer_perpendicular_link")

    # Coordinate frame matching reference STEP
    pb.param("cx", -28.696398417265993, "mm")
    pb.param("cy", 0.0, "mm")
    pb.param("z0", 7.0, "mm")

    # Functional dimensions
    pb.param("disc_r", 10.1584912253834, "mm")
    pb.param("disc_h", 3.0, "mm")
    pb.param("flat_offset_x", 3.2, "mm")
    pb.param("boss_od", 8.0, "mm")
    pb.param("boss_flat_w", 6.0, "mm")
    pb.param("boss_h", 1.0, "mm")
    pb.param("bore_d", 3.0, "mm")

    # 1. Main washer disc truncated on +X side
    pb.cylinder(
        height="disc_h",
        radius="disc_r",
        base=["cx", "cy", "z0"],
        operation="new",
        name="main_disc",
        body_name="washer_perpendicular_link",
    )
    pb.box(
        length="disc_r + 2",
        width="disc_r * 2 + 4",
        height="disc_h + 2",
        corner=["cx + flat_offset_x", "cy - disc_r - 2", "z0 - 1"],
        operation="cut",
        targets=["washer_perpendicular_link"],
        name="flat_truncation",
    )

    # 2. Raised double-D keying boss
    pb.cylinder(
        height="boss_h + 1",
        diameter="boss_od",
        base=["cx", "cy", "z0 + disc_h - 1"],
        operation="new",
        name="boss_cyl",
        body_name="boss_tmp",
    )
    pb.box(
        length="boss_flat_w",
        width="boss_od + 2",
        height="boss_h + 1",
        center=["cx", "cy", "z0 + disc_h + (boss_h - 1) / 2"],
        operation="new",
        name="boss_clip",
        body_name="boss_clip_tmp",
    )
    pb.combine("boss_tmp", ["boss_clip_tmp"], operation="intersect", name="boss_double_d")
    pb.combine("washer_perpendicular_link", ["boss_tmp"], operation="join", name="join_boss")

    # 3. Center M3 through-hole
    pb.cylinder(
        height="disc_h + boss_h + 2",
        diameter="bore_d",
        base=["cx", "cy", "z0 - 1"],
        operation="cut",
        targets=["washer_perpendicular_link"],
        name="center_bore",
    )

    pb.print_face("washer_perpendicular_link", [-34.0, 0.0, 7.0])
    pb.appearance(["washer_perpendicular_link"], "#7ea8c4")
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build_part,
        OUT_SC,
        ref_step=REF_STEP,
        param_tests=[
            {"disc_h": "3.5"},
            {"bore_d": "3.2"},
        ],
    )
