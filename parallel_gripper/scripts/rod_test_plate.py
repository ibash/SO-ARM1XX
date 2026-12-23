#!/usr/bin/env python3
"""Gripper test plate star holes 6.0-6.3 — rod press-fit calibration gauge."""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sc_helpers import PartBuilder, standard_cli_main

OUT_SC = Path(__file__).resolve().parents[1] / "parts" / "rod_test_plate.sc"


def _star_hole_points(
    cx: float,
    cy: float,
    bore_d: float,
    slot_outer_r: float = 5.0,
    slot_w: float = 1.0,
    n_slots: int = 10,
    arc_segs: int = 2,
) -> list[list[float]]:
    """Build closed polyline for a star-slotted rod press-fit bore.

    Matches the original STL: circular bore of diameter `bore_d` with `n_slots`
    radial rectangular slots of width `slot_w` extending out to `slot_outer_r`.
    """
    r_in = bore_d / 2.0
    half_w = slot_w / 2.0
    # Half-angle where the slot wall (offset = half_w) meets the bore circle
    dtheta_in = math.asin(half_w / r_in)
    dtheta_out = math.atan2(half_w, slot_outer_r)
    r_out_corner = math.hypot(slot_outer_r, half_w)

    pts: list[list[float]] = []
    step = 2.0 * math.pi / n_slots
    for k in range(n_slots):
        a0 = k * step
        # Slot outer corners (parallel sides at ±half_w from ray at angle a0)
        pts.append([
            round(cx + r_in * math.cos(a0 - dtheta_in), 5),
            round(cy + r_in * math.sin(a0 - dtheta_in), 5),
        ])
        pts.append([
            round(cx + r_out_corner * math.cos(a0 - dtheta_out), 5),
            round(cy + r_out_corner * math.sin(a0 - dtheta_out), 5),
        ])
        pts.append([
            round(cx + r_out_corner * math.cos(a0 + dtheta_out), 5),
            round(cy + r_out_corner * math.sin(a0 + dtheta_out), 5),
        ])
        pts.append([
            round(cx + r_in * math.cos(a0 + dtheta_in), 5),
            round(cy + r_in * math.sin(a0 + dtheta_in), 5),
        ])
        # Intermediate arc point(s) on the bore circle between this slot and next slot
        a_start = a0 + dtheta_in
        a_end = (k + 1) * step - dtheta_in
        for s in range(1, arc_segs):
            a_mid = a_start + (a_end - a_start) * s / arc_segs
            pts.append([
                round(cx + r_in * math.cos(a_mid), 5),
                round(cy + r_in * math.sin(a_mid), 5),
            ])
    return pts


def build() -> PartBuilder:
    pb = PartBuilder("RodTestPlate")

    # Parametric dimensions (mm) matching Gripper test plate star holes 6.0-6.3.STL
    # Overall bbox: 100.0 x 20.0 x 16.2 mm, vol ~ 28667.88 mm3
    pb.param("plate_l", "100.0 mm")
    pb.param("plate_w", "20.0 mm")
    pb.param("plate_h", "16.0 mm")
    pb.param("corner_chamfer", "5.0 mm")
    pb.param("hole_y", "7.0 mm")
    pb.param("hole_pitch", "20.0 mm")
    pb.param("text_h", "4.0 mm")
    pb.param("text_emboss", "0.2 mm")

    # 1. Base rectangular block with top-left 5x5 mm corner chamfer (X=0..100, Y=0..20, Z=0..16)
    pb.sketch("XY", name="PlateProfile")
    pb.polyline([
        [0, 0],
        ["plate_l", 0],
        ["plate_l", "plate_w"],
        ["corner_chamfer", "plate_w"],
        [0, "plate_w - corner_chamfer"],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude("plate_h", operation="new", name="BasePlate", body_name="RodTestPlate")

    # 2. Cut the 4 star-slotted rod test bores (6.0, 6.1, 6.2, 6.3 mm) at X = 20, 40, 60, 80, Y = 7
    pb.sketch("XY", name="StarHolesSketch")
    for idx, d in enumerate((6.0, 6.1, 6.2, 6.3)):
        cx = 20.0 * (idx + 1)
        pts = _star_hole_points(cx=cx, cy=7.0, bore_d=d, slot_outer_r=5.0, slot_w=1.0, n_slots=10, arc_segs=2)
        pb.polyline(pts, closed=True)
    pb.finish_sketch()
    pb.extrude("plate_h + 2", start_offset=-1.0, operation="cut", name="StarHoles", targets=["RodTestPlate"])

    # 3. Emboss raised 0.2 mm size labels ("6.0", "6.1", "6.2", "6.3") on top face (Z = plate_h)
    pb.sketch("XY", offset="plate_h", name="LabelTextSketch")
    for idx, lbl in enumerate(("6.0", "6.1", "6.2", "6.3")):
        pb.cmd("sketch.text", {
            "text": lbl,
            "at": [f"hole_pitch * {idx + 1}", 13.0],
            "height": "text_h",
            "align": "center",
        })
    pb.finish_sketch()
    pb.extrude("text_emboss", operation="join", name="LabelEmboss", targets=["RodTestPlate"])

    pb.print_face("RodTestPlate", [50.0, 2.0, 0.0])
    pb.appearance(["RodTestPlate"], "#7f8c8d", pbr={"metallic": 0.0, "roughness": 0.5, "dielectric_ior": 1.5})
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build,
        OUT_SC,
        param_tests=[
            {"plate_h": "12.0 mm"},
            {"text_emboss": "0.4 mm"},
        ],
    )
