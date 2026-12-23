#!/usr/bin/env python3
"""RB9.01.062.031 Gear rack — module 0.8 rack with pentagonal nail-lock keyway."""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sc_helpers import PartBuilder, standard_cli_main

OUT_SC = Path(__file__).resolve().parents[1] / "parts" / "gear_rack_031.sc"


def _rack_profile_xy(
    num_teeth: int = 20,
    pitch: float = 2.512,
    tip_y: float = 2.4,
    root_y: float = 4.2,
    tip_w: float = 0.502,
    root_w: float = 0.700,
    z_first_tip: float = 0.760,
    spine_y: float = 9.35,
    head_y_top: float = 9.0,
    head_z_end: float = 61.0,
) -> list[list[float]]:
    """Build 2D rack outline in (X=length 0..61, Y=height 0..9.35).

    Matches RB9.01.062.031 Gear rack (STL vol = 1480.56 mm3).
    """
    flank_dx = (root_y - tip_y) * math.tan(math.radians(20.0))
    pts: list[list[float]] = []

    pts.append([0.0, root_y])
    pts.append([round(z_first_tip - flank_dx, 5), root_y])

    for k in range(num_teeth):
        x_tip0 = z_first_tip + k * pitch
        x_tip1 = x_tip0 + tip_w
        x_root0 = x_tip1 + flank_dx
        x_root1 = x_root0 + root_w
        pts.append([round(x_tip0, 5), tip_y])
        pts.append([round(x_tip1, 5), tip_y])
        if k < num_teeth - 1:
            pts.append([round(x_root0, 5), root_y])
            pts.append([round(x_root1, 5), root_y])
        else:
            # 031 blends straight from tooth 20 into head transition (shallow notch at x=49.248, y=3.108)
            pts.append([49.248, 3.108])

    pts.append([51.0, tip_y])
    pts.append([53.4, 0.0])
    pts.append([head_z_end, 0.0])
    pts.append([head_z_end, head_y_top])
    pts.append([51.2, head_y_top])
    pts.append([50.85, spine_y])
    pts.append([2.0, spine_y])
    pts.append([1.218, 9.216])
    pts.append([0.525, 8.829])
    pts.append([0.0, 8.234])

    return pts


def build() -> PartBuilder:
    pb = PartBuilder("GearRack031")

    # Parametric dimensions (mm) matching RB9.01.062.031 Gear rack (61.0 x 9.35 x 4.5 mm)
    # Key difference from 030: pentagonal nail-lock keyway (accepts RB9.01.062.100 Nail)
    # and 0.5 mm edge chamfers on both Z=0 and Z=4.5 faces of the head.
    pb.param("thickness", "4.5 mm")
    pb.param("rabbet_z", "2.9 mm")
    pb.param("rabbet_y", "7.35 mm")
    pb.param("key_x0", "52.95 mm")        # Nail keyway base X
    pb.param("key_straight", "3.60 mm")   # Straight wall length (52.95..56.55)
    pb.param("key_y0", "2.40 mm")         # Nail keyway Y start
    pb.param("key_w", "4.20 mm")          # Nail keyway Y width (2.40..6.60)
    pb.param("head_bevel", "3.20 mm")

    # 1. Extrude main toothed rack + head profile along Z (0..thickness)
    rack_pts = _rack_profile_xy()
    pb.sketch("XY", name="RackProfile")
    pb.polyline(rack_pts, closed=True)
    pb.finish_sketch()
    pb.extrude("thickness", operation="new", name="RackBody", body_name="GearRack031")

    # 2. Cut back sliding-guide rabbet (Z = rabbet_z..thickness)
    pb.sketch("XY", offset="rabbet_z", name="RabbetSketch")
    pb.polyline([
        [-1.0, "rabbet_y"],
        [48.35, "rabbet_y"],
        [50.35, 9.35],
        [50.35, 10.5],
        [-1.0, 10.5],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude("thickness - rabbet_z + 1", operation="cut", name="BackRabbet", targets=["GearRack031"])

    # 3. Cut pentagonal nail-lock keyway (straight 3.60 mm + 30-deg gable peak at 56.55 + 2.1*tan(30) = 57.7624)
    pb.sketch("XY", name="NailKeywaySketch")
    pb.polyline([
        ["key_x0", "key_y0"],
        ["key_x0 + key_straight", "key_y0"],
        ["key_x0 + key_straight + (key_w/2) * 0.57735027", "key_y0 + key_w/2"],
        ["key_x0 + key_straight", "key_y0 + key_w"],
        ["key_x0", "key_y0 + key_w"],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude("thickness + 2", start_offset=-1.0, operation="cut", name="NailKeyway", targets=["GearRack031"])

    # 4. Cut 45-deg top head bevel on Z=0 side
    pb.sketch("XZ", offset=-1.0, name="HeadBevelSketch")
    pb.polyline([
        ["61.0 - head_bevel", 1.0],
        [62.0, 1.0],
        [62.0, "-head_bevel - 1.0"],
        [61.0, "-head_bevel"],
        ["61.0 - head_bevel", 0.0],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude(12.0, operation="cut", name="HeadBevel", targets=["GearRack031"])

    # 5. Cut 0.5 mm nail entry chamfers on Z=0 face of keyway straight walls (Y=1.9..2.4 and 6.6..7.1)
    pb.sketch("YZ", offset="key_x0", name="KeywayChamferSketch")
    pb.polyline([[1.9, -0.1], [2.5, -0.1], [2.4, 0.5], [1.9, 0.0]], closed=True)
    pb.polyline([[6.5, -0.1], [7.1, -0.1], [7.1, 0.0], [6.6, 0.5]], closed=True)
    pb.finish_sketch()
    pb.extrude("key_straight", operation="cut", name="KeywayChamfers", targets=["GearRack031"])

    # 6. Cut 0.5 mm edge chamfers along both Z=0 and Z=4.5 head edges (Y=0..0.5 and Y=8.5..9.0)
    pb.sketch("YZ", offset=50.5, name="HeadEdgeChamferSketch")
    # Z=0 face
    pb.polyline([[-0.1, -0.1], [0.5, -0.1], [0.5, 0.0], [0.0, 0.5], [-0.1, 0.5]], closed=True)
    pb.polyline([[8.5, -0.1], [9.5, -0.1], [9.5, 0.5], [9.0, 0.5], [8.5, 0.0]], closed=True)
    # Z=4.5 face
    pb.polyline([[-0.1, "thickness + 0.1"], [0.5, "thickness + 0.1"], [0.5, "thickness"], [0.0, "thickness - 0.5"], [-0.1, "thickness - 0.5"]], closed=True)
    pb.polyline([[8.5, "thickness + 0.1"], [9.5, "thickness + 0.1"], [9.5, "thickness - 0.5"], [9.0, "thickness - 0.5"], [8.5, "thickness"]], closed=True)
    pb.finish_sketch()
    pb.extrude(11.5, operation="cut", name="HeadEdgeChamfers", targets=["GearRack031"])

    # 7. Cut 1.0 mm chamfer on the bottom Z=4.5 edge (X=0..1.0)
    pb.sketch("XZ", offset=-1.0, name="BottomChamferSketch")
    pb.polyline([[-0.5, "-thickness - 0.5"], [1.0, "-thickness - 0.5"], [1.0, "-thickness"], [0.0, "-thickness + 1.0"], [-0.5, "-thickness + 1.0"]], closed=True)
    pb.finish_sketch()
    pb.extrude(12.0, operation="cut", name="BottomChamfer", targets=["GearRack031"])

    pb.print_face("GearRack031", [30.0, 6.0, 0.0])
    pb.appearance(["GearRack031"], "#2980b9", pbr={"metallic": 0.0, "roughness": 0.45, "dielectric_ior": 1.5})
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build,
        OUT_SC,
        param_tests=[
            {"key_w": "4.40 mm"},
            {"head_bevel": "2.80 mm"},
        ],
    )
