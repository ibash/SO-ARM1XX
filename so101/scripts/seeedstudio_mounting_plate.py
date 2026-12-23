#!/usr/bin/env python3
"""Parametric SolidCraft model of Seeedstudio_Mounting_Plate_SO101."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from sc_helpers import PartBuilder, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/SO-ARM100/STEP/SO101/Seeedstudio_Mounting_Plate_SO101.step")
DEFAULT_OUT = ROOT / "so101" / "parts" / "seeedstudio_mounting_plate.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("Seeedstudio_Mounting_Plate_SO101")

    # Main plate parameters
    pb.param("plate_length", "51.0 mm")
    pb.param("plate_width", "42.0 mm")
    pb.param("plate_thickness", "4.0 mm")
    pb.param("corner_radius", "7.0 mm")

    # Dovetail / snap-fit center boss parameters
    pb.param("boss_neck_x", "15.9 mm")
    pb.param("boss_neck_y", "15.8 mm")
    pb.param("boss_neck_h", "1.34 mm")
    pb.param("boss_flare_h", "1.20 mm")
    pb.param("boss_flare_offset", "1.159 mm")
    pb.param("boss_top_h", "1.06 mm")

    # Seeed Studio servo board counterbored mounting hole pattern
    pb.param("hole_x_offset", "6.367118 mm")
    pb.param("hole_pitch_x", "16.5 mm")
    pb.param("hole_pitch_y", "21.0 mm")
    pb.param("hole_dia", "2.1 mm")
    pb.param("hole_cb_dia", "3.6 mm")
    pb.param("hole_cb_depth", "2.0 mm")

    # 1. Base rounded-rectangle plate on XY plane (Z: 0 -> plate_thickness)
    pb.sketch("XY", name="BasePlateSketch")
    pb.rect_rounded(
        ["-plate_length/2", "-plate_width/2"],
        ["plate_length/2", "plate_width/2"],
        "corner_radius",
    )
    pb.finish_sketch()
    pb.extrude("plate_thickness", operation="new", name="BasePlate", body_name="Seeedstudio_Mounting_Plate")

    # 2. Dovetail boss neck
    pb.sketch("XY", offset="plate_thickness", name="BossNeckSketch")
    pb.rect_two_point(
        ["-boss_neck_x/2", "-boss_neck_y/2"],
        ["boss_neck_x/2", "boss_neck_y/2"],
    )
    pb.finish_sketch()
    pb.extrude("boss_neck_h", operation="join", name="BossNeck")

    # 3. Dovetail boss flared transition via loft
    pb.sketch("XY", offset="plate_thickness + boss_neck_h", name="BossFlareBotSketch")
    pb.rect_two_point(
        ["-boss_neck_x/2", "-boss_neck_y/2"],
        ["boss_neck_x/2", "boss_neck_y/2"],
    )
    pb.finish_sketch()

    pb.sketch("XY", offset="plate_thickness + boss_neck_h + boss_flare_h", name="BossFlareTopSketch")
    pb.rect_two_point(
        ["-(boss_neck_x/2 + boss_flare_offset)", "-(boss_neck_y/2 + boss_flare_offset)"],
        ["boss_neck_x/2 + boss_flare_offset", "boss_neck_y/2 + boss_flare_offset"],
    )
    pb.finish_sketch()

    pb.cmd(
        "solid.loft",
        {
            "sections": [
                {"sketch": "BossFlareBotSketch"},
                {"sketch": "BossFlareTopSketch"},
            ],
            "operation": "join",
            "name": "BossFlare",
        },
    )

    # 4. Dovetail boss top flange
    pb.extrude(
        "boss_top_h",
        sketch="BossFlareTopSketch",
        operation="join",
        name="BossTopFlange",
    )

    # 5. Four counterbored through holes from top face (z = plate_thickness)
    pb.sketch("XY", offset="plate_thickness", name="BoardHolesSketch")
    for x_expr in ("hole_x_offset", "hole_x_offset + hole_pitch_x"):
        for y_expr in ("-hole_pitch_y/2", "hole_pitch_y/2"):
            pb.cmd("sketch.point", {"point": [x_expr, y_expr]})
    pb.finish_sketch()
    pb.hole(
        sketch="BoardHolesSketch",
        diameter="hole_dia",
        type="counterbore",
        cb_diameter="hole_cb_dia",
        cb_depth="hole_cb_depth",
        name="BoardMountHoles",
    )

    pb.print_face("Seeedstudio_Mounting_Plate", [0.0, 0.0, 0.0])
    pb.appearance(
        ["Seeedstudio_Mounting_Plate"],
        "#d8d8d5",
        pbr={"metallic": 0.0, "roughness": 0.55, "dielectric_ior": 1.5},
    )
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build_part,
        DEFAULT_OUT,
        ref_step=REF_STEP,
        param_tests=[
            {"plate_thickness": "5.0 mm"},
            {"hole_dia": "2.4 mm"},
        ],
    )
