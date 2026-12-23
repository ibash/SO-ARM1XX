#!/usr/bin/env python3
"""Parametric SolidCraft model of Motor_holder_SO101_Wrist."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from sc_helpers import PartBuilder, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/SO-ARM100/STEP/SO101/Motor_holder_SO101_Wrist.step")
DEFAULT_OUT = ROOT / "so101" / "parts" / "motor_holder_wrist.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("Motor_holder_SO101_Wrist")

    # Sleeve envelope parameters (exact SO101 coordinate frame)
    pb.param("x_min", "-53.849907 mm")
    pb.param("sleeve_len", "28.0 mm")       # x: -53.85 -> -25.85
    pb.param("y_min", "-52.6 mm")
    pb.param("y_max", "-17.0 mm")
    pb.param("z_half", "26.2 mm")           # z: -26.2 -> +26.2
    pb.param("wall", "3.0 mm")
    pb.param("outer_r", "8.0 mm")
    pb.param("inner_r", "5.0 mm")

    # Diamond ventilation grid parameters
    pb.param("diam_dx", "2.45 mm")
    pb.param("diam_dz", "2.40 mm")

    # Mounting screw parameters
    pb.param("screw_dia", "2.0 mm")
    pb.param("cb_dia", "4.0 mm")

    # 1. Outer sleeve profile on YZ plane (rounded rectangle on all 4 corners, R=8.0)
    pb.sketch("YZ", offset="x_min", name="OuterSleeveSketch")
    pb.rect_rounded(["y_min", "-z_half"], ["y_max", "z_half"], "outer_r")
    pb.finish_sketch()
    pb.extrude("sleeve_len", operation="new", name="OuterSleeve", body_name="Motor_holder_Wrist")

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

    # 3. Cable relief step on -X end of bottom-back corner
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

    # 5. Four motor mounting holes along Z (with teardrop tips toward -X)
    pb.sketch("XY", offset="z_half + 1", name="TopHolesSketch")
    pb.circle(["-41.049907", "-26.95"], diameter="cb_dia")
    pb.circle(["-41.049907", "-47.45"], diameter="cb_dia")
    pb.finish_sketch()
    pb.extrude("9.6", direction="negative", operation="cut", name="TopHoleBores")

    pb.sketch("XY", offset="15.0", name="TopBackThroughSketch")
    pb.circle(["-41.049907", "-47.45"], diameter="screw_dia")
    pb.finish_sketch()
    pb.extrude("12.0", operation="cut", name="TopBackThrough")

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

    # Bottom holes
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

    # 6. Triple horizontal wire-routing ribs on -Y lower wall (z = -22.2 .. -17.4, y -> -53.9)
    pb.box(
        "sleeve_len - 1.0",
        "2.2",
        "4.8",
        corner=["x_min", "-53.1", "-22.2"],
        operation="join",
        name="WireRibBase",
    )
    for cz in (-18.2, -19.8, -21.4):
        pb.cylinder(
            "sleeve_len - 1.0",
            radius="0.8",
            base=["x_min", "-53.1", f"{cz}"],
            axis=[1, 0, 0],
            operation="join",
            name=f"WireRib_{abs(int(cz*10))}",
        )

    # 7. Bottom cable retention clip on -Z wall (z: -26.2 -> -30.19, x: -49.28 -> -40.28, y: -36.55 -> -24.20)
    pb.sketch("XZ", offset="-36.55", name="BottomClipSketch")
    # Sloped back ramp on +X, flat bottom at z=-30.19, vertical wall on -X
    pb.polyline(
        [
            ["-49.28", "26.0"],
            ["-40.28", "26.0"],
            ["-44.28", "30.19"],
            ["-49.28", "30.19"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("12.35", operation="join", name="BottomClipBody")

    # Wire channel cutout through bottom clip (centered around y=-30.4)
    pb.sketch("YZ", offset="-49.5", name="BottomClipSlotSketch")
    pb.polyline(
        [
            ["-32.9", "-26.0"],
            ["-27.9", "-26.0"],
            ["-27.9", "-27.6"],
            ["-29.4", "-29.4"],
            ["-29.4", "-30.5"],
            ["-31.4", "-30.5"],
            ["-31.4", "-29.4"],
            ["-32.9", "-27.6"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("10.0", operation="cut", name="BottomClipWireSlot")

    pb.print_face("Motor_holder_Wrist", [-25.85, -18.5, 0.0])
    pb.appearance(
        ["Motor_holder_Wrist"],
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
