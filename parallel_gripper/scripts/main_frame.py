#!/usr/bin/env python3
"""RB9.01.062.010 Main frame — parallel gripper chassis with MF106ZZ bearing posts & rod cradles."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sc_helpers import PartBuilder, standard_cli_main

OUT_SC = Path(__file__).resolve().parents[1] / "parts" / "main_frame.sc"


def build() -> PartBuilder:
    pb = PartBuilder("MainFrame")

    # Parametric dimensions (mm) matching RB9.01.062.010 Main frame (STEP vol = 30350.3 mm3)
    # Centered on drive-gear axis (X=0, Y=0), flat print base at Z=0:
    # X = -64..+64 (128.0 mm), Y = -24..+35.5 (59.5 mm), Z = 0..24.0 (24.0 mm)
    pb.param("frame_l", "128.0 mm")       # Overall length in X (-64..+64)
    pb.param("frame_w", "48.0 mm")        # Main frame width in Y (-24..+24)
    pb.param("ear_protrude", "11.5 mm")   # Rear servo-mount ear protrusion (+Y -> +35.5)
    pb.param("base_t", "6.0 mm")          # Base plate thickness (Z = 0..6)
    pb.param("total_h", "24.0 mm")        # End wall total height (Z = 0..24)
    pb.param("end_wall_t", "6.0 mm")      # End wall thickness (X = ±58..±64)
    pb.param("end_cap_t", "1.5 mm")       # Outer blind rod-stop wall thickness (rods span ±62.5 = 125 mm)
    pb.param("rod_d", "6.1 mm")           # Guide rod cradle diameter (for Ø6 mm rods)
    pb.param("rod_spacing", "32.0 mm")    # Center-to-center spacing of guide rods (Y = ±16)
    pb.param("rod_z", "19.0 mm")          # Guide rod axis height above Z=0
    pb.param("gear_bore_d", "21.5 mm")    # Center servo-horn / drive-gear clearance bore
    pb.param("bearing_y", "18.0 mm")      # MF106ZZ bearing post Y offset (±18.0 mm)
    pb.param("bearing_id", "6.0 mm")      # MF106ZZ bearing journal diameter (6x10x3 mm)
    pb.param("bearing_screw_d", "3.7 mm") # M4x8 countersunk retention screw hole diameter

    # 1. Main base plate + rear trapezoidal servo mounting ear (Z = 0..base_t)
    pb.sketch("XY", offset=0.0, name="BaseOutlineSketch")
    pb.polyline([
        ["-frame_l/2", "-frame_w/2"],
        ["frame_l/2", "-frame_w/2"],
        ["frame_l/2", "frame_w/2"],
        [26.5, "frame_w/2"],
        [15.0, "frame_w/2 + ear_protrude"],
        [-15.0, "frame_w/2 + ear_protrude"],
        [-26.5, "frame_w/2"],
        ["-frame_l/2", "frame_w/2"],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude("base_t", operation="new", name="BasePlate", body_name="MainFrame")

    # 2. Left & right vertical end walls (X = ±(frame_l/2 - end_wall_t) .. ±frame_l/2, Y = -24..+24, Z = 0..total_h)
    # Straight sides from Z=0..14, with R=10 mm fillets ONLY on the top corners (Y=±24, Z=total_h).
    pb.box(
        "end_wall_t",
        "frame_w",
        "total_h",
        corner=["-frame_l/2", "-frame_w/2", 0.0],
        operation="join",
        name="LeftEndWall",
        targets=["MainFrame"],
    )
    pb.box(
        "end_wall_t",
        "frame_w",
        "total_h",
        corner=["frame_l/2 - end_wall_t", "-frame_w/2", 0.0],
        operation="join",
        name="RightEndWall",
        targets=["MainFrame"],
    )

    # Round the 4 top corners of the end walls (R=10.0 mm)
    pb.fillet(
        edges=[
            [-61.0, -24.0, 24.0],
            [-61.0, 24.0, 24.0],
            [61.0, -24.0, 24.0],
            [61.0, 24.0, 24.0],
        ],
        radius=10.0,
        body="MainFrame",
        name="EndWallTopFillets",
    )

    # Trim bottom outer corners of end walls with 6x6 mm 45-deg chamfers (matches front.png!)
    pb.chamfer(
        edges=[
            [-64.0, 0.0, 0.0],
            [64.0, 0.0, 0.0],
        ],
        distance=6.0,
        body="MainFrame",
        name="OuterBottomChamfers",
    )

    # Fillet inner wall-to-base junctions by R=4.0 mm
    pb.fillet(
        edges=[
            [-58.0, 0.0, 6.0],
            [58.0, 0.0, 6.0],
        ],
        radius=4.0,
        body="MainFrame",
        name="InnerWallFillets",
    )

    # 3. Cut the 4 blind snap-in guide-rod cradles (Y = ±rod_spacing/2 = ±16, Z = rod_z = 19, D = rod_d = 6.1)
    # Cut from inside wall (X = ±58) outward to X = ±(frame_l/2 - end_cap_t) = ±62.5 (125 mm rod span)
    # Sketch on YZ plane at X = -(frame_l/2 - end_cap_t) = -62.5, extrude +10 mm inward, and mirror on right!
    for side_name, x_start, extrude_dir in [
        ("Left", "-(frame_l/2 - end_cap_t)", "positive"),
        ("Right", "frame_l/2 - end_cap_t", "negative"),
    ]:
        pb.sketch("YZ", offset=x_start, name=f"{side_name}RodCradleSketch")
        for sy in (-1, 1):
            y_c = f"({sy}) * rod_spacing / 2"
            pb.circle([y_c, "rod_z"], diameter="rod_d")
            # Top snap-in U-slot opening from rod center up past total_h
            pb.rect_two_point(
                [f"({sy}) * rod_spacing / 2 - rod_d/2 + 0.05", "rod_z"],
                [f"({sy}) * rod_spacing / 2 + rod_d/2 - 0.05", "total_h + 2.0"],
            )
        pb.finish_sketch()
        pb.extrude(10.0, direction=extrude_dir, operation="cut", name=f"{side_name}RodCradles", targets=["MainFrame"])

    # 4. Two MF106ZZ flanged-bearing mounting posts at (0, ±bearing_y) on top of base plate (Z = base_t..base_t+3.5)
    # Shoulder: D=8.0 mm, Z = 6.0..7.5 (1.5 mm); Bearing journal: D=6.0 mm, Z = 7.5..9.5 (2.0 mm)
    for tag, sy in (("Neg", -1), ("Pos", 1)):
        y_expr = f"({sy}) * bearing_y"
        pb.cylinder(
            1.5,
            diameter=8.0,
            base=[0.0, y_expr, "base_t"],
            operation="join",
            name=f"BearingShoulder_{tag}",
            targets=["MainFrame"],
        )
        pb.cylinder(
            2.0,
            diameter="bearing_id",
            base=[0.0, y_expr, "base_t + 1.5"],
            operation="join",
            name=f"BearingJournal_{tag}",
            targets=["MainFrame"],
        )

    # 5. Cut two large rounded lightening windows through the base plate (X = ±53..±18, Y = -17..+17, R=8 mm)
    pb.sketch("XY", offset=-1.0, name="LighteningWindowsSketch")
    pb.rect_rounded([-53.0, -17.0], [-18.0, 17.0], radius=8.0)
    pb.rect_rounded([18.0, -17.0], [53.0, 17.0], radius=8.0)
    pb.finish_sketch()
    pb.extrude("base_t + 2.0", operation="cut", name="LighteningWindows", targets=["MainFrame"])

    # 6. Cut underside STS3215 servo seating recess (X = -13..+13, Y = -10..+36, depth 1.0 mm from Z=0)
    pb.sketch("XY", offset=-1.0, name="ServoRecessSketch")
    pb.rect_rounded([-13.0, -10.0], [13.0, 38.0], radius=1.0)
    pb.finish_sketch()
    pb.extrude(2.0, operation="cut", name="ServoRecess", targets=["MainFrame"])

    # 7. Cut center servo-horn / drive-gear pass-through bore (D = 21.5 mm at origin)
    pb.cylinder(
        "base_t + 4.0",
        diameter="gear_bore_d",
        base=[0.0, 0.0, -2.0],
        operation="cut",
        name="GearCenterBore",
        targets=["MainFrame"],
    )

    # 8. Cut M4 bearing-post retention screw through-holes (D = 3.7 mm at (0, ±bearing_y))
    pb.sketch("XY", offset=-1.0, name="BearingScrewHolesSketch")
    pb.circle([0.0, "-bearing_y"], diameter="bearing_screw_d")
    pb.circle([0.0, "bearing_y"], diameter="bearing_screw_d")
    pb.finish_sketch()
    pb.extrude("base_t + 6.0", operation="cut", name="BearingScrewHoles", targets=["MainFrame"])

    # 9. Cut 3x M2 counterbored STS3215 servo-mounting holes (exact STEP coordinates):
    # (-10.25, +29.0), (+10.25, +29.0), (+10.25, +8.3)
    # Through D=2.2 mm + top counterbore D=4.0 mm x 3.0 mm deep (Z = 3.0..6.0)
    servo_mount_pts = [(-10.25, 29.0), (10.25, 29.0), (10.25, 8.3)]
    pb.sketch("XY", offset=-1.0, name="ServoMountThruSketch")
    for hx, hy in servo_mount_pts:
        pb.circle([hx, hy], diameter=2.2)
    pb.finish_sketch()
    pb.extrude("base_t + 2.0", operation="cut", name="ServoMountThru", targets=["MainFrame"])

    pb.sketch("XY", offset="base_t - 3.0", name="ServoMountCboreSketch")
    for hx, hy in servo_mount_pts:
        pb.circle([hx, hy], diameter=4.0)
    pb.finish_sketch()
    pb.extrude(4.0, operation="cut", name="ServoMountCbore", targets=["MainFrame"])

    pb.print_face("MainFrame", [0.0, -20.0, 0.0])
    pb.appearance(["MainFrame"], "#2c3e50", pbr={"metallic": 0.0, "roughness": 0.48, "dielectric_ior": 1.5})
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build,
        OUT_SC,
        param_tests=[
            {"rod_d": "6.3 mm"},
            {"gear_bore_d": "22.5 mm"},
            {"base_t": "6.5 mm"},
        ],
    )
