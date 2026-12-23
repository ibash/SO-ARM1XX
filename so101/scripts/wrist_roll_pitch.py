#!/usr/bin/env python3
"""Parametric SolidCraft model of Wrist_Roll_Pitch_SO101."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from sc_helpers import PartBuilder, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/SO-ARM100/STEP/SO101/Wrist_Roll_Pitch_SO101.step")
DEFAULT_OUT = ROOT / "so101" / "parts" / "wrist_roll_pitch.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("Wrist_Roll_Pitch_SO101")

    # Coordinate frame and envelope parameters
    pb.param("fork_outer_x", "27.1 mm")     # fork ears x = +-18.1 .. +-27.1
    pb.param("fork_inner_x", "18.1 mm")
    pb.param("fork_half_y", "12.0 mm")      # fork ear width y = -12 .. +12
    pb.param("z_pivot", "28.0 mm")
    pb.param("fork_tip_r", "12.0 mm")       # z_max = 40.0
    pb.param("box_x_max", "35.2 mm")
    pb.param("box_half_y", "15.0 mm")       # motor housing outer y = -15 .. +15
    pb.param("box_inner_y", "12.4 mm")      # motor cavity inner y = -12.4 .. +12.4
    pb.param("box_z_bot", "-34.4 mm")
    pb.param("box_z_inner_bot", "-30.3 mm")
    pb.param("deck_z", "1.5 mm")            # ceiling of motor cavity
    pb.param("deck_top_z", "4.8 mm")        # top surface of bridge deck

    # Fastener & recess parameters
    pb.param("horn_bcd_r", "7.0 mm")
    pb.param("fork_screw_dia", "3.2 mm")
    pb.param("fork_cb_dia", "5.4 mm")
    pb.param("fork_cb_depth", "6.0 mm")
    pb.param("bearing_recess_dia", "8.4 mm")
    pb.param("motor_screw_dia", "2.0 mm")
    pb.param("motor_cb_dia", "4.0 mm")

    # 1. Curved lower motor housing belly extruded along Y (y: -15.0 -> +15.0)
    #    XZ plane: sketch_x = X, sketch_y = -Z
    pb.sketch("XZ", offset="-box_half_y", name="LowerHousingXZ")
    pb.polyline(
        [
            ["-fork_outer_x", "6.9"],
            ["-24.0", "14.5"],
            ["-16.5", "22.0"],
            ["-5.0", "28.5"],
            ["10.0", "33.0"],
            ["18.0", "-box_z_bot"],
            ["box_x_max", "-box_z_bot"],
            ["box_x_max", "-deck_top_z"],
            ["-fork_outer_x", "-deck_top_z"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("2*box_half_y", operation="new", name="LowerMotorHousing", body_name="Wrist_Roll_Pitch")

    # Taper the -X front half of the belly slightly in XY so it blends cleanly into y=+-12 fork ears
    pb.sketch("XY", offset="box_z_bot - 1", name="FrontSideTrimSketch")
    pb.polyline(
        [
            ["-fork_outer_x - 1", "fork_half_y"],
            ["-fork_outer_x - 1", "box_half_y + 1"],
            ["18.1", "box_half_y + 1"],
            ["18.1", "box_half_y"],
            ["-13.0", "fork_half_y"],
        ],
        closed=True,
    )
    pb.polyline(
        [
            ["-fork_outer_x - 1", "-fork_half_y"],
            ["-fork_outer_x - 1", "-(box_half_y + 1)"],
            ["18.1", "-(box_half_y + 1)"],
            ["18.1", "-box_half_y"],
            ["-13.0", "-fork_half_y"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("45.0", operation="cut", name="BellySideTaper")

    # 2. Hollow motor cavity opening toward +X (y: -12.4 -> +12.4, z: -30.3 -> 1.5, x: -16.5 -> 36.2)
    pb.sketch("XZ", offset="-box_inner_y", name="MotorCavityXZ")
    pb.polyline(
        [
            ["-16.5", "-deck_z"],
            ["box_x_max + 2", "-deck_z"],
            ["box_x_max + 2", "-box_z_inner_bot"],
            ["9.8", "-box_z_inner_bot"],
            ["-2.0", "25.0"],
            ["-14.0", "17.0"],
            ["-16.5", "11.0"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("2*box_inner_y", operation="cut", name="MotorCavityCut")

    # 3. Join the two vertical fork ears (z: -6.9..40.0 on -X, z: 1.5..40.0 on +X, y: -12..+12)
    # 3a. -X fork ear (x: -27.1 -> -18.1, rounded top R=12 at z=28)
    pb.sketch("YZ", offset="-fork_outer_x", name="LeftForkEarSketch")
    pb.polyline(
        [
            ["-fork_half_y", "-6.9"],
            ["fork_half_y", "-6.9"],
            ["fork_half_y", "z_pivot + fork_tip_r"],
            ["-fork_half_y", "z_pivot + fork_tip_r"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("fork_outer_x - fork_inner_x", operation="join", name="LeftForkEar")

    # 3b. +X fork ear (x: 18.1 -> 27.1, plus curved rear gusset down to x=35.2, z=3.9)
    pb.sketch("YZ", offset="fork_inner_x", name="RightForkEarSketch")
    pb.polyline(
        [
            ["-fork_half_y", "deck_z"],
            ["fork_half_y", "deck_z"],
            ["fork_half_y", "z_pivot + fork_tip_r"],
            ["-fork_half_y", "z_pivot + fork_tip_r"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("fork_outer_x - fork_inner_x", operation="join", name="RightForkEar")

    # Rear gusset buttress behind +X fork ear (x: 27.1 -> 35.2, z: 1.5 -> 25.5, y: -12 -> +12)
    pb.sketch("XZ", offset="-fork_half_y", name="RightForkGussetXZ")
    pb.polyline(
        [
            ["fork_outer_x - 1", "-deck_z"],
            ["box_x_max", "-deck_z"],
            ["box_x_max", "-3.9"],
            ["32.5", "-10.5"],
            ["29.0", "-18.0"],
            ["fork_outer_x", "-25.5"],
            ["fork_outer_x - 1", "-25.5"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("2*fork_half_y", operation="join", name="RightForkGusset")

    # Round the top corners of both fork ears (R = fork_tip_r = 12.0 centered at y=0, z=28)
    pb.fillet(
        [
            [-22.6, 12.0, 40.0],
            [-22.6, -12.0, 40.0],
            [22.6, 12.0, 40.0],
            [22.6, -12.0, 40.0],
        ],
        "fork_tip_r",
        name="ForkEarTopRounds",
    )

    # Outer longitudinal blend fillets along the vertical outer edges of both fork ears (R=5.0)
    pb.fillet(
        [
            [-27.1, 12.0, 15.0],
            [-27.1, -12.0, 15.0],
        ],
        "5.0 mm",
        name="LeftForkSideFillets",
    )

    # 4. Inner step & horn recess on -X fork ear (x: -18.1 -> -16.6 below z=18)
    pb.box(
        "1.5",
        "2*fork_half_y",
        "20.0",
        corner=["-fork_inner_x", "-fork_half_y", "-2.0"],
        operation="join",
        name="LeftForkInnerPad",
    )
    pb.cylinder(
        "2.0",
        radius="10.0",
        base=["-fork_inner_x - 0.2", "0.0", "z_pivot"],
        axis=[1, 0, 0],
        operation="cut",
        name="LeftForkHornPocket",
    )

    # 5. Top deck lightening window (cuts through z=1.5..4.8 deck into motor cavity)
    pb.sketch("XY", offset="deck_top_z + 1", name="TopDeckWindowSketch")
    pb.polyline(
        [
            ["-2.0", "0.0"],
            ["6.0", "-8.5"],
            ["11.0", "-6.0"],
            ["11.0", "6.0"],
            ["6.0", "8.5"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("deck_top_z - deck_z + 2", direction="negative", operation="cut", name="TopDeckWindow")

    # 6. Twin 45-deg diagonal ventilation slots on both +-Y motor housing walls
    pb.sketch("XZ", offset="-box_half_y - 1", name="SideVentSlotsSketch")
    for z0 in (-21.0, -9.5):
        pb.polyline(
            [
                ["12.0", f"{-(z0)}"],
                ["22.0", f"{-(z0 + 9.0)}"],
                ["26.0", f"{-(z0 + 9.0)}"],
                ["26.0", f"{-(z0 + 5.0)}"],
                ["16.0", f"{-(z0 - 4.0)}"],
                ["12.0", f"{-(z0 - 1.0)}"],
            ],
            closed=True,
        )
    pb.finish_sketch()
    pb.extrude("2*box_half_y + 2", operation="cut", name="SideVentSlots")

    # 7. Side cable clip on -Y wall (y: -20.0 -> -12.8, fused into tapered belly wall outside -12.4 cavity)
    pb.box(
        "14.0",
        "7.2",
        "11.0",
        corner=["-9.0", "-20.0", "-20.0"],
        operation="join",
        name="SideCableClipBody",
    )
    # Wire pocket and narrow slot opening toward -Y
    pb.box(
        "6.0",
        "3.5",
        "12.0",
        corner=["-5.0", "-18.5", "-20.5"],
        operation="cut",
        name="SideCableClipPocket",
    )
    pb.box(
        "2.4",
        "3.0",
        "12.0",
        corner=["-3.2", "-20.5", "-20.5"],
        operation="cut",
        name="SideCableClipOpening",
    )

    # 8. Small bottom cable tab under motor housing (z: -37.828 -> -34.2, x: 11.5 -> 19.0, y: -4.5 -> +4.5)
    pb.box(
        "7.5",
        "9.0",
        "3.8",
        corner=["11.5", "-4.5", "-37.828"],
        operation="join",
        name="BottomAlignmentTab",
    )

    # 9. All 12 mounting & bearing holes:
    # 9a. 4 counterbored M3.2 holes on -X fork ear (from x=-27.1 inward)
    pb.sketch("YZ", offset="-fork_outer_x", name="LeftForkHolesSketch")
    for sy in ("-1", "1"):
        for sz in ("-1", "1"):
            pb.cmd(
                "sketch.point",
                {"point": [f"{sy}*horn_bcd_r*0.70710678", f"z_pivot + {sz}*horn_bcd_r*0.70710678"]},
            )
    pb.finish_sketch()
    pb.hole(
        sketch="LeftForkHolesSketch",
        diameter="fork_screw_dia",
        type="counterbore",
        cb_diameter="fork_cb_dia",
        cb_depth="fork_cb_depth",
        depth="fork_outer_x - fork_inner_x",
        name="LeftForkHoles",
    )

    # 9b. 4 counterbored M3.2 holes on +X fork ear (drilled via YZ extrudes to handle curved gusset cleanly)
    pb.sketch("YZ", offset="fork_inner_x - 1", name="RightForkThroughSketch")
    for sy in ("-1", "1"):
        for sz in ("-1", "1"):
            pb.circle(
                [f"{sy}*horn_bcd_r*0.70710678", f"z_pivot + {sz}*horn_bcd_r*0.70710678"],
                diameter="fork_screw_dia",
            )
    pb.finish_sketch()
    pb.extrude("14.0", operation="cut", name="RightForkThrough")

    pb.sketch("YZ", offset="fork_inner_x + 3.0", name="RightForkCBSketch")
    for sy in ("-1", "1"):
        for sz in ("-1", "1"):
            pb.circle(
                [f"{sy}*horn_bcd_r*0.70710678", f"z_pivot + {sz}*horn_bcd_r*0.70710678"],
                diameter="fork_cb_dia",
            )
    pb.finish_sketch()
    pb.extrude("10.0", operation="cut", name="RightForkCB")

    # 9c. Two blind D=8.4 x 2.0 bearing/horn boss recesses on inner fork faces (x=+-18.1, y=0, z=28.0)
    pb.cylinder(
        "2.2",
        diameter="bearing_recess_dia",
        base=["-fork_inner_x + 0.2", "0.0", "z_pivot"],
        axis=[-1, 0, 0],
        operation="cut",
        name="LeftBearingRecess",
    )
    pb.cylinder(
        "2.2",
        diameter="bearing_recess_dia",
        base=["fork_inner_x - 0.2", "0.0", "z_pivot"],
        axis=[1, 0, 0],
        operation="cut",
        name="RightBearingRecess",
    )

    # 9d. Two counterbored M2 motor mounting holes on bottom face (z=-34.4 upward)
    pb.sketch("XY", offset="box_z_bot", name="BottomMotorHolesSketch")
    pb.cmd("sketch.point", {"point": ["29.0", "-10.25"]})
    pb.cmd("sketch.point", {"point": ["29.0", "10.25"]})
    pb.finish_sketch()
    pb.hole(
        sketch="BottomMotorHolesSketch",
        diameter="motor_screw_dia",
        type="counterbore",
        cb_diameter="motor_cb_dia",
        cb_depth="1.6 mm",
        depth="box_z_inner_bot - box_z_bot",
        name="BottomMotorHoles",
    )

    pb.print_face("Wrist_Roll_Pitch", [27.0, 0.0, -34.4])
    pb.appearance(
        ["Wrist_Roll_Pitch"],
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
            {"fork_screw_dia": "3.4 mm"},
            {"bearing_recess_dia": "8.8 mm"},
        ],
    )
