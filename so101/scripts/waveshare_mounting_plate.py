#!/usr/bin/env python3
"""Parametric SolidCraft model of WaveShare_Mounting_Plate_SO101."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from sc_helpers import PartBuilder, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/SO-ARM100/STEP/SO101/WaveShare_Mounting_Plate_SO101.step")
DEFAULT_OUT = ROOT / "so101" / "parts" / "waveshare_mounting_plate.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("WaveShare_Mounting_Plate_SO101")

    # Main plate parameters
    pb.param("plate_length", "51.0 mm")
    pb.param("plate_width", "42.0 mm")
    pb.param("plate_thickness", "4.0 mm")
    pb.param("corner_radius", "7.0 mm")

    # Dovetail / snap-fit center boss parameters
    pb.param("boss_neck_x", "15.9 mm")
    pb.param("boss_neck_y", "15.8 mm")
    pb.param("boss_neck_h", "1.34 mm")
    pb.param("boss_flare_h", "1.149 mm")
    pb.param("boss_flare_offset", "1.109 mm")
    pb.param("boss_top_h", "1.111 mm")

    # Teardrop mounting hole pattern (for WaveShare servo controller board)
    pb.param("hole_pitch_x", "37.0 mm")
    pb.param("hole_pitch_y", "28.0 mm")
    pb.param("hole_dia", "5.0 mm")

    # 1. Base rounded-rectangle plate on XY plane (Z: 0 -> plate_thickness)
    pb.sketch("XY", name="BasePlateSketch")
    pb.rect_rounded(
        ["-plate_length/2", "-plate_width/2"],
        ["plate_length/2", "plate_width/2"],
        "corner_radius",
    )
    pb.finish_sketch()
    pb.extrude("plate_thickness", operation="new", name="BasePlate", body_name="WaveShare_Mounting_Plate")

    # 2. Dovetail boss neck (Z: plate_thickness -> plate_thickness + boss_neck_h)
    pb.sketch("XY", offset="plate_thickness", name="BossNeckSketch")
    pb.rect_two_point(
        ["-boss_neck_x/2", "-boss_neck_y/2"],
        ["boss_neck_x/2", "boss_neck_y/2"],
    )
    pb.finish_sketch()
    pb.extrude("boss_neck_h", operation="join", name="BossNeck")

    # 3. Dovetail boss flared transition via loft between neck top and flange bottom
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

    # 4. Dovetail boss top flange (Z: plate_thickness + boss_neck_h + boss_flare_h -> 7.6)
    pb.extrude(
        "boss_top_h",
        sketch="BossFlareTopSketch",
        operation="join",
        name="BossTopFlange",
    )

    # 5. Four teardrop mounting holes (circle + 45-deg tangent point toward -Y for overhang printing)
    pb.sketch("XY", offset="plate_thickness", name="HoleCirclesSketch")
    for sx in ("-1", "1"):
        for sy in ("-1", "1"):
            pb.circle([f"{sx}*hole_pitch_x/2", f"{sy}*hole_pitch_y/2"], diameter="hole_dia")
    pb.finish_sketch()
    pb.extrude("plate_thickness", direction="negative", operation="cut", name="HoleCircles")

    # Tangent triangle tips pointing in -Y (sin(44.4 deg) ~= 0.6997, cos ~= 0.7145)
    pb.sketch("XY", offset="plate_thickness", name="TeardropTipsSketch")
    for sx in ("-1", "1"):
        for sy in ("-1", "1"):
            cx = f"{sx}*hole_pitch_x/2"
            cy = f"{sy}*hole_pitch_y/2"
            pb.polyline(
                [
                    [cx, cy],
                    [f"{cx} - hole_dia/2 * 0.7145", f"{cy} - hole_dia/2 * 0.6997"],
                    [cx, f"{cy} - hole_dia/2 / 0.6997"],
                    [f"{cx} + hole_dia/2 * 0.7145", f"{cy} - hole_dia/2 * 0.6997"],
                ],
                closed=True,
            )
    pb.finish_sketch()
    pb.extrude("plate_thickness", direction="negative", operation="cut", name="TeardropTips")

    # Print orientation (flat bottom face on build plate) and matte gray appearance
    pb.print_face("WaveShare_Mounting_Plate", [0.0, 0.0, 0.0])
    pb.appearance(
        ["WaveShare_Mounting_Plate"],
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
            {"hole_dia": "4.5 mm"},
        ],
    )
