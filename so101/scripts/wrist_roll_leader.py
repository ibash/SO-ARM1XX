#!/usr/bin/env python3
"""Parametric SolidCraft recreation of SO-101 Leader Wrist Roll (Wrist_Roll_SO101).

Reference: SO-ARM100/STEP/SO101/Leader_Specific/Wrist_Roll_SO101.step
BBox: X=[-35.2, 30.0], Y=[-24.0, 28.0], Z=[-1.0, 41.85] (65.2 x 52.0 x 42.85 mm)
Volume: ~39,820 mm3

Architecture:
1. Base mounting plate (Z = 5.0..11.0) with R10 front corners, rear tapered flanks,
   R3 perimeter edge fillets, and the +Y cable-routing keyhole clip (out to Y=28).
2. Underside wrist-roll horn boss (Z = -1.0..5.0): R12 boss with R10x1mm bottom
   socket lip, rear 42-deg chamfered buttress, and +Y anti-rotation stop tab.
3. Top horn recess pocket (R12.25, Z = 9.0..11.0) and 5 horn mounting holes
   (center D5.4 through + 4x M3 CB D6.0x6.0 / D3.2 through on R7.0 BCD at 45 deg).
4. Upper STS3215 servo motor housing (Z = 11.0..37.95): asymmetric slanted front
   cheeks (+Y at 20 deg, -Y extended forward at 27 deg), 15-deg upper side bevels,
   32mm-wide motor cavity with +Y/-Y side flange recesses, rear D10 wire hole, and
   4x counterbored M2 side servo mounting holes.
5. Top 18-deg dovetail mounting boss (Z = 37.95..41.85) with 42-deg rear ramp and
   18-deg angled D1.2 pilot hole mating with Handle_SO101.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sc_helpers import PartBuilder, REPO_ROOT, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/SO-ARM100/STEP/SO101/Leader_Specific/Wrist_Roll_SO101.step")
DEFAULT_OUT = REPO_ROOT / "so101" / "parts" / "wrist_roll_leader.sc"


def _outer_housing_xy_points(x_front: float, dy: float = 0.0) -> list[list[float]]:
    """Return symmetric tapered rear + rectangular front outer XY profile points.

    Rear flat at X = -35.2 (Y = +/-7.6), slanted flanks (n = [-0.5672, +/-0.8236],
    d = 27.252) meeting Y = +/-24.0 at X = -13.18 (rounded with R8 around X=-10.71).
    """
    return [
        [x_front, -24.0 + dy],
        [-13.18, -24.0 + dy],
        [-35.20, -8.84 + dy],
        [-35.20, 8.84 + dy],
        [-13.18, 24.0 + dy],
        [x_front, 24.0 + dy],
    ]


def build_wrist_roll_housing(
    pb: PartBuilder,
    body_name: str,
    *,
    dy: float = 0.0,
    dz: float = 0.0,
    top_z: float = 37.95,
) -> None:
    """Build the shared SO-101 Wrist Roll base plate, horn boss, and STS3215 servo housing.

    Used by both Wrist_Roll_SO101 (dy=0, dz=0, top_z=37.95) and
    Wrist_Roll_Follower_SO101 (dy=-0.218214, dz=+0.949706, top_z=38.0).
    """
    # Shared housing parameters
    pb.param("base_z", f"{5.0 + dz:.6f}", "mm")           # Base plate bottom Z
    pb.param("base_thick", "6.0", "mm")                   # Base plate thickness (floor Z=5..11)
    pb.param("housing_top_z", f"{top_z:.6f}", "mm")       # Top of servo motor housing
    pb.param("housing_half_w", "24.0", "mm")              # Outer half-width in Y
    pb.param("pocket_half_w", "16.0", "mm")               # Inner STS3215 pocket half-width (32 mm)
    pb.param("pocket_back_x", "-15.0", "mm")              # Back wall of servo pocket
    pb.param("pocket_ceil_z", f"{35.75 + dz:.6f}", "mm")  # Ceiling of servo pocket
    pb.param("horn_boss_r", "12.0", "mm")                 # Underside circular horn boss radius
    pb.param("horn_recess_d", "24.5", "mm")               # Top circular recess diameter
    pb.param("horn_recess_depth", "2.0", "mm")            # Top recess depth below floor
    pb.param("horn_center_d", "5.4", "mm")                # Center horn screw clearance
    pb.param("horn_bcd_r", "7.0", "mm")                   # 4x M3 horn bolt circle radius
    pb.param("horn_bolt_d", "3.2", "mm")                  # M3 clearance
    pb.param("horn_cb_d", "6.0", "mm")                    # M3 socket head counterbore
    pb.param("horn_cb_depth", "6.0", "mm")                # Counterbore depth from Z=9+dz
    pb.param("wire_hole_d", "10.0", "mm")                 # Rear servo cable pass-through
    pb.param("servo_screw_d", "2.0", "mm")                # M2 servo mounting hole
    pb.param("servo_cb_d", "4.0", "mm")                   # M2 screw head counterbore

    # ------------------------------------------------------------------
    # 1. Base plate (Z = 5+dz .. 11+dz) with R10 front corners & +Y cable clip
    # ------------------------------------------------------------------
    pb.sketch("XY", offset="base_z", name="BasePlateSketch")
    pb.polyline(
        [
            [30.0, -24.0 + dy],
            [-13.18, -24.0 + dy],
            [-35.20, -8.84 + dy],
            [-35.20, 8.84 + dy],
            [-13.18, 24.0 + dy],
            # +Y cable clip protrusion: 45-deg ramp from (-1.17, 24) to (2.83, 28) -> (12.25, 28) -> (12.25, 24)
            [-1.166, 24.0 + dy],
            [2.834, 28.0 + dy],
            [12.250, 28.0 + dy],
            [12.250, 24.0 + dy],
            [30.0, 24.0 + dy],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude(
        "base_thick",
        sketch="BasePlateSketch",
        operation="new",
        name="BasePlate",
        body_name=body_name,
    )

    # Round vertical corners of base plate: front R10, rear flanks R8, rear corners R4
    pb.fillet(
        edges=[
            [30.0, -24.0 + dy, 8.0 + dz],
            [30.0, 24.0 + dy, 8.0 + dz],
        ],
        radius=10.0,
        body=body_name,
        name="BaseFrontCornerFillets",
    )
    pb.fillet(
        edges=[
            [-13.18, -24.0 + dy, 8.0 + dz],
            [-13.18, 24.0 + dy, 8.0 + dz],
        ],
        radius=8.0,
        body=body_name,
        name="BaseFlankCornerFillets",
    )
    pb.fillet(
        edges=[
            [-35.20, -8.84 + dy, 8.0 + dz],
            [-35.20, 8.84 + dy, 8.0 + dz],
        ],
        radius=4.5,
        body=body_name,
        name="BaseRearCornerFillets",
    )

    # Cable clip keyhole slot cut through +Y tab (centered at X=6.1, Y=24.9+dy, opening to Y=28+dy)
    pb.sketch("XY", offset="base_z - 1", name="CableClipSlotSketch")
    pb.circle([6.10, 24.85 + dy], radius=2.35)
    pb.rect_two_point([5.05, 24.85 + dy], [7.15, 29.0 + dy])
    pb.finish_sketch()
    pb.extrude(
        "base_thick + 2",
        sketch="CableClipSlotSketch",
        operation="cut",
        targets=[body_name],
        name="CableClipKeyholeCut",
    )

    # ------------------------------------------------------------------
    # 2. Upper Servo Motor Housing (Z = 11+dz .. top_z)
    # ------------------------------------------------------------------
    # Start from full housing block up to housing_top_z, then trim asymmetric front cheeks & top bevels
    pb.sketch("XY", offset="base_z + base_thick", name="HousingOuterSketch")
    pb.polyline(_outer_housing_xy_points(16.0, dy=dy), closed=True)
    pb.finish_sketch()
    pb.extrude(
        "housing_top_z - (base_z + base_thick)",
        sketch="HousingOuterSketch",
        operation="new",
        name="HousingBlock",
        body_name="HousingTemp",
    )

    # Round vertical rear & flank corners on HousingTemp (matching base plate)
    pb.fillet(
        edges=[
            [-13.18, -24.0 + dy, 22.0 + dz],
            [-13.18, 24.0 + dy, 22.0 + dz],
        ],
        radius=8.0,
        body="HousingTemp",
        name="HousingFlankFillets",
    )
    pb.fillet(
        edges=[
            [-35.20, -8.84 + dy, 22.0 + dz],
            [-35.20, 8.84 + dy, 22.0 + dz],
        ],
        radius=4.5,
        body="HousingTemp",
        name="HousingRearFillets",
    )

    # Trim +Y half front cheek along 20-deg slant: passes through (4.073, 11+dz) -> (-5.736, 37.95+dz)
    # In XZ sketch (sketch_x = +X, sketch_y = -Z, normal = +Y), offset at Y = -16+dy?
    # Wait: the 20-deg slant applies to the +Y cheek (Y > -16+dy) AND top bridge (Y = -16..+24+dy)!
    pb.sketch("XZ", offset=f"{-16.0 + dy:.6f}", name="FrontSlantPosYSketch")
    pb.polyline(
        [
            [4.073, -(11.0 + dz)],
            [18.0, -(11.0 + dz)],
            [18.0, -(top_z + 1.0)],
            [-6.100, -(top_z + 1.0)],
            [-5.736, -(37.95 + dz)],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude(
        42.0,
        sketch="FrontSlantPosYSketch",
        operation="cut",
        targets=["HousingTemp"],
        name="FrontSlantPosYCut",
    )

    # Trim -Y cheek (Y = -25+dy .. -16+dy) along 26.9-deg slant: (14.955, 11+dz) -> (1.287, 37.95+dz)
    pb.sketch("XZ", offset=f"{-26.0 + dy:.6f}", name="FrontSlantNegYSketch")
    pb.polyline(
        [
            [14.955, -(11.0 + dz)],
            [18.0, -(11.0 + dz)],
            [18.0, -(top_z + 1.0)],
            [0.75, -(top_z + 1.0)],
            [1.287, -(37.95 + dz)],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude(
        10.0,
        sketch="FrontSlantNegYSketch",
        operation="cut",
        targets=["HousingTemp"],
        name="FrontSlantNegYCut",
    )

    # Trim 15-deg upper side bevels on both Y = +/-24 from Z = 28.31+dz up to top_z
    # YZ sketch (sketch_x = +Y, sketch_y = +Z, normal = +X)
    # At Z = 28.31+dz: Y = +/-24.0; at Z = 37.95+dz: Y = +/- (24.0 - 9.64*tan(15 deg)) = +/-21.417
    pb.sketch("YZ", offset=-38.0, name="UpperSideBevelsSketch")
    pb.polyline(
        [
            [24.0 + dy, 28.31 + dz],
            [26.0 + dy, 28.31 + dz],
            [26.0 + dy, top_z + 1.0],
            [21.15 + dy, top_z + 1.0],
        ],
        closed=True,
    )
    pb.polyline(
        [
            [-24.0 + dy, 28.31 + dz],
            [-26.0 + dy, 28.31 + dz],
            [-26.0 + dy, top_z + 1.0],
            [-21.15 + dy, top_z + 1.0],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude(
        56.0,
        sketch="UpperSideBevelsSketch",
        operation="cut",
        targets=["HousingTemp"],
        name="UpperSideBevelsCut",
    )

    # Combine HousingTemp onto BasePlate
    pb.combine(body_name, ["HousingTemp"], operation="join", name="JoinHousingToBase")

    # Fillet front rim of BasePlate (R3.0 top & bottom on front nose, matching reference)
    pb.cmd("solid.fillet", {
        "edges": [
            [30.0, 0.0 + dy, 11.0 + dz],
            [30.0, 0.0 + dy, 5.0 + dz],
        ],
        "radius": 3.0,
        "tangent_chain": True,
        "body": body_name,
        "name": "BaseFrontRimFillets",
    })

    # ------------------------------------------------------------------
    # 3. STS3215 Servo Motor Pocket & Side Recesses
    # ------------------------------------------------------------------
    # Main cavity: X = -15..20, Y = -16+dy..+16+dy, Z = 11+dz..35.75+dz
    pb.box(
        36.0,
        "2 * pocket_half_w",
        "pocket_ceil_z - (base_z + base_thick)",
        corner=["pocket_back_x", f"{dy:.6f} - pocket_half_w", "base_z + base_thick"],
        operation="cut",
        targets=[body_name],
        name="MainServoPocket",
    )

    # Top-front 45-deg roof chamfer inside pocket (X = -6.25..-5.29, Z = 35.75..36.72)
    pb.sketch("XZ", offset=f"{-16.0 + dy:.6f}", name="PocketRoofChamferSketch")
    pb.polyline(
        [
            [-6.253, -(35.75 + dz)],
            [-5.287, -(35.75 + dz)],
            [-5.287, -(36.716 + dz)],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude(
        32.0,
        sketch="PocketRoofChamferSketch",
        operation="cut",
        targets=[body_name],
        name="PocketRoofChamfer",
    )

    # -Y inner wall recess (Y = -17.2+dy .. -16.0+dy, X = -15..16, Z = 16.4+dz .. 30.4+dz)
    pb.box(
        31.0,
        1.4,
        14.0,
        corner=["pocket_back_x", f"{-17.2 + dy:.6f}", f"{16.4 + dz:.6f}"],
        operation="cut",
        targets=[body_name],
        name="NegYSideRecess",
    )

    # +Y inner wall recess (Y = 16.0+dy .. 17.9+dy, X = -10..6, Z = 14.2+dz .. 32.6+dz)
    pb.box(
        16.0,
        2.1,
        18.4,
        corner=[-10.0, f"{15.8 + dy:.6f}", f"{14.2 + dz:.6f}"],
        operation="cut",
        targets=[body_name],
        name="PosYSideRecess",
    )

    # ------------------------------------------------------------------
    # 4. Underside Wrist-Roll Horn Boss (Z = -1+dz .. 5+dz) + Buttress + Stop Tab
    # ------------------------------------------------------------------
    # Main cylindrical boss (R12, Z = 0+dz .. 5+dz)
    pb.cylinder(
        "base_z - (" + f"{dz:.6f}" + ") + 0.5",
        radius="horn_boss_r",
        base=[0.0, dy, dz],
        axis=[0, 0, 1],
        operation="join",
        targets=[body_name],
        name="HornBossCyl",
    )

    # Bottom 1.0 mm lip ring (R10..R12, Z = -1+dz .. 0+dz, on front X > -3.67)
    pb.sketch("XY", offset=f"{-1.0 + dz:.6f}", name="HornBottomLipSketch")
    pb.circle([0.0, dy], radius="horn_boss_r")
    pb.circle([0.0, dy], radius=10.0)
    pb.finish_sketch()
    pb.extrude(
        1.2,
        sketch="HornBottomLipSketch",
        operation="join",
        targets=[body_name],
        name="HornBottomLipRing",
    )
    # Trim rear portion of the 1mm lip ring (X < -3.67, Z < dz)
    pb.box(
        12.0,
        26.0,
        1.5,
        corner=[-15.67, -13.0 + dy, -1.2 + dz],
        operation="cut",
        targets=[body_name],
        name="TrimHornLipRear",
    )

    # Rear triangular buttress behind horn boss (Z = 0+dz .. 5+dz, 42-deg rear ramp)
    pb.sketch("XZ", offset=f"{-4.503 + dy:.6f}", name="HornButtressSketch")
    pb.polyline(
        [
            [0.0, -(5.5 + dz)],
            [-16.676, -(5.5 + dz)],
            [-16.676, -(5.0 + dz)],
            [-11.123, -(0.0 + dz)],
            [0.0, -(0.0 + dz)],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude(
        9.006,
        sketch="HornButtressSketch",
        operation="join",
        targets=[body_name],
        name="HornRearButtress",
    )

    # Underside +Y anti-rotation stop lug (bounded inside the slanted flank, Z = 1.7+dz..5+dz)
    pb.sketch("XY", offset=f"{1.7 + dz:.6f}", name="UnderStopTabSketch")
    pb.polyline(
        [
            [-19.2, 16.0 + dy],
            [-10.71, 16.0 + dy],
            [-10.71, 21.8 + dy],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude(
        3.8,
        sketch="UnderStopTabSketch",
        operation="join",
        targets=[body_name],
        name="UnderStopTab",
    )

    # ------------------------------------------------------------------
    # 5. Top Horn Recess Pocket (Z = 9+dz .. 11+dz) & 5 Horn Holes
    # ------------------------------------------------------------------
    pb.cylinder(
        "horn_recess_depth + 0.5",
        diameter="horn_recess_d",
        base=[0.0, dy, f"{9.0 + dz:.6f}"],
        axis=[0, 0, 1],
        operation="cut",
        targets=[body_name],
        name="HornTopRecess",
    )

    # Center D5.4 through-hole (Z = 0+dz .. 9+dz)
    pb.cylinder(
        11.0,
        diameter="horn_center_d",
        base=[0.0, dy, -1.0 + dz],
        axis=[0, 0, 1],
        operation="cut",
        targets=[body_name],
        name="HornCenterHole",
    )

    # 4x M3 counterbored horn holes at (+/-4.9497, +/-4.9497+dy) (R=7.0 at 45 deg)
    for k, ang in enumerate((45.0, 135.0, 225.0, 315.0), start=1):
        hx = f"horn_bcd_r * cos({ang} deg)"
        hy = f"{dy:.6f} + horn_bcd_r * sin({ang} deg)"
        pb.cylinder(
            11.0,
            diameter="horn_bolt_d",
            base=[hx, hy, -1.0 + dz],
            axis=[0, 0, 1],
            operation="cut",
            targets=[body_name],
            name=f"HornBoltHole_{k}",
        )
        pb.cylinder(
            "horn_cb_depth + 0.5",
            diameter="horn_cb_d",
            base=[hx, hy, f"{9.0 + dz:.6f} - horn_cb_depth"],
            axis=[0, 0, 1],
            operation="cut",
            targets=[body_name],
            name=f"HornBoltCB_{k}",
        )

    # ------------------------------------------------------------------
    # 6. Rear Wire Hole (D10) & 4x Side Servo M2 Counterbored Holes
    # ------------------------------------------------------------------
    pb.cylinder(
        24.0,
        diameter="wire_hole_d",
        base=[-36.5, 0.35 + dy, 23.4 + dz],
        axis=[1, 0, 0],
        operation="cut",
        targets=[body_name],
        name="RearWireHole",
    )

    # +Y wall M2 servo holes: (-12.6, +Y, 13.15+dz) and (-12.6, +Y, 33.65+dz)
    # Counterbore from outside down to Y = +18.2+dy (leaving 2.2mm screw flange to Y=+16+dy)
    for idx, z_val in enumerate((13.15 + dz, 33.65 + dz), start=1):
        pb.cylinder(
            10.0,
            diameter="servo_screw_d",
            base=[-12.6, 15.0 + dy, z_val],
            axis=[0, 1, 0],
            operation="cut",
            targets=[body_name],
            name=f"ServoHolePosY_{idx}",
        )
        pb.cylinder(
            7.0,
            diameter="servo_cb_d",
            base=[-12.6, 18.2 + dy, z_val],
            axis=[0, 1, 0],
            operation="cut",
            targets=[body_name],
            name=f"ServoCBPosY_{idx}",
        )

    # -Y wall M2 servo holes: (-8.8, -Y, 13.15+dz) and (-8.8, -Y, 33.65+dz)
    # Counterbore from outside down to Y = -18.2+dy (leaving 2.2mm screw flange to Y=-16+dy)
    for idx, z_val in enumerate((13.15 + dz, 33.65 + dz), start=1):
        pb.cylinder(
            10.0,
            diameter="servo_screw_d",
            base=[-8.8, -25.0 + dy, z_val],
            axis=[0, 1, 0],
            operation="cut",
            targets=[body_name],
            name=f"ServoHoleNegY_{idx}",
        )
        pb.cylinder(
            7.0,
            diameter="servo_cb_d",
            base=[-8.8, -25.2 + dy, z_val],
            axis=[0, 1, 0],
            operation="cut",
            targets=[body_name],
            name=f"ServoCBNegY_{idx}",
        )


def build_wrist_roll_leader() -> PartBuilder:
    pb = PartBuilder("Wrist_Roll_SO101")

    build_wrist_roll_housing(pb, "Wrist_Roll_SO101", dy=0.0, dz=0.0, top_z=37.95)

    # Leader-specific dovetail handle-mount parameters
    pb.param("dovetail_top_z", "41.85", "mm")
    pb.param("dovetail_top_hw", "6.0", "mm")
    pb.param("dovetail_bot_hw", "4.733", "mm")
    pb.param("handle_pilot_d", "1.2", "mm")

    # ------------------------------------------------------------------
    # 7. Top 18-deg Dovetail Boss (Z = 37.95..41.85) with 42-deg Rear Ramp
    # ------------------------------------------------------------------
    pb.sketch("YZ", offset=-28.5, name="DovetailBossSketch")
    pb.polyline(
        [
            ["-dovetail_bot_hw", "housing_top_z - 1.0"],
            ["-dovetail_bot_hw", "housing_top_z"],
            ["-dovetail_top_hw", "dovetail_top_z"],
            ["dovetail_top_hw", "dovetail_top_z"],
            ["dovetail_bot_hw", "housing_top_z"],
            ["dovetail_bot_hw", "housing_top_z - 1.0"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude(
        22.764,  # X = -28.5 .. -5.736
        sketch="DovetailBossSketch",
        operation="new",
        name="DovetailBossRaw",
        body_name="DovetailBossTemp",
    )

    # Trim rear of DovetailBossTemp along 42-deg ramp: -0.6691*x + 0.7431*z = 46.229
    # Passes through (-22.612, 41.85) and (-27.736, 37.236)
    pb.sketch("XZ", offset=-8.0, name="DovetailRearRampSketch")
    pb.polyline(
        [
            [-30.0, -43.0],
            [-21.33, -43.0],
            [-29.11, -36.0],
            [-30.0, -36.0],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude(
        16.0,
        sketch="DovetailRearRampSketch",
        operation="cut",
        targets=["DovetailBossTemp"],
        name="DovetailRearRampCut",
    )

    pb.combine("Wrist_Roll_SO101", ["DovetailBossTemp"], operation="join", name="JoinDovetailBoss")

    # Handle retaining screw pilot hole (D1.2, 18 deg below +X, entry (-25.688, 0, 39.485), depth 8.35)
    pb.cylinder(
        10.5,
        diameter="handle_pilot_d",
        base=[-27.5896, 0.0, 40.1026],
        axis=[0.951057, 0.0, -0.309017],
        operation="cut",
        targets=["Wrist_Roll_SO101"],
        name="HandlePilotHole",
    )

    pb.print_face("Wrist_Roll_SO101", [-35.2, 0.0, 15.0])
    pb.appearance(
        ["Wrist_Roll_SO101"],
        "#e07b39",
        pbr={"metallic": 0.0, "roughness": 0.45, "dielectric_ior": 1.5},
    )
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build_wrist_roll_leader,
        DEFAULT_OUT,
        ref_step=REF_STEP,
        param_tests=[
            {"wire_hole_d": "11.0"},
            {"horn_bolt_d": "3.4", "servo_screw_d": "2.2"},
            {"dovetail_top_z": "42.5"},
        ],
    )
