#!/usr/bin/env python3
"""Parametric SolidCraft recreation of open-source-leader-arm `washer_round`."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from sc_helpers import PartBuilder, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/open-source-leader-arm/cad_files/step/washer_round.step")
OUT_SC = ROOT / "open_source_leader_arm" / "parts" / "washer_round.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("washer_round")

    # Coordinate frame matching reference STEP
    pb.param("cx", -172.251358628273, "mm")
    pb.param("cy", 33.5602723062038, "mm")
    pb.param("z0", 0.0, "mm")

    # Functional dimensions
    pb.param("disc_od", 20.0, "mm")
    pb.param("disc_h", 3.0, "mm")
    pb.param("boss_od", 8.0, "mm")
    pb.param("boss_flat_w", 6.0, "mm")
    pb.param("boss_h", 1.0, "mm")
    pb.param("bore_d", 3.0, "mm")

    # 1. Main round washer disc
    pb.cylinder(
        height="disc_h",
        diameter="disc_od",
        base=["cx", "cy", "z0"],
        operation="new",
        name="main_disc",
        body_name="washer_round",
    )

    # 2. Raised double-D keying boss (cylinder intersected with width-across-flats box, overlapping 1 mm into disc)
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
    pb.combine("washer_round", ["boss_tmp"], operation="join", name="join_boss")

    # 3. Center M3 through-hole
    pb.cylinder(
        height="disc_h + boss_h + 2",
        diameter="bore_d",
        base=["cx", "cy", "z0 - 1"],
        operation="cut",
        targets=["washer_round"],
        name="center_bore",
    )

    pb.print_face("washer_round", [-166.251, 33.56, 0.0])
    pb.appearance(["washer_round"], "#9eb6c9")
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build_part,
        OUT_SC,
        ref_step=REF_STEP,
        param_tests=[
            {"disc_od": "22"},
            {"bore_d": "3.2"},
        ],
    )
