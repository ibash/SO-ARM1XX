#!/usr/bin/env python3
"""RB9.01.060.074 Camera holder — wrist-mount bracket with 30-deg universal camera plate."""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sc_helpers import PartBuilder, standard_cli_main

OUT_SC = Path(__file__).resolve().parents[1] / "parts" / "camera_holder.sc"

COS30 = math.cos(math.radians(30.0))
SIN30 = math.sin(math.radians(30.0))


def _uv_to_xy(nd: float, u: float) -> list[float]:
    """Convert tilted-plate local (nd along normal, u along plate) to world [X, Y]."""
    return [round(nd * COS30 - u * SIN30, 4), round(nd * SIN30 + u * COS30, 4)]


def _hex_pts(cx: float, cy: float, af: float) -> list[list[float]]:
    """Regular hexagon centered at (cx, cy) with across-flats `af` (flat-top along Y)."""
    r = af / math.sqrt(3.0)
    return [
        [round(cx + r * math.cos(math.radians(60 * k)), 4),
         round(cy + r * math.sin(math.radians(60 * k)), 4)]
        for k in range(6)
    ]


def build() -> PartBuilder:
    pb = PartBuilder("CameraHolder")

    # Parametric dimensions (mm) matching RB9.01.060.074 Camera holder (STEP vol = 16817 mm3)
    # Print orientation: X = 0..39.562, Y = 0..96.453, Z = 0..52.0 (base shifted by dx=22.562, dz=4.0)
    pb.param("cam_w", "52.0 mm")          # Camera mounting plate width (Z = 0..52)
    pb.param("cam_plate_t", "4.5 mm")     # 30-deg tilted camera plate thickness (nd = 47.6..52.1)
    pb.param("boss_od", "21.5 mm")        # Wrist flange boss OD
    pb.param("flange_bcd", "14.0 mm")     # 4x M3 wrist mounting bolt-circle diameter
    pb.param("flange_hole_d", "3.2 mm")   # Wrist M3 clearance hole diameter
    pb.param("center_bore_d", "6.0 mm")   # Wrist flange center bore diameter
    pb.param("cam_m3_d", "3.2 mm")        # RealSense / Orbbec M3 camera hole diameter
    pb.param("cam_m2_d", "2.2 mm")        # USB camera PCB M2 hole diameter

    dx = 22.562   # X offset of shared 060.080 base inside 060.074
    dz = 4.0      # Z offset of shared 060.080 base (Z_base = 11..41, center Z = 26.0)
    z_mid = 26.0
    boss_y = 11.7

    # =========================================================================
    # PART A: Shared wrist-mount bracket base (X = dx..dx+17, Y = 0..48, Z = 11..41)
    # =========================================================================
    pb.sketch("YZ", offset=dx, name="BasePlateSketch")
    pb.rect_rounded([0.0, dz + 7.0], [48.0, dz + 37.0], radius=4.0)
    pb.finish_sketch()
    pb.extrude(7.0, operation="new", name="BaseBlock", body_name="CameraHolder")

    # Hollow back servo pocket (X = dx..dx+4)
    pb.sketch("YZ", offset=dx - 1.0, name="ServoPocketSketch")
    pb.polyline([
        [-1.0, dz + 9.5],
        [47.0, dz + 9.5],
        [47.0, dz + 34.5],
        [-1.0, dz + 34.5],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude(5.0, operation="cut", name="ServoPocket", targets=["CameraHolder"])

    # Bottom cable-clip foot (Z = dz..dz+7 = 4..11, Y = 24..31, X = dx..dx+15)
    pb.sketch("XZ", offset=24.0, name="CableFootSketch")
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
    pb.extrude(7.0, operation="join", name="CableFoot", targets=["CameraHolder"])

    # Wrist flange boss (X = dx+7..dx+17)
    pb.cylinder(3.0, diameter=23.0, base=[dx + 6.0, boss_y, z_mid], axis=[1, 0, 0],
                operation="join", name="BossCollar", targets=["CameraHolder"])
    pb.cylinder(8.0, diameter="boss_od", base=[dx + 9.0, boss_y, z_mid], axis=[1, 0, 0],
                operation="join", name="FlangeBoss", targets=["CameraHolder"])
    pb.chamfer(edges=[[dx + 17.0, boss_y, z_mid + 10.75]], distance=0.85,
               body="CameraHolder", name="FlangeChamfer")

    # Wire slot & connector recess
    pb.sketch("YZ", offset=dx + 3.5, name="WireSlotSketch")
    pb.rect_two_point([23.0, dz + 11.5], [29.0, dz + 32.5])
    pb.finish_sketch()
    pb.extrude(4.5, operation="cut", name="WireSlot", targets=["CameraHolder"])

    pb.sketch("YZ", offset=dx + 3.5, name="ConnectorRecessSketch")
    pb.rect_two_point([23.0, dz + 11.5], [41.95, dz + 32.5])
    pb.finish_sketch()
    pb.extrude(2.5, operation="cut", name="ConnectorRecess", targets=["CameraHolder"])

    # Hub recess & center bore
    pb.cylinder(6.0, diameter=16.4, base=[dx + 3.0, boss_y, z_mid], axis=[1, 0, 0],
                operation="cut", name="HubRecess", targets=["CameraHolder"])
    pb.cylinder(19.0, diameter="center_bore_d", base=[dx - 1.0, boss_y, z_mid], axis=[1, 0, 0],
                operation="cut", name="CenterBore", targets=["CameraHolder"])

    # 4x M3 wrist mounting holes + back counterbores
    pb.sketch("YZ", offset=dx + 3.0, name="FlangeHolesSketch")
    for sy in (-1, 1):
        for sz in (-1, 1):
            pb.circle([f"11.7 + ({sy}) * flange_bcd * 0.353553",
                       f"{z_mid} + ({sz}) * flange_bcd * 0.353553"], diameter="flange_hole_d")
    pb.finish_sketch()
    pb.extrude(16.0, operation="cut", name="FlangeHoles", targets=["CameraHolder"])

    pb.sketch("YZ", offset=dx + 3.0, name="FlangeCboresSketch")
    for sy in (-1, 1):
        for sz in (-1, 1):
            pb.circle([f"11.7 + ({sy}) * flange_bcd * 0.353553",
                       f"{z_mid} + ({sz}) * flange_bcd * 0.353553"], diameter=6.5)
    pb.finish_sketch()
    pb.extrude(11.0, operation="cut", name="FlangeCbores", targets=["CameraHolder"])

    # 4x STS3215 servo-mounting holes + front countersinks
    pb.sketch("YZ", offset=dx + 3.0, name="ServoHolesSketch")
    for y_pos in (20.0, 44.45):
        for sz in (-1, 1):
            pb.circle([y_pos, z_mid + sz * 10.25], diameter=2.4)
    pb.finish_sketch()
    pb.extrude(6.0, operation="cut", name="ServoHoles", targets=["CameraHolder"])
    for sz in (-1, 1):
        pb.cone(1.1, diameter=4.6, top_diameter=2.4,
                base=[dx + 7.1, 44.45, z_mid + sz * 10.25], axis=[-1, 0, 0],
                operation="cut", name=f"ServoCsink_{'P' if sz > 0 else 'N'}", targets=["CameraHolder"])

    # =========================================================================
    # PART B: 30-deg tilted universal camera plate + transition bridge (Z = 0..52)
    # =========================================================================
    # Bridge connecting base plate (X=26.56..29.56, Y=46..55) into the tilted plate (nd=47.6..52.1)
    # Top/bottom wings span Z = 0..52, while the middle bridge transitions cleanly from Z=11..41 out to Z=0..52
    # Main tilted camera plate in XY (nd = 47.6..52.1, u = 31.1..82.45):
    # Outer corner vertices from STL analysis:
    #   (0.0, 95.20) -> (2.17, 96.45) -> (4.47, 96.45) [top rounded/chamfered end]
    #   front face along nd = 52.1 down to (28.40, 55.02) [joins bridge at X=29.56, Y=55.07]
    #   back face along nd = 47.6 from (0.0, 95.20) down to (17.0, 65.76) -> (15.54, 60.29) -> (21.04, 50.77)
    pb.sketch("XY", offset=0.0, name="CameraPlateSketch")
    pb.polyline([
        [0.0, 95.203],
        [2.165, 96.453],
        [4.474, 96.453],
        [28.40, 55.02],
        [21.04, 50.77],
        [15.54, 60.29],
        [17.00, 65.76],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude("cam_w", operation="join", name="CameraPlate", targets=["CameraHolder"])

    # Connecting neck between base plate (X=26.56..29.56, Y=46..55.07) and camera plate (Z = 11..41)
    pb.sketch("XY", offset=dz + 7.0, name="NeckBridgeSketch")
    pb.polyline([
        [26.562, 46.0],
        [29.562, 46.0],
        [29.562, 55.07],
        [24.61, 63.65],
        [19.81, 60.88],
        [26.562, 49.2],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude(30.0, operation="join", name="NeckBridge", targets=["CameraHolder"])

    # Central cable/clearance window through the lower part of the tilted plate (Z = 15..37, u = 27.5..53.5)
    # Sketch on the tilted plate plane: origin on back face nd=47.6 at u=0, Z=0 -> (47.6*cos30, 47.6*sin30, 0)
    tilted_back_origin = [round(47.6 * COS30, 5), round(47.6 * SIN30, 5), 0.0]
    tilted_plane = {
        "origin": tilted_back_origin,
        "x_dir": [-SIN30, COS30, 0.0],   # sketch x = u (along plate upward)
        "y_dir": [0.0, 0.0, 1.0],        # sketch y = Z (0..52 across plate width)
    }
    # Normal = x_dir x y_dir = (cos30, sin30, 0) = +nd (points from back face nd=47.6 to front face nd=52.1)

    # Central octagonal window cutout (u = 25..47, Z = 15..37)
    pb.sketch(tilted_plane, offset=-6.0, name="CenterWindowSketch")
    pb.polyline([
        [25.0, 18.0],
        [28.0, 15.0],
        [44.5, 15.0],
        [47.5, 18.0],
        [47.5, 34.0],
        [44.5, 37.0],
        [28.0, 37.0],
        [25.0, 34.0],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude(18.0, operation="cut", name="CenterWindow", targets=["CameraHolder"])

    # Trim lower wings of the camera plate (Z = 0..11 and Z = 41..52) so they taper smoothly back from u=36
    pb.sketch(tilted_plane, offset=-6.0, name="WingTrimSketch")
    pb.polyline([[20.0, -1.0], [36.0, -1.0], [28.0, 11.0], [20.0, 11.0]], closed=True)
    pb.polyline([[20.0, 41.0], [28.0, 41.0], [36.0, 53.0], [20.0, 53.0]], closed=True)
    pb.finish_sketch()
    pb.extrude(18.0, operation="cut", name="WingTrim", targets=["CameraHolder"])

    # =========================================================================
    # PART C: Universal Camera Mounting Holes (center u_c = 61.45, Z_c = 26.0)
    # =========================================================================
    u_c = 61.45
    # 1. Through holes on tilted plate (nd = 47.6..52.1)
    pb.sketch(tilted_plane, offset=-2.0, name="CameraThruHolesSketch")
    # 4x M3 (D=3.2): RealSense D405 (20 mm -> ±10.0) & RealSense D435/Orbbec (45 mm -> ±22.5)
    for dz_h in (-22.5, -10.0, 10.0, 22.5):
        pb.circle([u_c, z_mid + dz_h], diameter="cam_m3_d")
    # 4x M2 (D=2.2): 28x28 mm USB camera PCB pattern (matches CameraSpacer)
    for du_h in (-14.0, 14.0):
        for dz_h in (-14.0, 14.0):
            pb.circle([u_c + du_h, z_mid + dz_h], diameter="cam_m2_d")
    # 4x M2 (D=2.2): 14x21 mm compact USB camera PCB pattern
    for du_h in (-7.0, 7.0):
        for dz_h in (-10.5, 10.5):
            pb.circle([u_c + du_h, z_mid + dz_h], diameter="cam_m2_d")
    # 2x M2 (D=2.2): upper corner accessory holes (u = 69.45, Z = 26 ± 22.5)
    for dz_h in (-22.5, 22.5):
        pb.circle([u_c + 8.0, z_mid + dz_h], diameter="cam_m2_d")
    pb.finish_sketch()
    pb.extrude(10.0, operation="cut", name="CameraThruHoles", targets=["CameraHolder"])

    # 2. Hex nut pockets on front/back face (depth 2.1 mm into front face nd = 50.0..52.1)
    pb.sketch(tilted_plane, offset=2.4, name="CameraNutPocketsSketch")
    # M3 hex nut pockets (AF = 5.8 mm) on the 4 M3 holes
    for dz_h in (-22.5, -10.0, 10.0, 22.5):
        pb.polyline(_hex_pts(u_c, z_mid + dz_h, 5.8), closed=True)
    # M2 hex nut pockets (AF = 4.3 mm) on the 8 USB camera M2 holes
    for du_h in (-14.0, 14.0):
        for dz_h in (-14.0, 14.0):
            pb.polyline(_hex_pts(u_c + du_h, z_mid + dz_h, 4.3), closed=True)
    for du_h in (-7.0, 7.0):
        for dz_h in (-10.5, 10.5):
            pb.polyline(_hex_pts(u_c + du_h, z_mid + dz_h, 4.3), closed=True)
    # 2x counterbores (D=4.4 mm) on the upper corner M2 holes
    for dz_h in (-22.5, 22.5):
        pb.circle([u_c + 8.0, z_mid + dz_h], diameter=4.4)
    pb.finish_sketch()
    pb.extrude(4.0, operation="cut", name="CameraNutPockets", targets=["CameraHolder"])

    pb.print_face("CameraHolder", [10.0, 82.0, 0.0])
    pb.appearance(["CameraHolder"], "#2c3e50", pbr={"metallic": 0.0, "roughness": 0.5, "dielectric_ior": 1.5})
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
