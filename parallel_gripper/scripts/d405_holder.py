#!/usr/bin/env python3
"""RB9.01.060.110 D405 holder — extended wrist-mount bracket for Intel RealSense D405."""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sc_helpers import PartBuilder, standard_cli_main

OUT_SC = Path(__file__).resolve().parents[1] / "parts" / "d405_holder.sc"

COS30 = math.cos(math.radians(30.0))
SIN30 = math.sin(math.radians(30.0))


def _hex_pts(cx: float, cy: float, af: float) -> list[list[float]]:
    """Regular hexagon centered at (cx, cy) with across-flats `af`."""
    r = af / math.sqrt(3.0)
    return [
        [round(cx + r * math.cos(math.radians(60 * k)), 4),
         round(cy + r * math.sin(math.radians(60 * k)), 4)]
        for k in range(6)
    ]


def build() -> PartBuilder:
    pb = PartBuilder("D405Holder")

    # Parametric dimensions (mm) matching RB9.01.060.110 D405 holder.STL
    # Print orientation: X = 0..28.397, Y = 0..106.453, Z = 0..53.0 (vol ~ 20911 mm3)
    pb.param("cam_w", "53.0 mm")          # D405 mounting plate width (Z = 0..53)
    pb.param("arm_gap_w", "22.0 mm")      # Rear cable clearance window between twin arms (Z = 15.5..37.5)
    pb.param("boss_od", "21.5 mm")        # Wrist flange boss OD
    pb.param("flange_bcd", "14.0 mm")     # 4x M3 wrist mounting bolt-circle diameter
    pb.param("flange_hole_d", "3.2 mm")   # Wrist M3 clearance hole diameter
    pb.param("center_bore_d", "6.0 mm")   # Wrist flange center bore diameter
    pb.param("cam_m3_d", "3.2 mm")        # RealSense D405 M3 hole diameter
    pb.param("cam_m2_d", "2.2 mm")        # USB camera M2 hole diameter

    dx = 5.240    # X offset of shared 060.080 base inside 060.110
    dz = 4.5      # Z offset of shared 060.080 base (Z_base = 11.5..41.5, center Z = 26.5)
    z_mid = 26.5
    boss_y = 11.7

    # =========================================================================
    # PART A: Shared wrist-mount bracket base (X = dx..dx+17, Y = 0..48, Z = 11.5..41.5)
    # =========================================================================
    pb.sketch("YZ", offset=dx, name="BasePlateSketch")
    pb.rect_rounded([0.0, dz + 7.0], [48.0, dz + 37.0], radius=4.0)
    pb.finish_sketch()
    pb.extrude(7.0, operation="new", name="BaseBlock", body_name="D405Holder")

    # Hollow back servo pocket (X = dx..dx+4)
    pb.sketch("YZ", offset=dx - 1.0, name="ServoPocketSketch")
    pb.polyline([
        [-1.0, dz + 9.5],
        [47.0, dz + 9.5],
        [47.0, dz + 34.5],
        [-1.0, dz + 34.5],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude(5.0, operation="cut", name="ServoPocket", targets=["D405Holder"])

    # Bottom cable-clip foot (Z = dz..dz+7 = 4.5..11.5, Y = 23.5..30.5, X = dx..dx+15)
    pb.sketch("XZ", offset=23.5, name="CableFootSketch")
    pb.polyline([
        [dx, -(dz + 8.0)],
        [dx + 7.0, -(dz + 8.0)],
        [dx + 7.0, -(dz + 7.0)],
        [dx + 11.5, -(dz + 2.5)],
        [dx + 15.0, -(dz + 2.5)],
        [dx + 15.0, -dz],
        [dx + 1.0, -dz],
        [dx, -(dz + 1.0)],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude(7.0, operation="join", name="CableFoot", targets=["D405Holder"])

    # Wrist flange boss (X = dx+7..dx+17)
    pb.cylinder(3.0, diameter=23.0, base=[dx + 6.0, boss_y, z_mid], axis=[1, 0, 0],
                operation="join", name="BossCollar", targets=["D405Holder"])
    pb.cylinder(8.0, diameter="boss_od", base=[dx + 9.0, boss_y, z_mid], axis=[1, 0, 0],
                operation="join", name="FlangeBoss", targets=["D405Holder"])
    pb.chamfer(edges=[[dx + 17.0, boss_y, z_mid + 10.75]], distance=0.85,
               body="D405Holder", name="FlangeChamfer")

    # Wire slot & connector recess
    pb.sketch("YZ", offset=dx + 3.5, name="WireSlotSketch")
    pb.rect_two_point([23.0, dz + 11.5], [29.0, dz + 32.5])
    pb.finish_sketch()
    pb.extrude(4.5, operation="cut", name="WireSlot", targets=["D405Holder"])

    pb.sketch("YZ", offset=dx + 3.5, name="ConnectorRecessSketch")
    pb.rect_two_point([23.0, dz + 11.5], [41.95, dz + 32.5])
    pb.finish_sketch()
    pb.extrude(2.5, operation="cut", name="ConnectorRecess", targets=["D405Holder"])

    # Hub recess & center bore
    pb.cylinder(6.0, diameter=16.4, base=[dx + 3.0, boss_y, z_mid], axis=[1, 0, 0],
                operation="cut", name="HubRecess", targets=["D405Holder"])
    pb.cylinder(19.0, diameter="center_bore_d", base=[dx - 1.0, boss_y, z_mid], axis=[1, 0, 0],
                operation="cut", name="CenterBore", targets=["D405Holder"])

    # 4x M3 wrist mounting holes + back counterbores
    pb.sketch("YZ", offset=dx + 3.0, name="FlangeHolesSketch")
    for sy in (-1, 1):
        for sz in (-1, 1):
            pb.circle([f"11.7 + ({sy}) * flange_bcd * 0.353553",
                       f"{z_mid} + ({sz}) * flange_bcd * 0.353553"], diameter="flange_hole_d")
    pb.finish_sketch()
    pb.extrude(16.0, operation="cut", name="FlangeHoles", targets=["D405Holder"])

    pb.sketch("YZ", offset=dx + 3.0, name="FlangeCboresSketch")
    for sy in (-1, 1):
        for sz in (-1, 1):
            pb.circle([f"11.7 + ({sy}) * flange_bcd * 0.353553",
                       f"{z_mid} + ({sz}) * flange_bcd * 0.353553"], diameter=6.5)
    pb.finish_sketch()
    pb.extrude(11.0, operation="cut", name="FlangeCbores", targets=["D405Holder"])

    # 4x STS3215 servo-mounting holes + front countersinks
    pb.sketch("YZ", offset=dx + 3.0, name="ServoHolesSketch")
    for y_pos in (20.0, 44.45):
        for sz in (-1, 1):
            pb.circle([y_pos, z_mid + sz * 10.25], diameter=2.4)
    pb.finish_sketch()
    pb.extrude(6.0, operation="cut", name="ServoHoles", targets=["D405Holder"])
    for sz in (-1, 1):
        pb.cone(1.1, diameter=4.6, top_diameter=2.4,
                base=[dx + 7.1, 44.45, z_mid + sz * 10.25], axis=[-1, 0, 0],
                operation="cut", name=f"ServoCsink_{'P' if sz > 0 else 'N'}", targets=["D405Holder"])

    # =========================================================================
    # PART B: Extended twin U-bracket arms + 30-deg D405 camera plate (Z = 0..53)
    # =========================================================================
    # 1. Twin side arms (Z = 0..15.5 and Z = 37.5..53.0) bridging from servo base (X=5.24..12.24, Y=46..52)
    # out to the elbow (28.397, 65.02) and tilted camera plate (nd = 52.6..57.1)
    # From Z=2.0 and Z=10.0 STL slices:
    arm_pts = [
        [5.24, 46.5],
        [12.24, 46.5],
        [12.24, 51.65],
        [28.397, 65.02],
        [16.0, 86.5],
        [12.0, 84.2],
        [17.0, 75.76],
        [15.34, 69.57],
        [13.32, 67.32],
        [5.24, 58.35],
    ]
    # Lower arm (Z = 0..15.5)
    pb.sketch("XY", offset=0.0, name="LowerArmSketch")
    pb.polyline(arm_pts, closed=True)
    pb.finish_sketch()
    pb.extrude("(cam_w - arm_gap_w) / 2", operation="join", name="LowerArm", targets=["D405Holder"])

    # Upper arm (Z = 37.5..53.0)
    pb.sketch("XY", offset="(cam_w + arm_gap_w) / 2", name="UpperArmSketch")
    pb.polyline(arm_pts, closed=True)
    pb.finish_sketch()
    pb.extrude("(cam_w - arm_gap_w) / 2", operation="join", name="UpperArm", targets=["D405Holder"])

    # Side arm lightening pockets (cut inner web at Z=2.5..15.5 and Z=37.5..50.5, X=5.24..19.37 on back of arms)
    # Matches Y=65 XZ slice where outer flange stays at Z=0..2.5 & Z=50.5..53.0 and stiffener wall at X=19.37..28.397
    pocket_pts = [
        [4.5, 58.5],
        [19.37, 58.5],
        [19.37, 74.0],
        [13.0, 78.0],
        [4.5, 65.0],
    ]
    pb.sketch("XY", offset=2.5, name="LowerArmPocketSketch")
    pb.polyline(pocket_pts, closed=True)
    pb.finish_sketch()
    pb.extrude(13.5, operation="cut", name="LowerArmPocket", targets=["D405Holder"])

    pb.sketch("XY", offset=37.0, name="UpperArmPocketSketch")
    pb.polyline(pocket_pts, closed=True)
    pb.finish_sketch()
    pb.extrude(13.5, operation="cut", name="UpperArmPocket", targets=["D405Holder"])

    # 2. Full-width 30-deg tilted D405 camera mounting plate (nd = 52.6..57.1, Z = 0..53.0)
    # From Z=2.0 and Z=26.5 slices:
    # Back face nd=52.6 from (17.0, 75.76) up to (0.0, 105.20)
    # Front face nd=57.1 from (22.48, 75.27) up to (4.47, 106.45)
    pb.sketch("XY", offset=0.0, name="D405PlateSketch")
    pb.polyline([
        [0.0, 105.203],
        [2.165, 106.453],
        [4.474, 106.453],
        [22.48, 75.27],
        [17.00, 75.76],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude("cam_w", operation="join", name="D405Plate", targets=["D405Holder"])

    # =========================================================================
    # PART C: D405 & Universal Camera Mounting Holes on Tilted Plate (nd=52.6..57.1)
    # =========================================================================
    tilted_back_origin = [round(52.6 * COS30, 5), round(52.6 * SIN30, 5), 0.0]
    tilted_plane = {
        "origin": tilted_back_origin,
        "x_dir": [-SIN30, COS30, 0.0],   # sketch x = u
        "y_dir": [0.0, 0.0, 1.0],        # sketch y = Z (0..53)
    }

    # Cut open rear U-notch at bottom of tilted plate between the twin arms (u < 52, Z = 15.5..37.5)
    pb.sketch(tilted_plane, offset=-6.0, name="CenterCutoutSketch")
    pb.rect_two_point([35.0, "(cam_w - arm_gap_w) / 2"], [52.0, "(cam_w + arm_gap_w) / 2"])
    pb.finish_sketch()
    pb.extrude(16.0, operation="cut", name="CenterCutout", targets=["D405Holder"])

    # 12 through holes centered at u_c = 70.11, Z_c = 26.5
    u_c = 70.11
    pb.sketch(tilted_plane, offset=-2.0, name="D405ThruHolesSketch")
    # 4x M3 (D=3.2): RealSense D405 (20 mm -> ±10.0) & D435/Orbbec (45 mm -> ±22.5)
    for dz_h in (-22.5, -10.0, 10.0, 22.5):
        pb.circle([u_c, z_mid + dz_h], diameter="cam_m3_d")
    # 4x M2 (D=2.2): 28x28 mm USB camera pattern
    for du_h in (-14.0, 14.0):
        for dz_h in (-14.0, 14.0):
            pb.circle([u_c + du_h, z_mid + dz_h], diameter="cam_m2_d")
    # 4x M2 (D=2.2): 14x21 mm compact USB camera pattern
    for du_h in (-7.0, 7.0):
        for dz_h in (-10.5, 10.5):
            pb.circle([u_c + du_h, z_mid + dz_h], diameter="cam_m2_d")
    pb.finish_sketch()
    pb.extrude(10.0, operation="cut", name="D405ThruHoles", targets=["D405Holder"])

    # 12 hex nut pockets on front face (nd = 55.0..57.1, depth 2.1 mm)
    pb.sketch(tilted_plane, offset=2.4, name="D405NutPocketsSketch")
    for dz_h in (-22.5, -10.0, 10.0, 22.5):
        pb.polyline(_hex_pts(u_c, z_mid + dz_h, 5.8), closed=True)
    for du_h in (-14.0, 14.0):
        for dz_h in (-14.0, 14.0):
            pb.polyline(_hex_pts(u_c + du_h, z_mid + dz_h, 4.3), closed=True)
    for du_h in (-7.0, 7.0):
        for dz_h in (-10.5, 10.5):
            pb.polyline(_hex_pts(u_c + du_h, z_mid + dz_h, 4.3), closed=True)
    pb.finish_sketch()
    pb.extrude(4.0, operation="cut", name="D405NutPockets", targets=["D405Holder"])

    pb.print_face("D405Holder", [12.0, 70.0, 0.0])
    pb.appearance(["D405Holder"], "#2c3e50", pbr={"metallic": 0.0, "roughness": 0.5, "dielectric_ior": 1.5})
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build,
        OUT_SC,
        param_tests=[
            {"flange_hole_d": "3.4 mm"},
            {"cam_m3_d": "3.4 mm"},
        ],
    )
