#!/usr/bin/env python3
"""Parametric SolidCraft recreation of open-source-leader-arm `encoder_cap`."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from sc_helpers import PartBuilder, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/open-source-leader-arm/cad_files/step/encoder_cap.step")
OUT_SC = ROOT / "open_source_leader_arm" / "parts" / "encoder_cap.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("encoder_cap")

    # Coordinate frame matching reference STEP
    pb.param("cx", 149.313732981682, "mm")
    pb.param("cy", 12.8510361462832, "mm")
    pb.param("z0", 0.0, "mm")

    # Functional dimensions
    pb.param("od", 40.0, "mm")
    pb.param("thickness", 2.0, "mm")
    pb.param("bolt_circle_r", 17.0, "mm")
    pb.param("hole_d", 3.0, "mm")
    pb.param("slot_w", 5.0, "mm")
    pb.param("slot_angle", 135.0, "deg")

    # 1. Main circular cap plate
    pb.cylinder(
        height="thickness",
        diameter="od",
        base=["cx", "cy", "z0"],
        operation="new",
        name="cap_disc",
        body_name="encoder_cap",
    )

    # 2. Four M3 mounting holes on bolt circle
    for idx, (dx, dy) in enumerate([
        ("bolt_circle_r", "0"),
        ("-bolt_circle_r", "0"),
        ("0", "bolt_circle_r"),
        ("0", "-bolt_circle_r"),
    ]):
        pb.cylinder(
            height="thickness + 2",
            diameter="hole_d",
            base=[f"cx + ({dx})", f"cy + ({dy})", "z0 - 1"],
            operation="cut",
            targets=["encoder_cap"],
            name=f"mount_hole_{idx + 1}",
        )

    # 3. Radial wire pass-through slot with semicircular center end
    pb.sketch("XY", offset="z0 - 1", name="wire_slot_sketch")
    pb.slot_c2c(
        p0=["cx", "cy"],
        p1=["cx + (od / 2 + 5) * cos(slot_angle)", "cy + (od / 2 + 5) * sin(slot_angle)"],
        width="slot_w",
    )
    pb.finish_sketch()
    pb.extrude(
        "thickness + 2",
        operation="cut",
        sketch="wire_slot_sketch",
        targets=["encoder_cap"],
        name="wire_slot_cut",
    )

    pb.print_face("encoder_cap", [149.314, 3.0, 0.0])
    pb.appearance(["encoder_cap"], "#3553a4")
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build_part,
        OUT_SC,
        ref_step=REF_STEP,
        param_tests=[
            {"thickness": "2.5"},
            {"slot_w": "6.0"},
        ],
    )
