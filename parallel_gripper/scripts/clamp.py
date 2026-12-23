#!/usr/bin/env python3
"""RB9.01.062.021 Clamp — parametric parallel gripper jaw with star rod bores & nail lock.

Parameter `rod_hole_d` (default 6.1 mm) adjusts the circular bore of the two 10-ray
compliant star rod holes so one parametric part covers all 4 tolerance variants
(D6.0, D6.1, D6.2, D6.3 mm).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sc_helpers import PartBuilder, standard_cli_main

OUT_SC = Path(__file__).resolve().parents[1] / "parts" / "clamp.sc"


def _add_star_slots_sketch(
    pb: PartBuilder,
    sketch_name: str,
    centers: list[tuple[float, float]],
    slot_outer_r: float = 4.0,
    slot_w: float = 1.0,
    n_slots: int = 10,
) -> None:
    """Sketch 10 radial rectangular slots around each rod center (merged with circular bore)."""
    pb.sketch("XY", name=sketch_name)
    hw = slot_w / 2.0
    r_in = 1.5  # Well inside the circular bore (r >= 3.0) so union is always clean
    for cx, cy in centers:
        for k in range(n_slots):
            ang = 2.0 * math.pi * k / n_slots
            ca, sa = math.cos(ang), math.sin(ang)
            nx, ny = -sa, ca
            p0 = [round(cx + r_in * ca - hw * nx, 5), round(cy + r_in * sa - hw * ny, 5)]
            p1 = [round(cx + slot_outer_r * ca - hw * nx, 5), round(cy + slot_outer_r * sa - hw * ny, 5)]
            p2 = [round(cx + slot_outer_r * ca + hw * nx, 5), round(cy + slot_outer_r * sa + hw * ny, 5)]
            p3 = [round(cx + r_in * ca + hw * nx, 5), round(cy + r_in * sa + hw * ny, 5)]
            pb.polyline([p0, p1, p2, p3], closed=True)
    pb.finish_sketch()


def build() -> PartBuilder:
    pb = PartBuilder("Clamp")

    # Parametric dimensions (mm) matching RB9.01.062.021 (D6.0..D6.3) Clamp
    # Overall bbox: 46.0 x 80.0 x 16.0 mm, vol ~ 13765 mm3 (at D6.1)
    pb.param("base_w", "46.0 mm")         # Clamp base width (X = 0..46)
    pb.param("total_l", "80.0 mm")        # Clamp total length (Y = 0..80)
    pb.param("base_h", "16.0 mm")         # Clamp base height / thickness (Z = 0..16)
    pb.param("rod_hole_d", "6.1 mm")      # Parametric rod bore diameter (6.0, 6.1, 6.2, 6.3 mm)
    pb.param("rod_spacing", "32.0 mm")    # Center-to-center spacing of 6 mm guide rods (X=7, X=39)
    pb.param("rod_y", "12.5 mm")          # Guide rod Y position
    pb.param("tip_w", "15.2 mm")          # Gripping finger tip width at Y=80 (X=15.4..30.6)
    pb.param("tip_t", "2.0 mm")           # Finger tip thickness at Y=80 (Z=14..16)
    pb.param("arm_wall", "4.0 mm")        # Side arm perpendicular wall thickness
    pb.param("boss_h", "7.5 mm")          # Rack/nail mounting boss height (Z=0..7.5)

    # 1. Main body silhouette in XY (Y=6..80, extruded Z=0..base_h)
    # Base block (Y=6..19) with 3.8 mm 45-deg bottom corners, tapering linearly from Y=19 (X=0..46)
    # to Y=80 (X=15.4..30.6).
    pb.sketch("XY", name="ClampOutline")
    pb.polyline([
        [3.8, 6.0],
        ["base_w - 3.8", 6.0],
        ["base_w", 9.8],
        ["base_w", 19.0],
        ["(base_w + tip_w)/2", "total_l"],
        ["(base_w - tip_w)/2", "total_l"],
        [0.0, 19.0],
        [0.0, 9.8],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude("base_h", operation="new", name="ClampMainBody", body_name="Clamp")

    # 2. Rack & nail attachment boss protruding at Y=0..6, X=20..46, Z=0..boss_h
    pb.sketch("XY", name="RackBossSketch")
    pb.polyline([
        [20.0, 6.0],
        [26.0, 0.0],
        [41.0, 0.0],
        ["base_w", 5.0],
        ["base_w", 10.0],
        [20.0, 10.0],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude("boss_h", operation="join", name="RackBoss", targets=["Clamp"])

    # 3. Sloped underside taper of finger (Z=0..14 from Y=34..80) + 45-deg front boss bevel (Y+Z=3.7)
    # Sketch on YZ plane (sketch x = +Y, sketch y = +Z, normal = +X)
    pb.sketch("YZ", offset=-1.0, name="BackTaperSketch")
    # Sloped back of finger: cuts below line from (Y=34.0, Z=0.0) to (Y=80.0, Z=base_h - tip_t)
    # and blends back to Y=22.0 at Z=0
    pb.polyline([
        [34.0, -0.5],
        ["total_l + 1", -0.5],
        ["total_l + 1", "base_h - tip_t"],
        ["total_l", "base_h - tip_t"],
        [34.0, 0.0],
    ], closed=True)
    # 45-deg front bevel on rack boss bottom: Y + Z <= 3.7 (cuts corner (0,0)-(3.7,0)-(0,3.7))
    pb.polyline([
        [-1.0, -1.0],
        [3.7, -1.0],
        [3.7, 0.0],
        [0.0, 3.7],
        [-1.0, 3.7],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude("base_w + 2", operation="cut", name="BackTaperAndBevel", targets=["Clamp"])

    # 4. Cut large trapezoidal lightening window in the finger (Y=20..56, leaving ~4.12 mm horizontal walls)
    # Cut & fillet BEFORE TopArmRelief so the full-height vertical edges fillet cleanly at R=2.0 mm!
    pb.sketch("XY", name="FingerWindowSketch")
    pb.polyline([
        [4.5, 20.0],
        [41.5, 20.0],
        [32.5, 56.0],
        [13.5, 56.0],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude("base_h + 2", start_offset=-1.0, operation="cut", name="FingerWindow", targets=["Clamp"])

    # Fillet the 4 inner corners of the finger window (R=2.0 mm)
    pb.fillet(
        edges=[
            [4.5, 20.0, 8.0],
            [41.5, 20.0, 8.0],
            [32.5, 56.0, 12.0],
            [13.5, 56.0, 12.0],
        ],
        radius=2.0,
        body="Clamp",
        name="WindowFillets",
    )

    # 5. Top step-down relief along the side arms (Y=20..58, stepping down from Z=16 to Z=13, ramping back up at Y=46.6..58)
    pb.sketch("YZ", offset=-1.0, name="TopArmReliefSketch")
    pb.polyline([
        [20.0, "base_h + 1"],
        [58.0, "base_h + 1"],
        [58.0, "base_h"],
        [46.6, "base_h - 3.0"],
        [20.5, "base_h - 3.0"],
        [20.0, "base_h - 2.5"],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude("base_w + 2", operation="cut", name="TopArmRelief", targets=["Clamp"])

    # 6. Cut central octagonal lightening pocket in base block (X=14..32, Y=8.5..17.5, 2 mm chamfers)
    pb.sketch("XY", name="BasePocketSketch")
    pb.polyline([
        [16.0, 8.5],
        [30.0, 8.5],
        [32.0, 10.5],
        [32.0, 15.5],
        [30.0, 17.5],
        [16.0, 17.5],
        [14.0, 15.5],
        [14.0, 10.5],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude("base_h + 2", start_offset=-1.0, operation="cut", name="BasePocket", targets=["Clamp"])

    # 7. Cut the Gear Rack head slot in the rack boss (Y=0..5.0, X=26.95..36.05 with entry lips 27.65..35.35)
    pb.sketch("XY", name="RackSlotSketch")
    pb.polyline([
        [27.65, -0.5],
        [35.35, -0.5],
        [35.35, 0.3],
        [36.05, 1.0],
        [36.05, 5.0],
        [26.95, 5.0],
        [26.95, 1.0],
        [27.65, 0.3],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude("boss_h + 2", start_offset=-1.0, operation="cut", name="RackSlot", targets=["Clamp"])

    # 8. Cut the pentagonal Nail-lock keyhole through the back wall of the rack slot (Y=5.0..8.5, X=29.5..33.5, Z=3.246..8.0)
    # Sketch on XZ plane at offset Y=4.5: sketch x = +X, sketch y = -Z, normal = +Y
    pb.sketch("XZ", offset=4.5, name="NailKeyholeSketch")
    pb.polyline([
        [29.5, -8.0],
        [33.5, -8.0],
        [33.5, -4.4],
        [31.5, -3.246],
        [29.5, -4.4],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude(4.5, operation="cut", name="NailKeyhole", targets=["Clamp"])

    # 9. Cut the two parametric 10-ray star rod holes at X = base_w/2 ± rod_spacing/2, Y = rod_y
    # Step 9a: Cut the parametric circular rod bores of diameter `rod_hole_d` FIRST so no center
    # islands are ever detached when cutting the radial compliance slots.
    pb.sketch("XY", name="RodBoresSketch")
    pb.circle(["base_w/2 - rod_spacing/2", "rod_y"], diameter="rod_hole_d")
    pb.circle(["base_w/2 + rod_spacing/2", "rod_y"], diameter="rod_hole_d")
    pb.finish_sketch()
    pb.extrude("base_h + 2", start_offset=-1.0, operation="cut", name="RodBores", targets=["Clamp"])

    # Step 9b: Cut the 10 radial compliance slots (width 1.0 mm, outer radius 4.0 mm)
    # Changing `rod_hole_d` dynamically resizes the press-fit rod bore across 6.0, 6.1, 6.2, 6.3 mm!
    _add_star_slots_sketch(pb, "StarSlotsSketch", [(7.0, 12.5), (39.0, 12.5)], slot_outer_r=4.0, slot_w=1.0, n_slots=10)
    pb.extrude("base_h + 2", start_offset=-1.0, operation="cut", name="StarSlots", targets=["Clamp"])

    # 10. Small 0.5 mm chamfer on the gripping tip top edge (Y=80, Z=16)
    pb.chamfer(
        edges=[[23.0, 80.0, 16.0]],
        distance=0.5,
        body="Clamp",
        name="TipChamfer",
    )

    pb.print_face("Clamp", [23.0, 19.0, 0.0])
    pb.appearance(["Clamp"], "#e67e22", pbr={"metallic": 0.0, "roughness": 0.45, "dielectric_ior": 1.5})
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build,
        OUT_SC,
        param_tests=[
            {"rod_hole_d": "6.0 mm"},
            {"rod_hole_d": "6.1 mm"},
            {"rod_hole_d": "6.2 mm"},
            {"rod_hole_d": "6.3 mm"},
        ],
    )
