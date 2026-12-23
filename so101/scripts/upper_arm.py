#!/usr/bin/env python3
"""Parametric SolidCraft model of Upper_arm_SO101."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from sc_helpers import PartBuilder, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/SO-ARM100/STEP/SO101/Upper_arm_SO101.step")
DEFAULT_OUT = ROOT / "so101" / "parts" / "upper_arm.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("Upper_arm_SO101")

    # Main link & coordinate frame parameters
    pb.param("x_back", "-65.084989 mm")
    pb.param("x_pivot", "65.084989 mm")
    pb.param("fork_tip_r", "12.0 mm")       # x_max = x_pivot + fork_tip_r = 77.085
    pb.param("arm_width", "24.0 mm")        # y: 0 -> 24.0 (motor housing boss to 24.5)
    pb.param("motor_half_z", "25.0 mm")     # motor end z: -25.0 -> +25.0
    pb.param("fork_half_z", "31.7 mm")      # fork end z: -31.7 -> +31.7
    pb.param("fork_inner_z", "16.7 mm")     # inner fork wall z = +-16.7
    pb.param("horn_recess_d", "1.5 mm")     # horn pocket to z = +-18.2
    pb.param("horn_recess_r", "10.1 mm")
    pb.param("back_wall_y", "4.8 mm")       # motor pocket floor at y = 4.8
    pb.param("edge_fillet_r", "5.0 mm")

    # Fastener parameters
    pb.param("horn_bcd_r", "7.0 mm")        # 45-deg bolt circle (dx=dy=4.9497)
    pb.param("horn_screw_dia", "3.0 mm")
    pb.param("horn_cb_dia", "5.4 mm")
    pb.param("horn_cb_depth", "10.0 mm")
    pb.param("pivot_dia", "3.2 mm")
    pb.param("motor_screw_dia", "2.0 mm")
    pb.param("motor_cb_dia", "4.0 mm")

    # 1. Outer arm profile in XZ extruded along Y (y: 0 -> arm_width)
    #    Uses symmetric flare from x=-24.87 to x=2.66; we then add the +0.5mm motor boss and XY bevel
    pb.sketch("XZ", offset="0", name="OuterArmXZ")
    pb.polyline(
        [
            ["x_back", "motor_half_z"],
            ["-18.5", "motor_half_z"],
            ["9.0", "fork_half_z"],
            ["x_pivot + fork_tip_r", "fork_half_z"],
            ["x_pivot + fork_tip_r", "-fork_half_z"],
            ["9.0", "-fork_half_z"],
            ["-18.5", "-motor_half_z"],
            ["x_back", "-motor_half_z"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("arm_width", operation="new", name="MainArmBody", body_name="Upper_arm")

    # 1b. Round the +X fork end in XY to R = fork_tip_r (12.0 mm centered at (x_pivot, arm_width/2))
    pb.fillet(
        [
            [77.085, 0.0, 0.0],
            [77.085, 24.0, 0.0],
        ],
        "fork_tip_r",
        name="ForkEndRounding",
    )

    # 1c. Slight +0.5 mm raised boss on +Y side of motor housing (y: 24.0 -> 24.5, x: -65.085 -> -29.585)
    pb.box(
        "35.5",
        "0.5",
        "2*motor_half_z",
        corner=["x_back", "arm_width", "-motor_half_z"],
        operation="join",
        name="MotorHousingBossY",
    )

    # 2. Cut the U-shaped fork opening on +X (XZ plane: sketch_x = X, sketch_y = -Z)
    pb.sketch("XZ", offset="-1", name="ForkOpeningSketch")
    pb.polyline(
        [
            ["x_pivot + fork_tip_r + 2", "-fork_inner_z"],
            ["41.085", "-fork_inner_z"],
            ["19.777", "-7.322"],
            ["15.0", "0"],
            ["19.777", "7.322"],
            ["41.085", "fork_inner_z"],
            ["x_pivot + fork_tip_r + 2", "fork_inner_z"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("arm_width + 3", operation="cut", name="ForkOpeningCut")

    # Round the bottom of the fork U-cut (R=8.0 centered at x=23, z=0)
    pb.fillet([[15.0, 12.0, 0.0]], "6.5 mm", name="ForkCrotchFillet")

    # 3. Cut central D-shaped lightening window (x: -35.085 -> -11.085, z: -8 -> +8, rounded +X end R=8)
    pb.sketch("XZ", offset="-1", name="CenterWindowSketch")
    pb.slot_overall(["-35.085", "0"], ["-11.085", "0"], "16.0")
    pb.finish_sketch()
    pb.extrude("arm_width + 3", operation="cut", name="CenterWindowSlot")
    # Square off the -X end of the window to x = -35.085
    pb.box(
        "8.0",
        "arm_width + 3",
        "16.0",
        corner=["-35.085", "-1.5", "-8.0"],
        operation="cut",
        name="CenterWindowSquareLeft",
    )

    # 4. Cut motor housing pocket at -X end (opens toward +Y, floor at y = back_wall_y = 4.8)
    # Main motor body cavity: x = -59.885 .. -35.085, z = -16.4 .. +15.4
    pb.box(
        "24.8",
        "arm_width + 2 - back_wall_y",
        "31.8",
        corner=["-59.885", "back_wall_y", "-16.4"],
        operation="cut",
        name="MotorMainCavity",
    )
    # Upper recessed pocket (+Z): x = -54.485 .. -40.485, z = 15.4 .. 16.5
    pb.box(
        "14.0",
        "arm_width + 2 - back_wall_y",
        "1.5",
        corner=["-54.485", "back_wall_y", "15.0"],
        operation="cut",
        name="MotorTopRecess",
    )
    # Lower recessed pocket (-Z): x = -56.735 .. -38.235, y = 9.8 .. 25.5, z = -18.3 .. -16.4
    pb.box(
        "18.5",
        "16.0",
        "2.2",
        corner=["-56.735", "9.8", "-18.3"],
        operation="cut",
        name="MotorBotRecess",
    )
    # Back wire/end slot through -X wall (x: -66 -> -59.5, y: 4.8 -> 25.5, z: -8 -> +8)
    pb.box(
        "6.5",
        "arm_width + 2 - back_wall_y",
        "16.0",
        corner=["x_back - 1.0", "back_wall_y", "-8.0"],
        operation="cut",
        name="MotorBackSlot",
    )
    # Side relief pocket opening into center window (x: -35.5 -> -29.085, y: 4.8 -> 25.5, z: -13 -> +13)
    pb.box(
        "6.5",
        "arm_width + 2 - back_wall_y",
        "26.0",
        corner=["-35.5", "back_wall_y", "-13.0"],
        operation="cut",
        name="MotorFrontRelief",
    )

    # 5. Horn recess pockets on both inner fork faces (z = +16.7..+18.2 and z = -18.2..-16.7)
    for sign, tag in ((1, "Top"), (-1, "Bot")):
        z_start = "fork_inner_z - 0.2" if sign > 0 else "-(fork_inner_z + horn_recess_d)"
        pb.sketch("XY", offset=z_start, name=f"HornPocket{tag}Sketch")
        pb.circle(["x_pivot", "arm_width/2"], radius="horn_recess_r")
        pb.finish_sketch()
        pb.extrude("horn_recess_d + 0.2", operation="cut", name=f"HornPocket{tag}")
        # Open the horn recess toward +X
        pb.box(
            "fork_tip_r + 2",
            "2*horn_recess_r",
            "horn_recess_d + 0.2",
            corner=["x_pivot", "arm_width/2 - horn_recess_r", z_start],
            operation="cut",
            name=f"HornEntry{tag}",
        )
        # Inner shaft nut recess (D=6.0, depth 1.5 deeper than horn recess)
        z_nut = "fork_inner_z + horn_recess_d - 0.1" if sign > 0 else "-(fork_inner_z + horn_recess_d + 1.5)"
        pb.cylinder(
            "1.6",
            diameter="6.0",
            base=["x_pivot", "arm_width/2", z_nut],
            axis=[0, 0, 1],
            operation="cut",
            name=f"HornNutRecess{tag}",
        )

    # 6. Four horn mounting counterbored holes on EACH fork arm (+Z and -Z) + center pivot hole on +Z
    #    Bolt circle R=7.0 at 45 deg around (x_pivot=65.085, y=12.0) -> dx=dy=4.949747
    for sign, tag in ((1, "Top"), (-1, "Bot")):
        z_out = "fork_half_z" if sign > 0 else "-fork_half_z"
        pb.sketch("XY", offset=z_out, name=f"HornHoles{tag}Sketch")
        for sx in ("-1", "1"):
            for sy in ("-1", "1"):
                pb.cmd(
                    "sketch.point",
                    {"point": [f"x_pivot + {sx}*horn_bcd_r*0.70710678", f"arm_width/2 + {sy}*horn_bcd_r*0.70710678"]},
                )
        pb.finish_sketch()
        pb.hole(
            sketch=f"HornHoles{tag}Sketch",
            diameter="horn_screw_dia",
            type="counterbore",
            cb_diameter="horn_cb_dia",
            cb_depth="horn_cb_depth",
            depth="fork_half_z - fork_inner_z",
            name=f"HornMountHoles{tag}",
        )

    # Center pivot hole on +Z fork arm (D=3.2 through fork arm)
    pb.cylinder(
        "fork_half_z - fork_inner_z + 1",
        diameter="pivot_dia",
        base=["x_pivot", "arm_width/2", "fork_inner_z - 0.5"],
        axis=[0, 0, 1],
        operation="cut",
        name="CenterPivotHole",
    )

    # 7. Four counterbored M2 motor mounting holes along Z on the motor end
    #    -Z side: (-57.735, 7.2) and (-37.235, 7.2), cb_depth=6.4, through to -16.4 (depth=8.6)
    pb.sketch("XY", offset="-motor_half_z", name="MotorHolesBotSketch")
    pb.cmd("sketch.point", {"point": ["-57.734989", "7.2"]})
    pb.cmd("sketch.point", {"point": ["-37.234989", "7.2"]})
    pb.finish_sketch()
    pb.hole(
        sketch="MotorHolesBotSketch",
        diameter="motor_screw_dia",
        type="counterbore",
        cb_diameter="motor_cb_dia",
        cb_depth="6.4 mm",
        depth="9.0 mm",
        name="MotorHolesBot",
    )
    #    +Z side: (-57.65, 11.0) and (-37.15, 11.0), cb_depth=7.4, through to 15.4 (depth=9.6)
    pb.sketch("XY", offset="motor_half_z", name="MotorHolesTopSketch")
    pb.cmd("sketch.point", {"point": ["-57.65", "11.0"]})
    pb.cmd("sketch.point", {"point": ["-37.15", "11.0"]})
    pb.finish_sketch()
    pb.hole(
        sketch="MotorHolesTopSketch",
        diameter="motor_screw_dia",
        type="counterbore",
        cb_diameter="motor_cb_dia",
        cb_depth="7.4 mm",
        depth="10.0 mm",
        name="MotorHolesTop",
    )

    # 8. 4x4 diamond ventilation cutouts on the y=0..4.8 back wall of the motor pocket
    pb.sketch("XZ", offset="-0.5", name="DiamondVentSketch")
    for cx in (-58.8, -52.2, -45.6, -39.0):
        for cz in (11.8, 3.6, -4.6, -12.8):
            pb.polyline(
                [
                    [f"{cx} - 2.1", f"{-cz}"],
                    [f"{cx}", f"{-cz} - 2.1"],
                    [f"{cx} + 2.1", f"{-cz}"],
                    [f"{cx}", f"{-cz} + 2.1"],
                ],
                closed=True,
            )
    pb.finish_sketch()
    pb.extrude("back_wall_y + 1.5", operation="cut", name="DiamondVents")

    # 9. Cable retention clip on -Z bottom face (z: -31.7 -> -35.6, x: 41.5 -> 50.5, y: 6.0 -> 18.0)
    pb.box(
        "9.0",
        "12.0",
        "4.1",
        corner=["41.5", "6.0", "-35.6"],
        operation="join",
        name="CableClipBody",
    )
    pb.box(
        "9.4",
        "5.0",
        "2.6",
        corner=["41.3", "9.5", "-34.3"],
        operation="cut",
        name="CableClipChannel",
    )
    pb.box(
        "9.4",
        "2.4",
        "2.0",
        corner=["41.3", "10.8", "-35.8"],
        operation="cut",
        name="CableClipOpening",
    )

    # 10. Characteristic R=5.0 outer longitudinal edge fillets on main arm faces
    pb.fillet(
        [
            [35.0, 0.0, 31.7],
            [35.0, 24.0, 31.7],
            [35.0, 0.0, -31.7],
            [35.0, 24.0, -31.7],
            [-45.0, 0.0, 25.0],
            [-45.0, 0.0, -25.0],
        ],
        "edge_fillet_r",
        name="OuterLongitudinalFillets",
    )

    pb.print_face("Upper_arm", [0.0, 0.0, 0.0])
    pb.appearance(
        ["Upper_arm"],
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
