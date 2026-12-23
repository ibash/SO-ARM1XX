#!/usr/bin/env python3
"""RB9.01.060.090 Camera spacer — 38x38x2 mm dual-pattern USB camera PCB spacer."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sc_helpers import PartBuilder, standard_cli_main

OUT_SC = Path(__file__).resolve().parents[1] / "parts" / "camera_spacer.sc"


def build() -> PartBuilder:
    pb = PartBuilder("CameraSpacer")

    # Parametric dimensions (mm) matching RB9.01.060.090 Camera spacer (STEP vol = 716.90 mm3)
    pb.param("outer_size", "38.0 mm")       # Outer square width/height
    pb.param("thickness", "2.0 mm")         # Spacer plate thickness
    pb.param("wall_w", "2.0 mm")            # Side wall width
    pb.param("boss_size", "7.0 mm")         # Corner mounting pad size from outer corner
    pb.param("inner_fillet", "1.0 mm")      # Fillet radius on all 12 inner corners
    pb.param("outer_pcd", "34.0 mm")        # Outer 4-hole camera PCB pitch (34x34 mm)
    pb.param("inner_pcd", "28.0 mm")        # Inner 4-hole camera PCB pitch (28x28 mm)
    pb.param("hole_d", "2.2 mm")            # M2 clearance hole diameter

    # 1. Outer square plate centered at origin on Z = 0..thickness
    pb.box(
        "outer_size",
        "outer_size",
        "thickness",
        corner=["-outer_size/2", "-outer_size/2", 0],
        operation="new",
        name="OuterPlate",
        body_name="CameraSpacer",
    )

    # 2. Inner cross-shaped cutout leaving wall_w rails and boss_size corner pads
    # Corner coordinates in terms of half-outer (h = outer_size/2), rail inner edge (r = h - wall_w),
    # and boss inner edge (b = h - boss_size):
    r_expr = "outer_size/2 - wall_w"
    b_expr = "outer_size/2 - boss_size"
    pb.sketch("XY", name="InnerCutoutSketch")
    pb.polyline([
        [f"-({b_expr})", f"-({r_expr})"],
        [f"{b_expr}", f"-({r_expr})"],
        [f"{b_expr}", f"-({b_expr})"],
        [f"{r_expr}", f"-({b_expr})"],
        [f"{r_expr}", f"{b_expr}"],
        [f"{b_expr}", f"{b_expr}"],
        [f"{b_expr}", f"{r_expr}"],
        [f"-({b_expr})", f"{r_expr}"],
        [f"-({b_expr})", f"{b_expr}"],
        [f"-({r_expr})", f"{b_expr}"],
        [f"-({r_expr})", f"-({b_expr})"],
        [f"-({b_expr})", f"-({b_expr})"],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude("thickness + 2", start_offset=-1.0, operation="cut", name="InnerCutout", targets=["CameraSpacer"])

    # 3. Fillet all 12 vertical inner corners by inner_fillet (1.0 mm)
    # At default values: r = 17.0, b = 12.0, z_mid = 1.0
    pb.fillet(
        edges=[
            [-12.0, -17.0, 1.0], [12.0, -17.0, 1.0],
            [12.0, -12.0, 1.0], [17.0, -12.0, 1.0],
            [17.0, 12.0, 1.0], [12.0, 12.0, 1.0],
            [12.0, 17.0, 1.0], [-12.0, 17.0, 1.0],
            [-12.0, 12.0, 1.0], [-17.0, 12.0, 1.0],
            [-17.0, -12.0, 1.0], [-12.0, -12.0, 1.0],
        ],
        radius="inner_fillet",
        body="CameraSpacer",
        name="InnerFillets",
    )

    # 4. Cut the 8 M2 mounting holes (4 on outer_pcd=34mm, 4 on inner_pcd=28mm)
    pb.sketch("XY", name="MountingHolesSketch")
    for sx in (-1, 1):
        for sy in (-1, 1):
            sign_x = "" if sx > 0 else "-"
            sign_y = "" if sy > 0 else "-"
            pb.circle([f"{sign_x}outer_pcd/2", f"{sign_y}outer_pcd/2"], diameter="hole_d")
            pb.circle([f"{sign_x}inner_pcd/2", f"{sign_y}inner_pcd/2"], diameter="hole_d")
    pb.finish_sketch()
    pb.extrude("thickness + 2", start_offset=-1.0, operation="cut", name="MountingHoles", targets=["CameraSpacer"])

    pb.print_face("CameraSpacer", [0.0, 18.0, 0.0])
    pb.appearance(["CameraSpacer"], "#2c3e50", pbr={"metallic": 0.0, "roughness": 0.5, "dielectric_ior": 1.5})
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build,
        OUT_SC,
        param_tests=[
            {"thickness": "3.0 mm"},
            {"hole_d": "2.4 mm"},
        ],
    )
