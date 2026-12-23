#!/usr/bin/env python3
"""Parametric SolidCraft model of open-source-leader-arm `rest_pose_holder_base`.

Curved mounting base plate (5.5 mm thick, Z = 5.0..10.5 mm) with:
- Inner C-shaped clearance cutout (R = 10 mm arcs at origin, straight walls at
  Y = ±10 mm, and rear circular arc passing through (10, ±10) and (15.5, 0)).
- Outer contour with R = 23 mm arc at -Y, rectangular foot to (36.5, -23..0),
  and R = 28.900692 mm upper arc meeting X = -3.5 mm.
- Four Ø3.0 mm through mounting holes at (0, ±15), (31.5, -5), and (31.5, -18).
- Raised stop tab on top (X = 9.5..14.5, Y = 20..25, top sloped 10° from Z = 14.6
  at Y = 20 down to Z = 13.718 at Y = 25) with R = 1 mm top-front fillet, R = 1 mm
  vertical (+X, +Y) corner fillet, and R = 1 mm base flares on -X and -Y faces.

Coordinate frame matches reference `rest_pose_holder_base.step`:
  BBox X: [-3.5, 36.5], Y: [-23.0, 28.901], Z: [5.0, 14.408].
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sc_helpers import PartBuilder, REPO_ROOT, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/open-source-leader-arm/cad_files/step/rest_pose_holder_base.step")
DEFAULT_OUT = REPO_ROOT / "open_source_leader_arm" / "parts" / "rest_pose_holder_base.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("rest_pose_holder_base")

    # Core parameters
    pb.param("z0", 5.0, "mm")
    pb.param("plate_t", 5.5, "mm")
    pb.param("mount_hole_d", 3.0, "mm")
    pb.param("lug_corner_r", 1.0, "mm")
    pb.param("lug_x0", 9.5, "mm")
    pb.param("lug_w", 5.0, "mm")

    # Exact outer & inner contour coordinates (matches reference STEP)
    x_left = -3.5
    r_outer_top = math.hypot(14.5, 25.0)  # 28.900692033236812
    r_outer_bot = 23.0
    r_inner = 10.0
    y_top_left = math.sqrt(r_outer_top**2 - x_left**2)   # 28.6879765755621
    y_bot_left = -math.sqrt(r_outer_bot**2 - x_left**2)  # -22.7321358433386
    y_in_left = math.sqrt(r_inner**2 - x_left**2)        # 9.3674969975976

    # Inner rear arc through (10, 10), (15.5, 0), (10, -10)
    # Center (cx_arc, 0): (10 - cx)^2 + 100 = (15.5 - cx)^2 -> cx = 3.6590909091, r = 11.8409090909
    cx_arc = (15.5**2 - 10.0**2 - 10.0**2) / (2.0 * (15.5 - 10.0))  # 40.25 / 11 = 3.6590909091

    # 1. Main base plate extruded Z = 5.0 .. 10.5
    pb.sketch("XY", offset="z0", name="BasePlateSketch")
    # f2: arc R=23 from (-3.5, -22.732) CCW to (0, -23)
    pb.cmd("sketch.arc.center_point", {
        "center": [0.0, 0.0],
        "start": [x_left, y_bot_left],
        "end": [0.0, -r_outer_bot],
    })
    # f3, f4, f5: bottom, right, and step edges
    pb.cmd("sketch.line", {
        "points": [
            [0.0, -r_outer_bot],
            [36.5, -r_outer_bot],
            [36.5, 0.0],
            [r_outer_top, 0.0],
        ],
        "closed": False,
    })
    # f6: upper outer arc R=28.900692 from (r_outer_top, 0) CCW to (-3.5, 28.688)
    pb.cmd("sketch.arc.center_point", {
        "center": [0.0, 0.0],
        "start": [r_outer_top, 0.0],
        "end": [x_left, y_top_left],
    })
    # f7: upper left edge (-3.5, 28.688) -> (-3.5, 9.3675)
    pb.cmd("sketch.line", {
        "points": [[x_left, y_top_left], [x_left, y_in_left]],
        "closed": False,
    })
    # f8: inner top-left arc R=10 CW from (-3.5, 9.3675) to (0, 10)
    pb.cmd("sketch.arc.center_point", {
        "center": [0.0, 0.0],
        "start": [x_left, y_in_left],
        "end": [0.0, r_inner],
        "clockwise": True,
    })
    # f9: inner top wall (0, 10) -> (10, 10)
    pb.cmd("sketch.line", {
        "points": [[0.0, r_inner], [10.0, r_inner]],
        "closed": False,
    })
    # f10: inner rear arc centered at (3.659091, 0) CW from (10, 10) to (10, -10)
    pb.cmd("sketch.arc.center_point", {
        "center": [cx_arc, 0.0],
        "start": [10.0, r_inner],
        "end": [10.0, -r_inner],
        "clockwise": True,
    })
    # f14: inner bottom wall (10, -10) -> (0, -10)
    pb.cmd("sketch.line", {
        "points": [[10.0, -r_inner], [0.0, -r_inner]],
        "closed": False,
    })
    # f0: inner bottom-left arc R=10 CW from (0, -10) to (-3.5, -9.3675)
    pb.cmd("sketch.arc.center_point", {
        "center": [0.0, 0.0],
        "start": [0.0, -r_inner],
        "end": [x_left, -y_in_left],
        "clockwise": True,
    })
    # f1: lower left edge (-3.5, -9.3675) -> (-3.5, -22.732)
    pb.cmd("sketch.line", {
        "points": [[x_left, -y_in_left], [x_left, y_bot_left]],
        "closed": False,
    })
    pb.finish_sketch()

    pb.extrude(
        "plate_t",
        operation="new",
        direction="positive",
        sketch="BasePlateSketch",
        name="BasePlate",
        body_name="rest_pose_holder_base",
    )

    # 2. Raised stop lug on top of plate (X = 9.5..14.5, Y = 20..25, Z = 10.5..14.408)
    # Drawn in YZ plane at X = 9.5, extruded +X by 5.0 mm (includes exact R=1 top-front fillet
    # and the R=1 base flare along -Y from Z=10.5 to 11.0).
    # Top sloped face: normal [0, sin(a), cos(a)] passing through (Y=25, Z=13.718)
    # Exact slope angle from reference STEP: sin_a = 0.173717918, cos_a = 0.984795453
    sin_a = 0.17371791797415392
    cos_a = 0.9847954533682236
    z_back = 13.718
    # Center of top-front R=1 fillet: Y = 21.0, tangent to sloped plane
    # d = sin_a * 25.0 + cos_a * z_back
    d_slope = sin_a * 25.0 + cos_a * z_back
    zc_top = (d_slope - 1.0 - sin_a * 21.0) / cos_a  # 13.4081607059011
    y_tan = 21.0 + sin_a * 1.0                       # 21.1737179179741
    z_tan = zc_top + cos_a * 1.0                     # 14.3929561592694
    # Base -Y flare: R=1 arc centered at (Y=19.0, Z=11.0) from Z=10.5 (Y=19.866025) to Z=11.0 (Y=20.0)
    y_flare_bot = 19.0 + math.sqrt(1.0 - 0.5**2)     # 19.8660254037844

    pb.sketch("YZ", offset="lug_x0", name="StopLugSketch")
    pb.cmd("sketch.line", {
        "points": [
            [y_flare_bot, 10.5],
            [25.0, 10.5],
            [25.0, z_back],
            [y_tan, z_tan],
        ],
        "closed": False,
    })
    # Top-front R=1 fillet arc CCW from (y_tan, z_tan) to (20.0, zc_top)
    pb.cmd("sketch.arc.center_point", {
        "center": [21.0, zc_top],
        "start": [y_tan, z_tan],
        "end": [20.0, zc_top],
    })
    # Front vertical face down to base flare start (20.0, 11.0)
    pb.cmd("sketch.line", {
        "points": [[20.0, zc_top], [20.0, 11.0]],
        "closed": False,
    })
    # Base -Y R=1 concave flare CW from (20.0, 11.0) to (y_flare_bot, 10.5)
    pb.cmd("sketch.arc.center_point", {
        "center": [19.0, 11.0],
        "start": [20.0, 11.0],
        "end": [y_flare_bot, 10.5],
        "clockwise": True,
    })
    pb.finish_sketch()

    pb.extrude(
        "lug_w",
        operation="join",
        direction="positive",
        sketch="StopLugSketch",
        name="StopLug",
    )

    # 3. Base -X R=1 concave flare along X=9.366..9.5, Z=10.5..11.0, Y=19.866..25.0
    # XZ plane has sketch x = +X, sketch y = -Z, normal = +Y
    x_flare_bot = 8.5 + math.sqrt(1.0 - 0.5**2)  # 9.3660254037844
    pb.sketch("XZ", offset=y_flare_bot, name="LugSideFlareSketch")
    pb.cmd("sketch.line", {
        "points": [
            [x_flare_bot, -10.5],
            [9.5, -10.5],
            [9.5, -11.0],
        ],
        "closed": False,
    })
    # Center (8.5, -11.0) in XZ (since y_sketch = -Z), start (9.5, -11.0), end (x_flare_bot, -10.5)
    # Angle of start = 0°, angle of end = +30° -> CCW!
    pb.cmd("sketch.arc.center_point", {
        "center": [8.5, -11.0],
        "start": [9.5, -11.0],
        "end": [x_flare_bot, -10.5],
    })
    pb.finish_sketch()

    pb.extrude(
        25.0 - y_flare_bot,
        operation="join",
        direction="positive",
        sketch="LugSideFlareSketch",
        name="LugSideFlare",
    )

    # 4. Vertical R = 1.0 mm corner fillet on outer (+X, +Y) corner of stop lug (14.5, 25.0)
    pb.fillet(
        edges=[[14.5, 25.0, 12.0]],
        radius="lug_corner_r",
        body="rest_pose_holder_base",
        name="LugOuterCornerFillet",
    )

    # 5. Four Ø3.0 mm mounting holes through base plate
    for tag, hx, hy in [
        ("InnerNegY", 0.0, -15.0),
        ("InnerPosY", 0.0, 15.0),
        ("FootUpper", 31.5, -5.0),
        ("FootLower", 31.5, -18.0),
    ]:
        pb.cylinder(
            "plate_t + 1",
            diameter="mount_hole_d",
            base=[hx, hy, "z0 - 0.5"],
            axis=[0, 0, 1],
            operation="cut",
            name=f"MountHole{tag}",
        )

    pb.print_face("rest_pose_holder_base", [20.0, -15.0, 5.0])
    pb.appearance(
        ["rest_pose_holder_base"],
        "#8ab8d4",
        pbr={"metallic": 0.0, "roughness": 0.45, "dielectric_ior": 1.5},
    )
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build_part,
        DEFAULT_OUT,
        ref_step=REF_STEP,
        param_tests=[
            {"mount_hole_d": "3.2 mm", "lug_corner_r": "1.2 mm"},
            {"plate_t": "6.0 mm"},
        ],
    )
