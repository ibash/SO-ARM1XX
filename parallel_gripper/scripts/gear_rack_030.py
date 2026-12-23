#!/usr/bin/env python3
"""RB9.01.062.030 Gear rack — module 0.8 rack with rectangular clamp-lock slot."""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sc_helpers import PartBuilder, standard_cli_main

OUT_SC = Path(__file__).resolve().parents[1] / "parts" / "gear_rack_030.sc"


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
    """Build 2D rack outline in (X=length along rack 0..61, Y=height 0..9.35).

    Oriented flat on XY (thickness along Z = 0..4.5 mm) for clean printing & assembly.
    Matches RB9.01.062.030 Gear rack (STEP vol = 1470.5 mm3).
    """
    flank_dx = (root_y - tip_y) * math.tan(math.radians(20.0))  # 0.65515 mm
    pts: list[list[float]] = []

    # Start at bottom-root corner (x=0, y=root_y)
    pts.append([0.0, root_y])
    pts.append([round(z_first_tip - flank_dx, 5), root_y])

    for k in range(num_teeth):
        x_tip0 = z_first_tip + k * pitch
        x_tip1 = x_tip0 + tip_w
        x_root0 = x_tip1 + flank_dx
        x_root1 = x_root0 + root_w
        pts.append([round(x_tip0, 5), tip_y])
        pts.append([round(x_tip1, 5), tip_y])
        pts.append([round(x_root0, 5), root_y])
        if k < num_teeth - 1:
            pts.append([round(x_root1, 5), root_y])
        else:
            # Last root valley before mounting head transition at x=51.0
            pts.append([round(x_root1, 5), root_y])

    # Transition from teeth to mounting head (Y drops from 2.4 to 0.0 via 45 deg ramp)
    pts.append([51.0, tip_y])
    pts.append([53.4, 0.0])
    pts.append([head_z_end, 0.0])
    pts.append([head_z_end, head_y_top])
    # Step up from head Y=9.0 to back spine Y=9.35 via 45 deg ramp
    pts.append([51.2, head_y_top])
    pts.append([50.85, spine_y])
    # Back spine to bottom with rounded corner at (0, 9.35)
    pts.append([2.0, spine_y])
    # Quarter-circle approximation for bottom-back corner (R ~ 2.0, matches STL (0, 8.234) -> (2.0, 9.35))
    pts.append([1.218, 9.216])
    pts.append([0.525, 8.829])
    pts.append([0.0, 8.234])

    return pts


def build() -> PartBuilder:
    pb = PartBuilder("GearRack030")

    # Parametric dimensions (mm) matching RB9.01.062.030 Gear rack (61.0 x 9.35 x 4.5 mm)
    pb.param("thickness", "4.5 mm")       # Rack full thickness (Z)
    pb.param("rabbet_z", "2.9 mm")        # Sliding-guide rabbet Z start (Z=2.9..4.5 cut away on back)
    pb.param("rabbet_y", "7.35 mm")       # Back rabbet Y floor (cuts Y=7.35..9.35)
    pb.param("slot_x0", "52.95 mm")       # Rectangular mounting slot start X
    pb.param("slot_len", "4.10 mm")       # Rectangular mounting slot length (52.95..57.05)
    pb.param("slot_y0", "2.40 mm")        # Rectangular mounting slot Y start
    pb.param("slot_w", "4.20 mm")         # Rectangular mounting slot Y width (2.40..6.60)
    pb.param("head_bevel", "3.20 mm")     # 45-deg top head bevel on Z=0 side

    # 1. Extrude main toothed rack + head profile along Z (0..thickness)
    rack_pts = _rack_profile_xy()
    pb.sketch("XY", name="RackProfile")
    pb.polyline(rack_pts, closed=True)
    pb.finish_sketch()
    pb.extrude("thickness", operation="new", name="RackBody", body_name="GearRack030")

    # 2. Cut back sliding-guide rabbet (X=0..50.35 with 45-deg ramp at X=48.35..50.35, Y=rabbet_y..9.5, Z=rabbet_z..thickness)
    # Sketch on XY at offset rabbet_z
    pb.sketch("XY", offset="rabbet_z", name="RabbetSketch")
    pb.polyline([
        [-1.0, "rabbet_y"],
        [48.35, "rabbet_y"],
        [50.35, 9.35],
        [50.35, 10.5],
        [-1.0, 10.5],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude("thickness - rabbet_z + 1", operation="cut", name="BackRabbet", targets=["GearRack030"])

    # 3. Cut rectangular clamp-lock through-slot in the mounting head
    pb.sketch("XY", name="HeadSlotSketch")
    pb.rect_two_point(["slot_x0", "slot_y0"], ["slot_x0 + slot_len", "slot_y0 + slot_w"])
    pb.finish_sketch()
    pb.extrude("thickness + 2", start_offset=-1.0, operation="cut", name="HeadSlot", targets=["GearRack030"])

    # 4. Cut 45-deg top head bevel on Z=0 side: (X=57.8, Z=0) -> (X=61.0, Z=3.2)
    # Sketch on XZ plane (sketch x = +X, sketch y = -Z, normal = +Y)
    pb.sketch("XZ", offset=-1.0, name="HeadBevelSketch")
    pb.polyline([
        ["61.0 - head_bevel", 1.0],
        [62.0, 1.0],
        [62.0, "-head_bevel - 1.0"],
        [61.0, "-head_bevel"],
        ["61.0 - head_bevel", 0.0],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude(12.0, operation="cut", name="HeadBevel", targets=["GearRack030"])

    # 5. Cut 45-deg lead-in chamfers on the slot sides (0.5 mm on Z=0 face, 1.0 mm on Z=4.5 face)
    # Using YZ sketches extruded along X through the slot (X = slot_x0 .. slot_x0 + slot_len)
    # YZ plane: sketch x = +Y, sketch y = +Z, normal = +X
    pb.sketch("YZ", offset="slot_x0", name="SlotChamferSketch")
    # Z=0 side chamfers (0.5 mm) at Y=2.4 and Y=6.6
    pb.polyline([[1.9, -0.1], [2.5, -0.1], [2.4, 0.5], [1.9, 0.0]], closed=True)
    pb.polyline([[6.5, -0.1], [7.1, -0.1], [7.1, 0.0], [6.6, 0.5]], closed=True)
    # Z=4.5 side chamfers (1.0 mm) at Y=2.4 and Y=6.6
    pb.polyline([[1.4, "thickness + 0.1"], [2.5, "thickness + 0.1"], [2.4, "thickness - 1.0"], [1.4, "thickness"]], closed=True)
    pb.polyline([[6.5, "thickness + 0.1"], [7.6, "thickness + 0.1"], [7.6, "thickness"], [6.6, "thickness - 1.0"]], closed=True)
    pb.finish_sketch()
    pb.extrude("slot_len", operation="cut", name="SlotChamfers", targets=["GearRack030"])

    # 6. Cut 0.5 mm edge chamfers along the head sides on Z=4.5 face (Y=0..0.5 and Y=8.5..9.0)
    # and 1.0 mm chamfer on the bottom Z=4.5 edge (X=0..1.0)
    pb.sketch("YZ", offset=50.5, name="HeadEdgeChamferSketch")
    pb.polyline([[-0.1, "thickness + 0.1"], [0.5, "thickness + 0.1"], [0.5, "thickness"], [0.0, "thickness - 0.5"], [-0.1, "thickness - 0.5"]], closed=True)
    pb.polyline([[8.5, "thickness + 0.1"], [9.5, "thickness + 0.1"], [9.5, "thickness - 0.5"], [9.0, "thickness - 0.5"], [8.5, "thickness"]], closed=True)
    pb.finish_sketch()
    pb.extrude(11.5, operation="cut", name="HeadEdgeChamfers", targets=["GearRack030"])

    pb.sketch("XZ", offset=-1.0, name="BottomChamferSketch")
    pb.polyline([[-0.5, "-thickness - 0.5"], [1.0, "-thickness - 0.5"], [1.0, "-thickness"], [0.0, "-thickness + 1.0"], [-0.5, "-thickness + 1.0"]], closed=True)
    pb.finish_sketch()
    pb.extrude(12.0, operation="cut", name="BottomChamfer", targets=["GearRack030"])

    pb.print_face("GearRack030", [30.0, 6.0, 0.0])
    pb.appearance(["GearRack030"], "#3498db", pbr={"metallic": 0.0, "roughness": 0.45, "dielectric_ior": 1.5})
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build,
        OUT_SC,
        param_tests=[
            {"slot_w": "4.40 mm"},
            {"head_bevel": "2.80 mm"},
        ],
    )
