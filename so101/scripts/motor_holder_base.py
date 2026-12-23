#!/usr/bin/env python3
"""Parametric SolidCraft model of Motor_holder_SO101_Base."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from sc_helpers import PartBuilder, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/SO-ARM100/STEP/SO101/Motor_holder_SO101_Base.step")
DEFAULT_OUT = ROOT / "so101" / "parts" / "motor_holder_base.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("Motor_holder_SO101_Base")

    # Sleeve envelope parameters (exact SO101 coordinate frame)
    pb.param("x_min", "-53.849907 mm")
    pb.param("sleeve_len", "28.0 mm")       # x: -53.85 -> -25.85
    pb.param("y_min", "-52.6 mm")
    pb.param("y_max", "-17.0 mm")
    pb.param("z_half", "26.2 mm")           # z: -26.2 -> +26.2
    pb.param("wall", "3.0 mm")
    pb.param("outer_r", "8.0 mm")
    pb.param("inner_r", "5.0 mm")
    pb.param("bot_chamfer", "8.0 mm")

    # Diamond ventilation grid parameters
    pb.param("diam_dx", "2.45 mm")
    pb.param("diam_dz", "2.40 mm")

    # Top/bottom M2 & M4 motor mounting screw parameters
    pb.param("screw_dia", "2.0 mm")
    pb.param("cb_dia", "4.0 mm")

    # 1. Outer sleeve profile on YZ plane (sketch x=+Y, sketch y=+Z, normal=+X)
    pb.sketch("YZ", offset="x_min", name="OuterSleeveSketch")
    pb.rect_two_point(["y_min", "-z_half"], ["y_max", "z_half"])
    pb.finish_sketch()
    pb.extrude("sleeve_len", operation="new", name="OuterSleeve", body_name="Motor_holder_Base")

    # Round 3 outer corners (R=8.0) and chamfer bottom-back (-Y,-Z) corner (8.0 mm)
    pb.fillet(
        [
            [-39.85, -17.0, 26.2],
            [-39.85, -17.0, -26.2],
            [-39.85, -52.6, 26.2],
        ],
        "outer_r",
        name="OuterCornerFillets",
    )
    pb.chamfer(
        [[-39.85, -52.6, -26.2]],
        "bot_chamfer",
        name="BottomBackChamfer",
    )

    # 2. Inner motor cavity cutout (leaves top-back and bottom-back screw bosses intact)
    pb.sketch("YZ", offset="x_min - 1", name="InnerPocketSketch")
    pb.polyline(
        [
            ["y_min + wall", "-16.4"],
            ["-46.0", "-16.4"],
            ["-46.0", "-18.3"],
            ["-44.0", "-18.3"],
            ["-44.0", "-(z_half - wall)"],
            ["y_max - wall", "-(z_half - wall)"],
            ["y_max - wall", "z_half - wall"],
            ["-44.2", "z_half - wall"],
            ["-44.2", "15.4"],
            ["y_min + wall", "15.4"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("sleeve_len + 2", operation="cut", name="InnerMotorPocket")

    # Inner +Y corner fillets (R=5.0)
    pb.fillet(
        [[-39.85, -20.0, 23.2], [-39.85, -20.0, -23.2]],
        "inner_r",
        name="InnerCornerFillets",
    )

    # 3. Cable relief step on -X end of bottom-back corner (x: -53.85 -> -51.85)
    pb.box(
        "2.5",
        "22.0",
        "10.0",
        corner=["x_min - 0.5", "-48.2", "-26.4"],
        operation="cut",
        name="CableReliefNotch",
    )

    # 4. Diamond ventilation cutouts through both Y walls (2 columns x 4 rows)
    pb.sketch("XZ", offset="y_min - 1", name="DiamondVentSketch")
    for cx in (-44.85, -34.85):
        for cz in (11.8, 3.6, -4.6, -12.8):
            # XZ plane: sketch_x = X, sketch_y = -Z
            pb.polyline(
                [
                    [f"{cx} - diam_dx", f"{-cz}"],
                    [f"{cx}", f"{-cz} - diam_dz"],
                    [f"{cx} + diam_dx", f"{-cz}"],
                    [f"{cx}", f"{-cz} + diam_dz"],
                ],
                closed=True,
            )
    pb.finish_sketch()
    pb.extrude("y_max - y_min + 2", operation="cut", name="DiamondVents")

    # 5. Four motor mounting holes along Z (with teardrop tips toward -X for 3D printing)
    # 5a. Top-front clearance hole D=4.0 at (-41.05, -26.95, +26.2)
    pb.sketch("XY", offset="z_half + 1", name="TopHolesSketch")
    pb.circle(["-41.049907", "-26.95"], diameter="cb_dia")
    pb.circle(["-41.049907", "-47.45"], diameter="cb_dia")
    pb.finish_sketch()
    pb.extrude("9.6", direction="negative", operation="cut", name="TopHoleBores")

    # Top-back M2 through hole D=2.0 from z=15.4 to z=26.2
    pb.sketch("XY", offset="15.0", name="TopBackThroughSketch")
    pb.circle(["-41.049907", "-47.45"], diameter="screw_dia")
    pb.finish_sketch()
    pb.extrude("12.0", operation="cut", name="TopBackThrough")

    # Teardrop tips pointing -X on top holes
    pb.sketch("XY", offset="z_half + 1", name="TopTeardropSketch")
    for cy in (-26.95, -47.45):
        pb.polyline(
            [
                ["-41.049907", f"{cy}"],
                ["-41.049907 - cb_dia/2 * 0.707", f"{cy} + cb_dia/2 * 0.707"],
                ["-41.049907 - cb_dia/2 * 1.414", f"{cy}"],
                ["-41.049907 - cb_dia/2 * 0.707", f"{cy} - cb_dia/2 * 0.707"],
            ],
            closed=True,
        )
    pb.finish_sketch()
    pb.extrude("9.6", direction="negative", operation="cut", name="TopTeardropTips")

    # 5b. Bottom-front clearance hole D=4.0 at (-37.25, -26.95, -26.2)
    #     Bottom-back counterbore D=4.0 + M2 through at (-37.25, -47.45, -26.2..-16.4)
    pb.sketch("XY", offset="-z_half - 1", name="BotHolesSketch")
    pb.circle(["-37.249907", "-26.95"], diameter="cb_dia")
    pb.circle(["-37.249907", "-47.45"], diameter="cb_dia")
    pb.finish_sketch()
    pb.extrude("8.6", operation="cut", name="BotHoleBores")

    pb.sketch("XY", offset="-z_half - 1", name="BotBackThroughSketch")
    pb.circle(["-37.249907", "-47.45"], diameter="screw_dia")
    pb.finish_sketch()
    pb.extrude("11.5", operation="cut", name="BotBackThrough")

    pb.sketch("XY", offset="-z_half - 1", name="BotTeardropSketch")
    for cy in (-26.95, -47.45):
        pb.polyline(
            [
                ["-37.249907", f"{cy}"],
                ["-37.249907 - cb_dia/2 * 0.707", f"{cy} + cb_dia/2 * 0.707"],
                ["-37.249907 - cb_dia/2 * 1.414", f"{cy}"],
                ["-37.249907 - cb_dia/2 * 0.707", f"{cy} - cb_dia/2 * 0.707"],
            ],
            closed=True,
        )
    pb.finish_sketch()
    pb.extrude("8.6", operation="cut", name="BotTeardropTips")

    # 6. Twin angled cable retention clips on the 45-deg bottom-back chamfer
    #    Plane sits slightly inside the 45-deg chamfer; x_dir x y_dir = [0, -1/sqrt2, -1/sqrt2] (outward)
    pb.sketch(
        {
            "origin": [-44.5, -47.9, -21.5],
            "x_dir": [1.0, 0.0, 0.0],
            "y_dir": [0.0, -0.70710678, 0.70710678],
        },
        name="ChamferClipsSketch",
    )
    # Left clip (near x=-47) and right clip (near x=-40)
    pb.rect_two_point(["-6.2", "-4.5"], ["-1.2", "4.5"])
    pb.rect_two_point(["0.8", "-4.5"], ["6.8", "4.5"])
    pb.finish_sketch()
    pb.extrude("5.85", direction="positive", operation="join", name="ChamferCableClips")

    pb.print_face("Motor_holder_Base", [-25.85, -18.5, 0.0])
    pb.appearance(
        ["Motor_holder_Base"],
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
            {"wall": "3.4 mm"},
            {"screw_dia": "2.2 mm"},
        ],
    )
