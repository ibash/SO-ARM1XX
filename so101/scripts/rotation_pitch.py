#!/usr/bin/env python3
"""Parametric SolidCraft model of Rotation_Pitch_SO101."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from sc_helpers import PartBuilder, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/SO-ARM100/STEP/SO101/Rotation_Pitch_SO101.step")
DEFAULT_OUT = ROOT / "so101" / "parts" / "rotation_pitch.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("Rotation_Pitch_SO101")

    # Coordinate frame and envelope parameters
    pb.param("x_back", "-59.8 mm")
    pb.param("x_pivot", "-12.0 mm")
    pb.param("fork_tip_r", "12.0 mm")       # x_max = 0.0
    pb.param("y_front", "0.2 mm")
    pb.param("y_fork_back", "56.4 mm")
    pb.param("y_housing_max", "84.4 mm")
    pb.param("fork_t_front", "9.8 mm")      # y: 0.2 -> 10.0
    pb.param("fork_t_back", "10.0 mm")      # y: 46.4 -> 56.4
    pb.param("spine_half_z", "19.71 mm")
    pb.param("housing_half_z", "23.0 mm")
    pb.param("housing_wall_x", "4.8 mm")    # x: -59.8 -> -55.0

    # Fastener parameters
    pb.param("horn_bcd_r", "7.0 mm")
    pb.param("fork_screw_dia", "3.2 mm")
    pb.param("fork_cb_dia", "5.4 mm")
    pb.param("pivot_dia", "3.2 mm")
    pb.param("back_screw_dia", "1.5 mm")
    pb.param("motor_screw_dia", "2.0 mm")
    pb.param("motor_cb_dia", "4.0 mm")

    # 1. Main tapered yoke body extruded along Y (y: 0.2 -> 56.4)
    #    XZ plane: sketch_x = X, sketch_y = -Z
    pb.sketch("XZ", offset="y_front", name="YokeOuterXZ")
    pb.polyline(
        [
            ["x_back", "spine_half_z"],
            ["-53.3", "spine_half_z"],
            ["-29.19", "10.46"],
            ["x_pivot", "fork_tip_r"],
            ["0.0", "fork_tip_r"],
            ["0.0", "-fork_tip_r"],
            ["x_pivot", "-fork_tip_r"],
            ["-29.19", "-10.46"],
            ["-53.3", "-spine_half_z"],
            ["x_back", "-spine_half_z"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("y_fork_back - y_front", operation="new", name="MainYokeBody", body_name="Rotation_Pitch")

    # Round the +X fork tip to R=12.0 centered at (x=-12.0, z=0.0)
    pb.fillet(
        [[0.0, 28.3, 12.0], [0.0, 28.3, -12.0]],
        "fork_tip_r",
        name="ForkTipRounding",
    )

    # Chamfer the front-back (-X, -Y) corner at (-59.8, 0.2)
    pb.sketch("XY", offset="-housing_half_z - 1", name="CornerChamferSketch")
    pb.polyline(
        [
            ["x_back - 1", "y_front - 1"],
            ["-47.25", "y_front - 1"],
            ["-47.25", "y_front"],
            ["x_back", "11.5"],
            ["x_back - 1", "11.5"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("2*housing_half_z + 2", operation="cut", name="FrontCornerChamfer")

    # 2. Cut U-shaped yoke interior between the two fork arms (y: 10.0 -> 46.4)
    pb.box(
        "40.0",
        "y_fork_back - fork_t_back - (y_front + fork_t_front)",
        "2*spine_half_z + 4",
        corner=["-35.0", "y_front + fork_t_front", "-spine_half_z - 2"],
        operation="cut",
        name="ForkCenterCut",
    )
    # Deeper side relief pockets at y: 10.0..14.5 and 42.5..46.4 (to x = -38.8)
    pb.box(
        "4.5",
        "4.5",
        "2*spine_half_z + 4",
        corner=["-38.8", "y_front + fork_t_front", "-spine_half_z - 2"],
        operation="cut",
        name="InnerReliefFront",
    )
    pb.box(
        "4.5",
        "4.0",
        "2*spine_half_z + 4",
        corner=["-38.8", "42.5", "-spine_half_z - 2"],
        operation="cut",
        name="InnerReliefBack",
    )
    # Beveled rooftop spine profile between y=14.5 and y=42.5 (normal [0.749, 0, +-0.6626])
    pb.sketch("XZ", offset="14.5", name="SpineBevelCutSketch")
    pb.polyline(
        [
            ["-35.0", "0.0"],
            ["-52.0", "-19.2"],
            ["-34.0", "-22.0"],
            ["-34.0", "22.0"],
            ["-52.0", "19.2"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("28.0", operation="cut", name="SpineBevelCut")

    # 3. Rear motor housing block on +Y side (x: -59.8 -> -35.8, y: 56.4 -> 84.4, z: -23.0 -> +23.0)
    pb.box(
        "24.0",
        "y_housing_max - y_fork_back",
        "2*housing_half_z",
        corner=["x_back", "y_fork_back", "-housing_half_z"],
        operation="join",
        name="RearMotorHousing",
    )
    # Small bridging rib on +X side of motor housing down to y=56.4 (x: -35.8 -> -30.3, y: 56.4 -> 65.4, z: -10.1 -> 10.1)
    pb.box(
        "6.5",
        "9.0",
        "20.2",
        corner=["-36.8", "y_fork_back", "-10.1"],
        operation="join",
        name="HousingTransitionRib",
    )

    # Outer rounding on rear motor housing (R=5.0 along Y edges, R=3.0 on back edge)
    pb.fillet(
        [
            [-59.8, 70.0, 23.0],
            [-59.8, 70.0, -23.0],
            [-35.8, 70.0, 23.0],
            [-35.8, 70.0, -23.0],
        ],
        "5.0 mm",
        name="HousingLongFillets",
    )
    pb.fillet(
        [
            [-47.8, 56.4, 23.0],
            [-47.8, 56.4, -23.0],
        ],
        "3.0 mm",
        name="HousingFrontBlend",
    )

    # Cut inner motor pocket opening toward +X and +Y (leaving solid wall at x=-59.8..-55.0 and y=56.4..65.4)
    pb.box(
        "21.0",
        "20.0",
        "33.0",
        corner=["x_back + housing_wall_x", "65.4", "-16.7"],
        operation="cut",
        name="RearMotorPocket",
    )
    # Upper step inside motor pocket (z: 16.3 -> 18.2, x: -51.8 -> -35.0, y: 70.4 -> 82.4)
    pb.box(
        "17.0",
        "12.0",
        "2.2",
        corner=["-51.8", "70.4", "16.0"],
        operation="cut",
        name="RearMotorPocketStep",
    )

    # 4. Horn recess on inner face of +Y fork arm (y: 45.2 -> 46.4, R=10.1 around (-12, 0))
    #    Add 1.2 mm inner pad from y=45.2 to 46.4 behind x=-17.4, then pocket R=10.1
    pb.box(
        "17.0",
        "1.2",
        "22.0",
        corner=["-35.0", "45.2", "-11.0"],
        operation="join",
        name="BackForkInnerStep",
    )
    pb.cylinder(
        "2.0",
        radius="10.1",
        base=["x_pivot", "44.8", "0.0"],
        axis=[0, 1, 0],
        operation="cut",
        name="BackForkHornPocket",
    )

    # 5. All 15 mounting holes:
    # 5a. Four blind M1.5 horn mounting holes on -X back wall (x=-59.8, depth=6.0)
    for hy in (21.25, 46.65):
        for hz in (-12.7, 12.7):
            pb.cylinder(
                "6.2",
                diameter="back_screw_dia",
                base=["x_back - 0.2", f"{hy}", f"{hz}"],
                axis=[1, 0, 0],
                operation="cut",
                name=f"BackHornHole_{int(hy)}_{int(hz+20)}",
            )

    # 5b. Two counterbored M2 motor mounting holes along Z on rear motor housing
    pb.sketch("XY", offset="housing_half_z", name="MotorHoleTopSketch")
    pb.cmd("sketch.point", {"point": ["-52.85", "67.8"]})
    pb.finish_sketch()
    pb.hole(
        sketch="MotorHoleTopSketch",
        diameter="motor_screw_dia",
        type="counterbore",
        cb_diameter="motor_cb_dia",
        cb_depth="4.5 mm",
        depth="7.0 mm",
        name="MotorHoleTop",
    )
    pb.sketch("XY", offset="-housing_half_z", name="MotorHoleBotSketch")
    pb.cmd("sketch.point", {"point": ["-52.85", "71.6"]})
    pb.finish_sketch()
    pb.hole(
        sketch="MotorHoleBotSketch",
        diameter="motor_screw_dia",
        type="counterbore",
        cb_diameter="motor_cb_dia",
        cb_depth="5.3 mm",
        depth="7.8 mm",
        name="MotorHoleBot",
    )

    # 5c. Four counterbored M3.2 holes on -Y fork arm (y=0.2 -> 10.0)
    #     XZ plane: sketch_x = X, sketch_y = -Z, normal = +Y
    pb.sketch("XZ", offset="y_front", name="FrontForkHolesSketch")
    for sx in ("-1", "1"):
        for sz in ("-1", "1"):
            pb.cmd(
                "sketch.point",
                {"point": [f"x_pivot + {sx}*horn_bcd_r*0.70710678", f"{sz}*horn_bcd_r*0.70710678"]},
            )
    pb.finish_sketch()
    pb.hole(
        sketch="FrontForkHolesSketch",
        diameter="fork_screw_dia",
        type="counterbore",
        cb_diameter="fork_cb_dia",
        cb_depth="6.3 mm",
        depth="fork_t_front",
        name="FrontForkHoles",
    )

    # 5d. Four counterbored M3.2 holes on +Y fork arm (y=56.4 -> 46.4)
    pb.sketch("XZ", offset="y_fork_back", name="BackForkHolesSketch")
    for sx in ("-1", "1"):
        for sz in ("-1", "1"):
            pb.cmd(
                "sketch.point",
                {"point": [f"x_pivot + {sx}*horn_bcd_r*0.70710678", f"{sz}*horn_bcd_r*0.70710678"]},
            )
    pb.finish_sketch()
    pb.hole(
        sketch="BackForkHolesSketch",
        diameter="fork_screw_dia",
        type="counterbore",
        cb_diameter="fork_cb_dia",
        cb_depth="6.5 mm",
        depth="fork_t_back",
        name="BackForkHoles",
    )

    # 5e. Center pivot hole on +Y fork arm (D=3.2 through + D=6.0x2.0 counterbore from inner y=46.4)
    pb.cylinder(
        "fork_t_back + 1",
        diameter="pivot_dia",
        base=["x_pivot", "y_fork_back - fork_t_back - 0.5", "0.0"],
        axis=[0, 1, 0],
        operation="cut",
        name="CenterPivotThrough",
    )
    pb.cylinder(
        "2.5",
        diameter="6.0",
        base=["x_pivot", "y_fork_back - fork_t_back - 0.5", "0.0"],
        axis=[0, 1, 0],
        operation="cut",
        name="CenterPivotCB",
    )

    pb.print_face("Rotation_Pitch", [-59.8, 35.0, 0.0])
    pb.appearance(
        ["Rotation_Pitch"],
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
            {"housing_wall_x": "5.4 mm"},
            {"fork_screw_dia": "3.4 mm"},
        ],
    )
