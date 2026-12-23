#!/usr/bin/env python3
"""RB9.01.060.080 Holder — SO-ARM100/101 wrist-mount bracket (without camera)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sc_helpers import PartBuilder, standard_cli_main

OUT_SC = Path(__file__).resolve().parents[1] / "parts" / "holder_plain.sc"


def build() -> PartBuilder:
    pb = PartBuilder("HolderPlain")

    # Parametric dimensions (mm) matching RB9.01.060.080 Holder.STL
    # Print orientation: X = thickness (0..17), Y = length (0..48), Z = width (0..37)
    # Overall bbox: 17.0 x 48.0 x 37.0 mm, vol ~ 6755 mm3
    pb.param("plate_l", "48.0 mm")        # Main servo plate length (Y = 0..48)
    pb.param("plate_w", "30.0 mm")        # Main servo plate width (Z = 7..37, center Z = 22)
    pb.param("foot_drop", "7.0 mm")       # Cable-clip foot drop below plate (Z = 0..7)
    pb.param("rim_depth", "4.0 mm")       # Back servo-housing rim depth (X = 0..4)
    pb.param("plate_t", "3.0 mm")         # Main plate wall thickness (X = 4..7)
    pb.param("boss_h", "10.0 mm")         # Wrist mounting boss height (X = 7..17)
    pb.param("boss_od", "21.5 mm")        # Wrist mounting flange boss outer diameter
    pb.param("flange_bcd", "14.0 mm")     # 4x M3 wrist mounting hole bolt-circle diameter
    pb.param("flange_hole_d", "3.2 mm")   # Wrist mounting M3 clearance hole diameter
    pb.param("center_bore_d", "6.0 mm")   # Wrist flange center bore diameter
    pb.param("servo_hole_d", "2.4 mm")    # STS3215 bottom-case mounting screw hole diameter

    # Center coordinates of the wrist flange axis on YZ plane (Y=11.7, Z=22.0)
    z_mid = "foot_drop + plate_w/2"       # 22.0 mm
    boss_y = 11.7

    # 1. Outer servo housing block (X = 0..rim_depth + plate_t = 0..7, Y = 0..plate_l, Z = foot_drop..foot_drop+plate_w)
    # Sketch on YZ plane: sketch x = +Y, sketch y = +Z, normal = +X
    pb.sketch("YZ", offset=0.0, name="BasePlateSketch")
    pb.rect_rounded([0.0, "foot_drop"], ["plate_l", "foot_drop + plate_w"], radius=4.0)
    pb.finish_sketch()
    pb.extrude("rim_depth + plate_t", operation="new", name="BaseBlock", body_name="HolderPlain")

    # 2. Hollow out the back servo-housing pocket (X = 0..rim_depth, leaving 2.5 mm side walls and 1.0 mm front lip)
    pb.sketch("YZ", offset=-1.0, name="ServoPocketSketch")
    pb.polyline([
        [-1.0, "foot_drop + 2.5"],
        ["plate_l - 1.0", "foot_drop + 2.5"],
        ["plate_l - 1.0", "foot_drop + plate_w - 2.5"],
        [-1.0, "foot_drop + plate_w - 2.5"],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude("rim_depth + 1.0", operation="cut", name="ServoPocket", targets=["HolderPlain"])

    # 3. Bottom cable-clip / stop foot (Z = 0..foot_drop, Y = 24..31, X = 0..15)
    # Sketch on XZ plane at offset Y = 24.0: sketch x = +X, sketch y = -Z, normal = +Y
    pb.sketch("XZ", offset=24.0, name="CableFootSketch")
    pb.polyline([
        [0.0, "-foot_drop - 1.0"],
        ["rim_depth + plate_t", "-foot_drop - 1.0"],
        ["rim_depth + plate_t", "-foot_drop"],
        [11.5, -2.5],
        [15.0, -2.5],
        [15.0, 0.0],
        [1.0, 0.0],
        [0.0, -1.0],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude(7.0, operation="join", name="CableFoot", targets=["HolderPlain"])

    # 4. Wrist mounting flange boss (X = 7..17, centered at Y=11.7, Z=22.0)
    # 4a. Base transition collar (X = 6..9, D = 23.0 mm)
    pb.cylinder(
        3.0,
        diameter=23.0,
        base=[6.0, boss_y, z_mid],
        axis=[1, 0, 0],
        operation="join",
        name="BossCollar",
        targets=["HolderPlain"],
    )
    # 4b. Main flange boss (X = 9..17, D = boss_od = 21.5 mm)
    pb.cylinder(
        "boss_h - 2.0",
        diameter="boss_od",
        base=["rim_depth + plate_t + 2.0", boss_y, z_mid],
        axis=[1, 0, 0],
        operation="join",
        name="FlangeBoss",
        targets=["HolderPlain"],
    )
    # Chamfer outer front rim of flange boss by 0.85 mm (so front face OD ~ 19.8 mm)
    pb.chamfer(
        edges=[[17.0, boss_y, 22.0 + 10.75]],
        distance=0.85,
        body="HolderPlain",
        name="FlangeChamfer",
    )

    # 5. Wire pass-through slot (Y = 23..29, Z = 11.5..32.5, through X = 4..7)
    # + shallow connector recess (Y = 23..41.95, Z = 11.5..32.5, X = 4..6)
    pb.sketch("YZ", offset="rim_depth - 0.5", name="WireSlotSketch")
    pb.rect_two_point([23.0, "foot_drop + 4.5"], [29.0, "foot_drop + plate_w - 4.5"])
    pb.finish_sketch()
    pb.extrude("plate_t + 1.5", operation="cut", name="WireSlot", targets=["HolderPlain"])

    pb.sketch("YZ", offset="rim_depth - 0.5", name="ConnectorRecessSketch")
    pb.rect_two_point([23.0, "foot_drop + 4.5"], [41.95, "foot_drop + plate_w - 4.5"])
    pb.finish_sketch()
    pb.extrude(2.5, operation="cut", name="ConnectorRecess", targets=["HolderPlain"])

    # 6. Center hub recess (D = 16.4 mm, X = 3..9) + center through bore (D = 6.0 mm, X = 3..18)
    pb.cylinder(
        6.0,
        diameter=16.4,
        base=[3.0, boss_y, z_mid],
        axis=[1, 0, 0],
        operation="cut",
        name="HubRecess",
        targets=["HolderPlain"],
    )
    pb.cylinder(
        "rim_depth + plate_t + boss_h + 2",
        diameter="center_bore_d",
        base=[-1.0, boss_y, z_mid],
        axis=[1, 0, 0],
        operation="cut",
        name="CenterBore",
        targets=["HolderPlain"],
    )

    # 7. Four M3 wrist mounting holes on BCD=14.0 mm at 45 deg (Y=11.7 ± 4.95, Z=22.0 ± 4.95)
    # D = 3.2 mm through flange face (X=14..17), counterbored D = 6.5 mm from back (X=3..14)
    pb.sketch("YZ", offset="rim_depth - 1.0", name="FlangeHolesSketch")
    for sy in (-1, 1):
        for sz in (-1, 1):
            pb.circle([f"11.7 + ({sy}) * flange_bcd * 0.353553", f"{z_mid} + ({sz}) * flange_bcd * 0.353553"], diameter="flange_hole_d")
    pb.finish_sketch()
    pb.extrude("plate_t + boss_h + 3", operation="cut", name="FlangeHoles", targets=["HolderPlain"])

    pb.sketch("YZ", offset="rim_depth - 1.0", name="FlangeCboresSketch")
    for sy in (-1, 1):
        for sz in (-1, 1):
            pb.circle([f"11.7 + ({sy}) * flange_bcd * 0.353553", f"{z_mid} + ({sz}) * flange_bcd * 0.353553"], diameter=6.5)
    pb.finish_sketch()
    pb.extrude("plate_t + boss_h - 2.0", operation="cut", name="FlangeCbores", targets=["HolderPlain"])

    # 8. Four STS3215 servo-mounting holes (Y = 20.0 and 44.45, Z = 22.0 ± 10.25, D = 2.4 mm)
    # Front pair countersunk D = 4.4 mm x 90 deg on X = 7 side
    pb.sketch("YZ", offset="rim_depth - 1.0", name="ServoHolesSketch")
    for y_pos in (20.0, 44.45):
        for sz in (-1, 1):
            pb.circle([y_pos, f"{z_mid} + ({sz}) * 10.25"], diameter="servo_hole_d")
    pb.finish_sketch()
    pb.extrude("plate_t + 3.0", operation="cut", name="ServoHoles", targets=["HolderPlain"])

    # 90-deg countersinks (D=4.4 mm -> depth 1.0 mm) on front pair at X = 7.0
    for sz in (-1, 1):
        pb.cone(
            1.1,
            diameter=4.6,
            top_diameter=2.4,
            base=["rim_depth + plate_t + 0.1", 44.45, f"{z_mid} + ({sz}) * 10.25"],
            axis=[-1, 0, 0],
            operation="cut",
            name=f"ServoCsink_{'P' if sz > 0 else 'N'}",
            targets=["HolderPlain"],
        )

    pb.print_face("HolderPlain", [8.0, 27.5, 0.0])
    pb.appearance(["HolderPlain"], "#2c3e50", pbr={"metallic": 0.0, "roughness": 0.5, "dielectric_ior": 1.5})
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build,
        OUT_SC,
        param_tests=[
            {"flange_hole_d": "3.4 mm"},
            {"center_bore_d": "7.0 mm"},
        ],
    )
