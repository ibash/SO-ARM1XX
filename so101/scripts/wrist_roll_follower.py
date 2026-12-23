#!/usr/bin/env python3
"""Parametric SolidCraft recreation of SO-101 Follower Wrist Roll + Fixed Jaw
(Wrist_Roll_Follower_SO101).

Reference: SO-ARM100/STEP/SO101/Follower_Specific/Wrist_Roll_Follower_SO101.step
BBox: X=[-35.2, 30.0], Y=[-24.218, 27.782], Z=[-0.050, 105.375] (65.2 x 52.0 x 105.43 mm)
Volume: ~56,624 mm3

Architecture:
1. Shared SO-101 wrist-roll motor housing (base plate, +Y cable clip, underside
   horn boss, top horn recess + 5 horn mounting holes, asymmetric slanted STS3215
   servo pocket with side recesses, rear D10 wire hole, 4x M2 side servo holes),
   placed in the Follower's exact coordinate frame (dy=-0.218214, dz=+0.949706).
2. Follower rear structural jaw backbone (X=-35.2..-19.5, Y=+/-15.954, Z=5.95..38.0)
   and 2x M3 accessory mounting holes on the -Y cheek.
3. Sculpted Fixed Stepped Gripper Jaw (Z = 38.0..105.375) formed by intersecting:
   - XZ stepped profile (20-deg slanted rear spine, 5 vertical gripping steps)
   - YZ smooth curved taper profile (Y = +/-15.95 at base tapering to rounded tip)
4. All 13 silicone-band / grip-pad pin holes (D1.5 mm) along the jaw.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sc_helpers import PartBuilder, REPO_ROOT, standard_cli_main
from wrist_roll_leader import build_wrist_roll_housing

REF_STEP = Path("/home/ibash/Projects/SO-ARM100/STEP/SO101/Follower_Specific/Wrist_Roll_Follower_SO101.step")
DEFAULT_OUT = REPO_ROOT / "so101" / "parts" / "wrist_roll_follower.sc"


def build_wrist_roll_follower() -> PartBuilder:
    pb = PartBuilder("Wrist_Roll_Follower_SO101")

    dy = -0.218214
    dz = 0.949706

    # 1. Shared wrist-roll motor housing in Follower coordinate frame
    build_wrist_roll_housing(pb, "Wrist_Roll_Follower_SO101", dy=dy, dz=dz, top_z=38.0)

    # Follower-specific parameters
    pb.param("jaw_tip_z", "105.375", "mm")         # Fixed jaw tip height
    pb.param("jaw_base_hw", "15.954", "mm")        # Jaw root half-width in Y
    pb.param("pin_hole_d", "1.5", "mm")            # Grip-pad retaining pin hole diameter
    pb.param("cheek_m3_d", "3.2", "mm")            # -Y cheek accessory M3 mounting holes

    # ------------------------------------------------------------------
    # 2. Rear Structural Jaw Backbone (X=-35.2..-19.0, Y=+/-15.954, Z=5.95..38.0)
    # ------------------------------------------------------------------
    pb.sketch("XY", offset="base_z", name="BackboneSketch")
    pb.polyline(
        [
            [-35.2, "-jaw_base_hw"],
            [-19.5, "-jaw_base_hw"],
            [-15.0, -14.0],
            [-15.0, 14.0],
            [-19.5, "jaw_base_hw"],
            [-35.2, "jaw_base_hw"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude(
        "housing_top_z - base_z",
        sketch="BackboneSketch",
        operation="new",
        name="BackboneBlock",
        body_name="BackboneTemp",
    )
    # Round the rear vertical corners of the backbone (R2.5) and bottom rear edge (R3.0)
    pb.fillet(
        edges=[
            [-35.2, -15.954, 22.0],
            [-35.2, 15.954, 22.0],
        ],
        radius=2.5,
        body="BackboneTemp",
        name="BackboneRearVertFillets",
    )
    pb.fillet(
        edges=[[-35.2, 0.0, 5.95]],
        radius=3.0,
        body="BackboneTemp",
        name="BackboneBottomFillet",
    )
    pb.combine(
        "Wrist_Roll_Follower_SO101",
        ["BackboneTemp"],
        operation="join",
        name="JoinBackbone",
    )
    # Re-ensure rear wire hole clears the widened backbone cleanly
    pb.cylinder(
        24.0,
        diameter="wire_hole_d",
        base=[-36.5, 0.35 + dy, 23.4 + dz],
        axis=[1, 0, 0],
        operation="cut",
        targets=["Wrist_Roll_Follower_SO101"],
        name="RearWireHoleClear",
    )

    # 2x M3 accessory mounting holes on the -Y cheek (Y = -24.218 .. -20.718)
    for idx, x_pos in enumerate((-5.0, 3.1), start=1):
        pb.cylinder(
            8.0,
            diameter="cheek_m3_d",
            base=[x_pos, -25.5, 24.350],
            axis=[0, 1, 0],
            operation="cut",
            targets=["Wrist_Roll_Follower_SO101"],
            name=f"CheekM3Hole_{idx}",
        )

    # ------------------------------------------------------------------
    # 3. Fixed Stepped Gripper Jaw (Z = 38.0 .. 105.375)
    #    Built as (XZ stepped profile) INTERSECT (YZ smooth Y-taper silhouette)
    # ------------------------------------------------------------------
    # 3a. XZ stepped jaw profile (sketch_x = +X, sketch_y = -Z, normal = +Y)
    pb.sketch("XZ", offset="-jaw_base_hw - 1.0", name="JawXZSketch")
    pb.cmd("sketch.line", {
        "points": [
            [-15.000, -37.500],
            [-35.200, -37.500],
            [-35.200, -44.106],
            [-13.625, -103.382],
        ],
        "closed": False,
    })
    # Rounded tip arc connecting rear 20-deg spine to front tip step (X=-7.9, Z=104.375)
    pb.cmd("sketch.arc.three_point", {
        "start": [-13.625, -103.382],
        "through": [-10.500, -105.375],
        "end": [-7.900, -104.375],
    })
    # 5 crisp vertical gripping steps down the +X face
    pb.cmd("sketch.line", {
        "points": [
            [-7.900, -104.375],
            [-7.900, -95.375],
            [-9.900, -95.375],
            [-9.900, -85.375],
            [-11.600, -85.375],
            [-11.600, -65.720],
            [-13.300, -65.720],
            [-13.300, -46.066],
            [-15.000, -46.066],
            [-15.000, -37.500],
        ],
        "closed": False,
    })
    pb.finish_sketch()
    pb.extrude(
        "2 * jaw_base_hw + 2.0",
        sketch="JawXZSketch",
        operation="new",
        name="JawXZExtrude",
        body_name="FixedJaw",
    )

    # 3b. YZ smooth width-taper silhouette (sketch_x = +Y, sketch_y = +Z, normal = +X)
    pb.sketch("YZ", offset=-37.0, name="JawYZTaperSketch")
    pb.cmd("sketch.line", {
        "points": [[-15.954, 37.5], [15.954, 37.5]],
        "closed": False,
    })
    # +Y taper spline from base (15.954, 37.5) smoothly up to tip apex (0, 105.375)
    pb.cmd("sketch.spline.fit_point", {
        "points": [
            [15.954, 37.5],
            [14.74, 40.0],
            [12.70, 44.0],
            [10.76, 50.0],
            [9.17, 60.0],
            [8.31, 70.0],
            [7.62, 80.0],
            [6.70, 90.0],
            [4.74, 100.0],
            [2.67, 104.0],
            [0.0, 105.375],
        ]
    })
    # -Y symmetric taper spline from tip apex (0, 105.375) back down to (-15.954, 37.5)
    pb.cmd("sketch.spline.fit_point", {
        "points": [
            [0.0, 105.375],
            [-2.67, 104.0],
            [-4.74, 100.0],
            [-6.70, 90.0],
            [-7.62, 80.0],
            [-8.31, 70.0],
            [-9.17, 60.0],
            [-10.76, 50.0],
            [-12.70, 44.0],
            [-14.74, 40.0],
            [-15.954, 37.5],
        ]
    })
    pb.finish_sketch()
    pb.extrude(
        31.0,  # X = -37 .. -6
        sketch="JawYZTaperSketch",
        operation="new",
        name="JawYZTaperExtrude",
        body_name="JawTaperTool",
    )

    pb.combine("FixedJaw", ["JawTaperTool"], operation="intersect", name="SculptFixedJaw")
    pb.combine("Wrist_Roll_Follower_SO101", ["FixedJaw"], operation="join", name="JoinFixedJaw")

    # ------------------------------------------------------------------
    # 4. 13x Grip-Pad / Silicone-Band Pin Holes (D = 1.5 mm)
    # ------------------------------------------------------------------
    # 5 transverse Y-through holes spaced 10 mm along the 20-deg rear spine
    y_through_pts = [
        (-27.4638, 50.7422),
        (-24.0436, 60.1391),
        (-20.6234, 69.5360),
        (-17.2032, 78.9329),
        (-13.7830, 88.3299),
    ]
    for idx, (hx, hz) in enumerate(y_through_pts, start=1):
        pb.cylinder(
            26.0,
            diameter="pin_hole_d",
            base=[hx, -13.0, hz],
            axis=[0, 1, 0],
            operation="cut",
            targets=["Wrist_Roll_Follower_SO101"],
            name=f"JawPinY_{idx}",
        )

    # 5 angled through holes perpendicular to the 20-deg rear spine (axis = [-0.939693, 0, 0.34202])
    angled_pts = [
        (-14.7435, 41.9816),
        (-13.0435, 52.0046),
        (-13.0435, 62.6464),
        (-11.3435, 72.6694),
        (-11.3435, 83.3112),
    ]
    for idx, (hx, hz) in enumerate(angled_pts, start=1):
        # Start slightly outside the +X front face along -axis and drill through rear spine
        bx = hx + 2.0 * 0.939693
        bz = hz - 2.0 * 0.34202
        pb.cylinder(
            26.0,
            diameter="pin_hole_d",
            base=[bx, 0.0, bz],
            axis=[-0.939693, 0.0, 0.34202],
            operation="cut",
            targets=["Wrist_Roll_Follower_SO101"],
            name=f"JawPinAngled_{idx}",
        )

    # 1 horizontal through hole at jaw base (-15.0, 0, 39.106)
    pb.cylinder(
        24.0,
        diameter="pin_hole_d",
        base=[-13.5, 0.0, 39.1063],
        axis=[-1, 0, 0],
        operation="cut",
        targets=["Wrist_Roll_Follower_SO101"],
        name="JawPinBaseX",
    )

    # 2 blind tip pin holes
    pb.cylinder(
        6.0,  # 1 mm clearance outside + 5.0 mm blind depth
        diameter="pin_hole_d",
        base=[-8.9, 0.0, 90.375],
        axis=[-1, 0, 0],
        operation="cut",
        targets=["Wrist_Roll_Follower_SO101"],
        name="JawPinTipFrontBlind",
    )
    pb.cylinder(
        7.0,  # 1 mm clearance outside rear spine + 6.0 mm blind depth
        diameter="pin_hole_d",
        base=[-16.3889 - 1.0 * 0.939693, 0.0, 95.7893 + 1.0 * 0.34202],
        axis=[0.939693, 0.0, -0.34202],
        operation="cut",
        targets=["Wrist_Roll_Follower_SO101"],
        name="JawPinTipRearBlind",
    )

    pb.print_face("Wrist_Roll_Follower_SO101", [-35.2, 0.0, 12.0])
    pb.appearance(
        ["Wrist_Roll_Follower_SO101"],
        "#e07b39",
        pbr={"metallic": 0.0, "roughness": 0.45, "dielectric_ior": 1.5},
    )
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build_wrist_roll_follower,
        DEFAULT_OUT,
        ref_step=REF_STEP,
        param_tests=[
            {"wire_hole_d": "11.0"},
            {"cheek_m3_d": "3.4", "pin_hole_d": "1.7"},
            {"horn_bolt_d": "3.4"},
        ],
    )
