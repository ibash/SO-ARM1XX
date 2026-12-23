#!/usr/bin/env python3
"""Parametric SolidCraft recreation of open-source-leader-arm `wire_holder`."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from sc_helpers import PartBuilder, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/open-source-leader-arm/cad_files/step/wire_holder.step")
OUT_SC = ROOT / "open_source_leader_arm" / "parts" / "wire_holder.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("wire_holder")

    # Coordinate frame matching reference STEP
    pb.param("cx", 126.77792358398398, "mm")
    pb.param("cy", 46.85417938232421, "mm")
    pb.param("z0", 0.0, "mm")

    # Functional dimensions
    pb.param("thickness", 5.0, "mm")
    pb.param("ring_od", 10.0, "mm")
    pb.param("ring_id", 7.0, "mm")
    pb.param("slot_w", 1.0, "mm")
    pb.param("arm_w", 1.5, "mm")
    pb.param("barb_extra_w", 1.0, "mm")
    pb.param("arm_straight_h", 5.3, "mm")
    pb.param("barb_h", 2.0, "mm")

    # Derived Y coordinates for exact tangent intersection with outer ring
    pb.param("arm_outer_half_w", "slot_w / 2 + arm_w", "mm")
    pb.param("y_ring_join", "cy - sqrt((ring_od / 2)^2 - arm_outer_half_w^2)", "mm")
    pb.param("y_barb_top", "y_ring_join - arm_straight_h", "mm")
    pb.param("y_bottom", "y_barb_top - barb_h", "mm")

    # 1. Outer cylindrical cable ring
    pb.cylinder(
        height="thickness",
        diameter="ring_od",
        base=["cx", "cy", "z0"],
        operation="new",
        name="outer_ring",
        body_name="wire_holder",
    )

    # 2. Snap-clip arm stem joining cleanly into ring body
    pb.box(
        length="arm_outer_half_w * 2",
        width="cy - y_bottom",
        height="thickness",
        corner=["cx - arm_outer_half_w", "y_bottom", "z0"],
        operation="join",
        targets=["wire_holder"],
        name="clip_stem",
    )

    # 3. Flared snap-clip barb feet
    pb.box(
        length="(arm_outer_half_w + barb_extra_w) * 2",
        width="barb_h",
        height="thickness",
        corner=["cx - arm_outer_half_w - barb_extra_w", "y_bottom", "z0"],
        operation="join",
        targets=["wire_holder"],
        name="clip_barbs",
    )

    # 4. Inner cable bore
    pb.cylinder(
        height="thickness + 2",
        diameter="ring_id",
        base=["cx", "cy", "z0 - 1"],
        operation="cut",
        targets=["wire_holder"],
        name="cable_bore",
    )

    # 5. Center split slot between snap-clip prongs
    pb.box(
        length="slot_w",
        width="cy - y_bottom + 1",
        height="thickness + 2",
        corner=["cx - slot_w / 2", "y_bottom - 1", "z0 - 1"],
        operation="cut",
        targets=["wire_holder"],
        name="prong_slot",
    )

    pb.print_face("wire_holder", [126.778, 51.0, 0.0])
    pb.appearance(["wire_holder"], "#7a7d82")
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build_part,
        OUT_SC,
        ref_step=REF_STEP,
        param_tests=[
            {"thickness": "6.0"},
            {"ring_id": "6.5"},
        ],
    )
