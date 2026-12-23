#!/usr/bin/env python3
"""Parametric SolidCraft model of Base_SO101."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from sc_helpers import PartBuilder, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/SO-ARM100/STEP/SO101/Base_SO101.step")
DEFAULT_OUT = ROOT / "so101" / "parts" / "base.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("Base_SO101")

    # Coordinate frame and envelope parameters
    pb.param("wing_half_x", "55.4625 mm")   # x: -55.4625 -> +55.4625
    pb.param("flange_y_rib", "0.0 mm")      # front raised ribs at y = 0.0
    pb.param("flange_y_face", "2.4 mm")     # recessed front channels at y = 2.4
    pb.param("flange_y_back", "17.5 mm")    # back of mounting flange
    pb.param("z_bottom", "-16.0 mm")
    pb.param("z_top", "71.0 mm")

    # Central motor pedestal parameters
    pb.param("collar_half_x", "22.35 mm")   # front collar y: 17.5 -> 37.0
    pb.param("collar_y_end", "37.0 mm")
    pb.param("cradle_half_x", "17.35 mm")   # rear cradle y: 37.0 -> 72.0 (mates with Base_motor_holder)
    pb.param("cradle_y_end", "72.0 mm")
    pb.param("cradle_inner_x", "12.35 mm")  # motor pocket inner half-width
    pb.param("pocket_y_start", "35.2 mm")
    pb.param("pocket_y_end", "57.3 mm")

    # Mounting & motor fastener parameters
    pb.param("bolt_dia", "5.0 mm")          # 4 table/clamp mounting holes
    pb.param("shaft_bore_dia", "11.0 mm")   # 2 central wire/shaft through bores
    pb.param("side_screw_dia", "1.5 mm")    # 2 side self-tapping holes for Base_motor_holder
    pb.param("motor_screw_dia", "2.0 mm")
    pb.param("motor_cb_dia", "4.0 mm")

    # 1. Wide double-wing mounting flange extruded from y=0.0 to y=17.5 (full rib height)
    #    XZ plane: sketch_x = X, sketch_y = -Z, normal = +Y
    pb.sketch("XZ", offset="flange_y_rib", name="FlangeWingsXZ")
    pb.polyline(
        [
            ["-43.265", "-z_bottom"],
            ["43.265", "-z_bottom"],
            ["43.265", "-0.804"],
            ["wing_half_x", "-21.796"],
            ["wing_half_x", "-29.812"],
            ["31.9", "-z_top"],
            ["23.8", "-z_top"],
            ["10.5", "-47.842"],
            ["10.5", "-27.978"],
            ["-10.5", "-27.978"],
            ["-10.5", "-47.842"],
            ["-23.8", "-z_top"],
            ["-31.9", "-z_top"],
            ["-wing_half_x", "-29.812"],
            ["-wing_half_x", "-21.796"],
            ["-43.265", "-0.804"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("flange_y_back - flange_y_rib", operation="new", name="FlangeWings", body_name="Base")

    # 1b. Cut recessed front face channels (y: 0.0 -> 2.4), leaving vertical 3.0 mm grip ribs flush with wing edges
    pb.sketch("XZ", offset="flange_y_rib - 0.5", name="FrontChannelCutSketch")
    # Center recessed face (x: -14.4 .. +14.4)
    pb.rect_two_point(["-14.375", "-(z_top + 1)"], ["14.375", "-(z_bottom - 1)"])
    # Recessed channels between vertical ribs on both wings
    channel_x_ranges = [
        (15.136, 22.313),
        (25.313, 30.250),
        (33.250, 40.427),
        (43.427, 48.364),
        (51.364, 56.000),
    ]
    for x0, x1 in channel_x_ranges:
        pb.rect_two_point([f"{x0}", "-(z_top + 1)"], [f"{x1}", "-(z_bottom - 1)"])
        pb.rect_two_point([f"{-x1}", "-(z_top + 1)"], [f"{-x0}", "-(z_bottom - 1)"])
    pb.finish_sketch()
    pb.extrude("flange_y_face + 0.5", operation="cut", name="FrontGripChannels")

    # 1c. Four table/clamp mounting holes through the wings (D=5.0)
    pb.sketch("XZ", offset="flange_y_rib - 1", name="WingBoltHolesSketch")
    for sx in (-1, 1):
        for cx, cz in ((31.75, -7.5), (27.776, 62.275)):
            pb.circle([f"{sx*cx}", f"{-cz}"], diameter="bolt_dia")
    pb.finish_sketch()
    pb.extrude("flange_y_back + 2", operation="cut", name="WingBoltHoles")

    # 1d. Decorative diamond ventilation cutouts along the recessed wing channels (y: 0 -> 17.5)
    pb.sketch("XZ", offset="flange_y_rib - 1", name="WingDiamondsSketch")
    for sx in (-1, 1):
        for cx, zs in (
            (18.7, (-4.0, 10.0, 24.0, 38.0, 52.0)),
            (27.8, (3.0, 17.0, 31.0, 45.0)),
            (36.8, (-4.0, 10.0, 24.0, 38.0, 52.0)),
            (45.9, (10.0, 24.0, 38.0)),
        ):
            for cz in zs:
                pb.polyline(
                    [
                        [f"{sx*cx} - 2.3", f"{-cz}"],
                        [f"{sx*cx}", f"{-cz} - 4.0"],
                        [f"{sx*cx} + 2.3", f"{-cz}"],
                        [f"{sx*cx}", f"{-cz} + 4.0"],
                    ],
                    closed=True,
                )
    pb.finish_sketch()
    pb.extrude("flange_y_back + 2", operation="cut", name="WingDiamonds")

    # 2. Central motor pedestal: front collar (y: 17.5 -> 37.0, x: +-22.35)
    #    35-deg angled shoulder: 0.8192*x + 0.5736*z = 22.327 -> at x=22.35, z=7.004; at x=9.2, z=25.785
    pb.sketch("XZ", offset="flange_y_back - 1", name="FrontCollarXZ")
    pb.polyline(
        [
            ["-collar_half_x", "-z_bottom"],
            ["collar_half_x", "-z_bottom"],
            ["collar_half_x", "-7.004"],
            ["9.2", "-25.785"],
            ["5.5", "-29.5"],
            ["-5.5", "-29.5"],
            ["-9.2", "-25.785"],
            ["-collar_half_x", "-7.004"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("collar_y_end - flange_y_back + 1", operation="join", name="FrontPedestalCollar")

    # 3. Rear motor cradle (y: 37.0 -> 72.0, x: +-17.35, matching Base_motor_holder inner pocket)
    #    At x=17.35 on 35-deg shoulder: z = 14.145
    pb.sketch("XZ", offset="collar_y_end - 1", name="RearCradleXZ")
    pb.polyline(
        [
            ["-cradle_half_x", "-z_bottom"],
            ["cradle_half_x", "-z_bottom"],
            ["cradle_half_x", "-14.145"],
            ["9.2", "-25.785"],
            ["5.5", "-30.5"],
            ["-5.5", "-30.5"],
            ["-9.2", "-25.785"],
            ["-cradle_half_x", "-14.145"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("cradle_y_end - collar_y_end + 1", operation="join", name="RearMotorCradle")

    # 4. Inner pedestal through-cutouts (open top and bottom for motor drop-in and wiring):
    # 4a. Front cable/shaft pocket (y: 9.4 -> 28.2, x: -9.5 -> +9.5, through Z)
    pb.box(
        "19.0",
        "18.8",
        "52.0",
        corner=["-9.5", "9.4", "z_bottom - 2.0"],
        operation="cut",
        name="FrontThroughCavity",
    )
    # Front screw-access horizontal channels (R=4.0 at x=+-10.25, z=12.4, y: 2.0 -> 28.2)
    for sx in (-1, 1):
        pb.cylinder(
            "26.4",
            radius="4.0",
            base=[f"{sx*10.25}", "2.0", "12.4"],
            axis=[0, 1, 0],
            operation="cut",
            name=f"FrontScrewChannel_{'R' if sx > 0 else 'L'}",
        )
    # Front center arch cutout above z=8.5 (between front ribs, x=-7..+7, y=0..10)
    pb.box(
        "14.0",
        "10.5",
        "20.0",
        corner=["-7.0", "-0.5", "16.0"],
        operation="cut",
        name="FrontCenterArchCut",
    )

    # 4b. Main rear STS3215 motor pocket (y: 35.2 -> 57.3, x: +-12.35, open through Z!)
    pb.box(
        "2*cradle_inner_x",
        "pocket_y_end - pocket_y_start",
        "52.0",
        corner=["-cradle_inner_x", "pocket_y_start", "z_bottom - 2.0"],
        operation="cut",
        name="MainMotorPocket",
    )
    # Upper pocket expansion for motor mounting flanges (y: 30.2 -> 62.0, x: +-12.35, z: 10.0 -> 35.0)
    pb.box(
        "2*cradle_inner_x",
        "31.8",
        "25.0",
        corner=["-cradle_inner_x", "30.2", "10.0"],
        operation="cut",
        name="MotorFlangePocket",
    )
    # Upper wire relief recess inside rear wall (y: 57.3 -> 63.1, x: -7.0 -> +7.0, z: 10.0 -> 35.0)
    pb.box(
        "14.0",
        "6.0",
        "25.0",
        corner=["-7.0", "57.1", "10.0"],
        operation="cut",
        name="RearUpperRelief",
    )

    # 5. All 8 functional holes matching reference STEP exact centers & diameters:
    # 5a. Two D=11.0 central shaft/cable bores along Y at (0, 0) through mid wall and rear wall
    pb.cylinder(
        "9.0",
        diameter="shaft_bore_dia",
        base=["0.0", "27.5", "0.0"],
        axis=[0, 1, 0],
        operation="cut",
        name="MidWallShaftBore",
    )
    pb.cylinder(
        "16.0",
        diameter="shaft_bore_dia",
        base=["0.0", "56.5", "0.0"],
        axis=[0, 1, 0],
        operation="cut",
        name="RearWallShaftBore",
    )

    # 5b. Two M2 motor mounting holes in mid bridge wall (x=+-10.25, z=12.4, y=28.2..30.2)
    for sx in (-1, 1):
        pb.cylinder(
            "4.0",
            diameter="motor_screw_dia",
            base=[f"{sx*10.25}", "27.5", "12.4"],
            axis=[0, 1, 0],
            operation="cut",
            name=f"MidMotorHole_{'R' if sx > 0 else 'L'}",
        )

    # 5c. Two counterbored M2 motor mounting holes in rear wall (y=72.0 -> 62.0, x=+-10.5, z=15.9)
    for sx in (-1, 1):
        pb.cylinder(
            "11.0",
            diameter="motor_screw_dia",
            base=[f"{sx*10.5}", "cradle_y_end + 0.5", "15.9"],
            axis=[0, -1, 0],
            operation="cut",
            name=f"RearMotorHole_{'R' if sx > 0 else 'L'}",
        )
        pb.cylinder(
            "8.3",
            diameter="motor_cb_dia",
            base=[f"{sx*10.5}", "cradle_y_end + 0.5", "15.9"],
            axis=[0, -1, 0],
            operation="cut",
            name=f"RearMotorCB_{'R' if sx > 0 else 'L'}",
        )

    # 5d. Two side M1.5 self-tapping holes through cradle side walls (y=48.1, z=-4.497758)
    pb.cylinder(
        "cradle_half_x - cradle_inner_x + 1.0",
        diameter="side_screw_dia",
        base=["-cradle_half_x - 0.5", "48.1", "-4.497758"],
        axis=[1, 0, 0],
        operation="cut",
        name="SideMountHoleLeft",
    )
    pb.cylinder(
        "cradle_half_x - cradle_inner_x + 1.0",
        diameter="side_screw_dia",
        base=["cradle_half_x + 0.5", "48.1", "-4.497758"],
        axis=[-1, 0, 0],
        operation="cut",
        name="SideMountHoleRight",
    )

    # 6. Clean outer rounding on the pedestal bottom edges (R=2.5)
    pb.fillet(
        [
            [17.35, 55.0, -16.0],
            [-17.35, 55.0, -16.0],
            [0.0, 72.0, -16.0],
        ],
        "2.5 mm",
        name="PedestalBottomFillets",
    )

    pb.print_face("Base", [0.0, 5.0, -16.0])
    pb.appearance(
        ["Base"],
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
            {"bolt_dia": "5.5 mm"},
            {"shaft_bore_dia": "12.0 mm"},
        ],
    )
