#!/usr/bin/env python3
"""Parametric SolidCraft model of Under_arm_SO101."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from sc_helpers import PartBuilder, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/SO-ARM100/STEP/SO101/Under_arm_SO101.step")
DEFAULT_OUT = ROOT / "so101" / "parts" / "under_arm.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("Under_arm_SO101")

    # Main link & coordinate frame parameters
    pb.param("x_back", "-53.849907 mm")
    pb.param("x_pivot", "64.849907 mm")
    pb.param("fork_tip_r", "12.0 mm")       # x_max = 76.85
    pb.param("y_min", "-44.0 mm")
    pb.param("y_max", "-20.0 mm")           # arm width = 24.0 mm, center y = -32.0
    pb.param("motor_half_z", "23.0 mm")     # motor end z: -23.0 -> +23.0
    pb.param("mid_half_z", "26.0 mm")       # mid body z: -26.0 -> +26.0
    pb.param("fork_half_z", "30.2 mm")      # fork outer z: -30.2 -> +30.2
    pb.param("fork_inner_z", "16.7 mm")     # inner fork wall z = +-16.7
    pb.param("horn_recess_d", "1.5 mm")     # horn pocket to z = +-18.2
    pb.param("horn_recess_r", "10.1 mm")
    pb.param("back_wall_y", "4.8 mm")       # solid back wall y = -24.8 -> -20.0
    pb.param("edge_fillet_r", "5.0 mm")

    # Fastener parameters
    pb.param("horn_bcd_r", "7.0 mm")
    pb.param("horn_screw_dia", "3.0 mm")
    pb.param("horn_cb_dia", "5.4 mm")
    pb.param("horn_cb_depth", "8.5 mm")
    pb.param("pivot_dia", "3.2 mm")
    pb.param("motor_screw_dia", "2.0 mm")
    pb.param("motor_cb_dia", "4.0 mm")

    # 1. Outer arm profile in XZ extruded along Y (y: -44.0 -> -20.0)
    #    XZ plane: sketch_x = X, sketch_y = -Z
    pb.sketch("XZ", offset="y_min", name="OuterArmXZ")
    pb.polyline(
        [
            ["x_back", "motor_half_z"],
            ["-25.85", "motor_half_z"],
            ["-25.85", "mid_half_z"],
            ["14.15", "mid_half_z"],
            ["24.65", "fork_half_z"],
            ["55.083", "fork_half_z"],
            ["x_pivot + fork_tip_r", "20.2"],       # angled -Z clearance bevel on fork tip
            ["x_pivot + fork_tip_r", "-fork_half_z"],
            ["24.65", "-fork_half_z"],
            ["14.15", "-mid_half_z"],
            ["-25.85", "-mid_half_z"],
            ["-25.85", "-motor_half_z"],
            ["x_back", "-motor_half_z"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("y_max - y_min", operation="new", name="MainArmBody", body_name="Under_arm")

    # Round +X fork end in XY to R = fork_tip_r (12.0 mm centered at (x_pivot=64.85, y=-32.0))
    pb.fillet(
        [
            [76.85, -44.0, 0.0],
            [76.85, -20.0, 0.0],
        ],
        "fork_tip_r",
        name="ForkEndRounding",
    )

    # 2. Cut U-shaped fork opening on +X (XZ plane: sketch_x = X, sketch_y = -Z)
    pb.sketch("XZ", offset="y_min - 1", name="ForkOpeningSketch")
    pb.polyline(
        [
            ["x_pivot + fork_tip_r + 2", "-fork_inner_z"],
            ["41.912", "-fork_inner_z"],
            ["19.747", "-7.309"],
            ["15.0", "0"],
            ["19.747", "7.309"],
            ["41.912", "fork_inner_z"],
            ["x_pivot + fork_tip_r + 2", "fork_inner_z"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("y_max - y_min + 2", operation="cut", name="ForkOpeningCut")

    pb.fillet([[15.0, -32.0, 0.0]], "6.5 mm", name="ForkCrotchFillet")

    # 3. Cut central D-shaped lightening window (x: -34.85 -> -2.85, z: -8 -> +8, rounded +X end R=8)
    pb.sketch("XZ", offset="y_min - 1", name="CenterWindowSketch")
    pb.slot_overall(["-34.85", "0"], ["-2.85", "0"], "16.0")
    pb.finish_sketch()
    pb.extrude("y_max - y_min + 2", operation="cut", name="CenterWindowSlot")
    pb.box(
        "8.0",
        "y_max - y_min + 2",
        "16.0",
        corner=["-34.85", "y_min - 1", "-8.0"],
        operation="cut",
        name="CenterWindowSquareLeft",
    )

    # 4. Cut motor housing pocket at -X end (opens toward -Y, leaving solid wall y = -24.8 -> -20.0)
    # Main motor pocket: x = -53.85 .. -34.85, y = -45.0 .. -24.8, z = -16.4 .. +15.4
    pb.box(
        "20.0",
        "y_max - back_wall_y - (y_min - 1.0)",
        "31.8",
        corner=["x_back - 1.0", "y_min - 1.0", "-16.4"],
        operation="cut",
        name="MotorMainCavity",
    )
    # Upper step (+Z): z = 15.4 .. 16.6, y = -45.0 .. -30.2
    pb.box(
        "20.0",
        "-30.2 - (y_min - 1.0)",
        "1.6",
        corner=["x_back - 1.0", "y_min - 1.0", "15.0"],
        operation="cut",
        name="MotorTopStep",
    )
    # Lower step (-Z): x = -51.85 .. -39.85, y = -45.0 .. -28.0, z = -18.3 .. -16.4
    pb.box(
        "12.0",
        "-28.0 - (y_min - 1.0)",
        "2.2",
        corner=["-51.85", "y_min - 1.0", "-18.3"],
        operation="cut",
        name="MotorBotStep",
    )
    # Front relief behind back wall (x: -35.0 -> -28.85, y: -45.0 -> -24.8, z: -13 -> +13)
    pb.box(
        "6.2",
        "y_max - back_wall_y - (y_min - 1.0)",
        "26.0",
        corner=["-35.0", "y_min - 1.0", "-13.0"],
        operation="cut",
        name="MotorFrontRelief",
    )

    # 5. Horn recess pockets on both inner fork faces (z = +-16.7 .. +-18.2)
    for sign, tag in ((1, "Top"), (-1, "Bot")):
        z_start = "fork_inner_z - 0.2" if sign > 0 else "-(fork_inner_z + horn_recess_d)"
        pb.sketch("XY", offset=z_start, name=f"HornPocket{tag}Sketch")
        pb.circle(["x_pivot", "(y_min + y_max)/2"], radius="horn_recess_r")
        pb.finish_sketch()
        pb.extrude("horn_recess_d + 0.2", operation="cut", name=f"HornPocket{tag}")
        pb.box(
            "fork_tip_r + 2",
            "2*horn_recess_r",
            "horn_recess_d + 0.2",
            corner=["x_pivot", "(y_min + y_max)/2 - horn_recess_r", z_start],
            operation="cut",
            name=f"HornEntry{tag}",
        )
        z_nut = "fork_inner_z + horn_recess_d - 0.1" if sign > 0 else "-(fork_inner_z + horn_recess_d + 1.5)"
        pb.cylinder(
            "1.6",
            diameter="6.0",
            base=["x_pivot", "(y_min + y_max)/2", z_nut],
            axis=[0, 0, 1],
            operation="cut",
            name=f"HornNutRecess{tag}",
        )

    # 5b. Characteristic R=5.0 outer longitudinal edge fillets BEFORE drilling horn counterbores
    pb.cmd(
        "solid.fillet",
        {
            "edges": [
                [40.0, -20.0, 30.2],
                [40.0, -44.0, 30.2],
                [-5.0, -20.0, 26.0],
                [-5.0, -44.0, 26.0],
                [-5.0, -20.0, -26.0],
                [-5.0, -44.0, -26.0],
            ],
            "radius": "edge_fillet_r",
            "name": "OuterLongitudinalFillets",
        },
    )
    pb.cmd(
        "solid.fillet",
        {
            "edges": [
                [35.0, -20.0, -30.2],
                [35.0, -44.0, -30.2],
            ],
            "radius": "4.0 mm",
            "name": "BotForkLongFillets",
        },
    )

    # 6. Four horn mounting counterbored holes on EACH fork arm (+Z and -Z) + center pivot on +Z
    #    +Z fork arm (flat top at z = +30.2)
    pb.sketch("XY", offset="fork_half_z", name="HornHolesTopSketch")
    for sx in ("-1", "1"):
        for sy in ("-1", "1"):
            pb.cmd(
                "sketch.point",
                {"point": [f"x_pivot + {sx}*horn_bcd_r*0.70710678", f"(y_min + y_max)/2 + {sy}*horn_bcd_r*0.70710678"]},
            )
    pb.finish_sketch()
    pb.hole(
        sketch="HornHolesTopSketch",
        diameter="horn_screw_dia",
        type="counterbore",
        cb_diameter="horn_cb_dia",
        cb_depth="horn_cb_depth",
        depth="fork_half_z - fork_inner_z",
        name="HornMountHolesTop",
    )

    # -Z fork arm (slanted outer face on +X side; drill upward from z = -31.0 using sketch extrudes)
    pb.sketch("XY", offset="-fork_half_z - 1", name="HornHolesBotThroughSketch")
    for sx in ("-1", "1"):
        for sy in ("-1", "1"):
            pb.circle(
                [f"x_pivot + {sx}*horn_bcd_r*0.70710678", f"(y_min + y_max)/2 + {sy}*horn_bcd_r*0.70710678"],
                diameter="horn_screw_dia",
            )
    pb.finish_sketch()
    pb.extrude("fork_half_z - fork_inner_z + 2", operation="cut", name="HornHolesBotThrough")

    pb.sketch("XY", offset="-fork_half_z - 1", name="HornHolesBotCBSketch")
    for sx in ("-1", "1"):
        for sy in ("-1", "1"):
            pb.circle(
                [f"x_pivot + {sx}*horn_bcd_r*0.70710678", f"(y_min + y_max)/2 + {sy}*horn_bcd_r*0.70710678"],
                diameter="horn_cb_dia",
            )
    pb.finish_sketch()
    pb.extrude("horn_cb_depth + 1.0", operation="cut", name="HornHolesBotCB")

    # Center pivot hole on +Z fork arm
    pb.cylinder(
        "fork_half_z - fork_inner_z + 1",
        diameter="pivot_dia",
        base=["x_pivot", "(y_min + y_max)/2", "fork_inner_z - 0.5"],
        axis=[0, 0, 1],
        operation="cut",
        name="CenterPivotHole",
    )

    # 7. Two counterbored M2 motor mounting holes along Z on the motor end
    #    +Z: (-41.05, -26.95, 23.0), cb_depth=5.4, depth=7.6
    pb.sketch("XY", offset="motor_half_z", name="MotorHoleTopSketch")
    pb.cmd("sketch.point", {"point": ["-41.049907", "-26.95"]})
    pb.finish_sketch()
    pb.hole(
        sketch="MotorHoleTopSketch",
        diameter="motor_screw_dia",
        type="counterbore",
        cb_diameter="motor_cb_dia",
        cb_depth="5.4 mm",
        depth="8.0 mm",
        name="MotorHoleTop",
    )
    #    -Z: (-37.25, -26.95, -23.0), cb_depth=4.4, depth=6.6
    pb.sketch("XY", offset="-motor_half_z", name="MotorHoleBotSketch")
    pb.cmd("sketch.point", {"point": ["-37.249907", "-26.95"]})
    pb.finish_sketch()
    pb.hole(
        sketch="MotorHoleBotSketch",
        diameter="motor_screw_dia",
        type="counterbore",
        cb_diameter="motor_cb_dia",
        cb_depth="4.4 mm",
        depth="7.0 mm",
        name="MotorHoleBot",
    )

    # 8. 2x4 diamond ventilation cutouts on the y=-24.8..-20.0 solid back wall
    pb.sketch("XZ", offset="y_max - back_wall_y - 1", name="DiamondVentSketch")
    for cx in (-44.85, -34.85):
        for cz in (11.8, 3.6, -4.6, -12.8):
            pb.polyline(
                [
                    [f"{cx} - 2.3", f"{-cz}"],
                    [f"{cx}", f"{-cz} - 2.3"],
                    [f"{cx} + 2.3", f"{-cz}"],
                    [f"{cx}", f"{-cz} + 2.3"],
                ],
                closed=True,
            )
    pb.finish_sketch()
    pb.extrude("back_wall_y + 2", operation="cut", name="DiamondVents")

    # 9. Cable retention clip on -Z bottom face (z: -30.2 -> -34.2, x: 44.2 -> 53.2, y: -37.5 -> -24.5)
    pb.box(
        "9.0",
        "13.0",
        "4.2",
        corner=["44.2", "-37.5", "-34.2"],
        operation="join",
        name="CableClipBody",
    )
    pb.box(
        "9.4",
        "5.2",
        "2.6",
        corner=["44.0", "-33.6", "-32.9"],
        operation="cut",
        name="CableClipChannel",
    )
    pb.box(
        "9.4",
        "2.4",
        "2.0",
        corner=["44.0", "-32.2", "-34.4"],
        operation="cut",
        name="CableClipOpening",
    )

    pb.print_face("Under_arm", [0.0, -20.0, 0.0])
    pb.appearance(
        ["Under_arm"],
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
            {"back_wall_y": "5.4 mm"},
            {"horn_screw_dia": "3.2 mm"},
        ],
    )
