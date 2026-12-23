#!/usr/bin/env python3
"""Parametric SolidCraft recreation of SO-101 Follower Moving Jaw (Moving_Jaw_SO101).

Reference: SO-ARM100/STEP/SO101/Follower_Specific/Moving_Jaw_SO101.step
           (and SO-ARM100/STL/SO101/Individual/Moving_Jaw_SO101.stl)
BBox: X=[-12.3, 10.0], Y=[-82.0, 10.0], Z=[-24.0, 24.0] (22.3 x 92.0 x 48.0 mm)
Volume: ~20,693 mm3

Architecture:
1. U-shaped servo-horn clevis (Y = -22..+10, Z = -24..+24) wrapping the STS3215
   gripper servo output horn and rear idle pivot:
   - R10 circular clevis ears centered at (0, 0)
   - +Z arm (Z = +17.5..+24.0) with 3.0 mm front horn relief step (Y > 1.5)
   - -Z arm (Z = -24.0..-18.9) with 1.6 mm front relief step and inner R6.5x1.5 horn pocket
   - Vertical bridge web (Y = -22..-15) with concave U-turn fillets (R3.5) and outer
     chamfered transition into the jaw root
   - All 9 horn/pivot mounting holes (4x M3 on +Z, 4x M3 + 1x center D3.2 on -Z)
2. Sculpted stepped moving jaw (Y = -22..-82) formed by intersecting:
   - XY stepped profile (-X gripping steps at X=-8.3, -10.3, -12.3; +X dual-angle
     spine at 6.05 deg and 26.05 deg; rounded tip at Y=-82.0)
   - YZ symmetric smooth Z-taper silhouette (Z=+/-18.3 at root tapering to 0 at tip)
3. All 11 silicone-band / grip-pad pin holes (D1.5 mm) along the jaw.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sc_helpers import PartBuilder, REPO_ROOT, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/SO-ARM100/STEP/SO101/Follower_Specific/Moving_Jaw_SO101.step")
DEFAULT_OUT = REPO_ROOT / "so101" / "parts" / "moving_jaw.sc"


def build_moving_jaw() -> PartBuilder:
    pb = PartBuilder("Moving_Jaw_SO101")

    # Key parametric dimensions (mm)
    pb.param("clevis_half_h", "24.0", "mm")      # Half-span in Z (-24..+24 = 48 mm)
    pb.param("ear_r", "10.0", "mm")              # Circular horn ear radius around (0, 0)
    pb.param("pos_z_thick", "6.5", "mm")         # +Z clevis arm thickness (Z = 17.5..24.0)
    pb.param("neg_z_thick", "5.1", "mm")         # -Z clevis arm thickness (Z = -24.0..-18.9)
    pb.param("web_inner_y", "-15.0", "mm")       # Inner face of vertical clevis bridge web
    pb.param("web_outer_y", "-22.0", "mm")       # Outer face of vertical clevis bridge web
    pb.param("jaw_tip_y", "-82.0", "mm")         # Moving jaw tip coordinate
    pb.param("horn_bcd_r", "7.0", "mm")          # 4x M3 horn bolt circle radius (14mm BCD)
    pb.param("horn_hole_d", "3.2", "mm")         # M3 horn clearance hole diameter
    pb.param("horn_cb_d", "5.4", "mm")           # M3 screw head counterbore diameter
    pb.param("pin_hole_d", "1.5", "mm")          # Grip-pad retaining pin hole diameter

    # ------------------------------------------------------------------
    # 1. U-Shaped Servo Horn Clevis (Y = -22..+10, Z = -24..+24)
    # ------------------------------------------------------------------
    # Base XY silhouette of the clevis ears & bridge:
    # R10 semicircle around (0, 0) on +Y, straight left wall X=-10, slanted right wall (6.05 deg)
    pb.sketch("XY", offset="-clevis_half_h", name="ClevisXYSketch")
    pb.cmd("sketch.arc.three_point", {
        "start": [-10.0, 0.0],
        "through": [0.0, 10.0],
        "end": [10.0, 0.0],
    })
    pb.cmd("sketch.line", {
        "points": [
            [10.0, 0.0],
            [7.669, -22.0],
            [-10.0, -22.0],
            [-10.0, 0.0],
        ],
        "closed": False,
    })
    pb.finish_sketch()
    pb.extrude(
        "2 * clevis_half_h",
        sketch="ClevisXYSketch",
        operation="new",
        name="ClevisBlock",
        body_name="Moving_Jaw_SO101",
    )

    # Cut inner servo cavity to form the U-shaped clevis (YZ sketch: x=+Y, y=+Z, normal=+X)
    # Inner arm faces: +Z arm bottom = +17.5 (steps down to +16.0 behind Y=-9.5),
    #                  -Z arm top    = -18.9 (steps up to -17.4 behind Y=-9.5),
    #                  bridge inner wall = Y=-15.0
    pb.sketch("YZ", offset=-12.0, name="ClevisCavitySketch")
    pb.polyline(
        [
            [12.0, -18.9],
            [-9.5, -18.9],
            [-9.5, -17.4],
            [-15.0, -17.4],
            [-15.0, 16.0],
            [-9.5, 16.0],
            [-9.5, 17.5],
            [12.0, 17.5],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude(
        24.0,
        sketch="ClevisCavitySketch",
        operation="cut",
        targets=["Moving_Jaw_SO101"],
        name="ClevisCavityCut",
    )

    # Concave U-turn fillets inside clevis bridge (R3.5)
    pb.fillet(
        edges=[
            [0.0, -15.0, 16.0],
            [0.0, -15.0, -17.4],
        ],
        radius=3.5,
        body="Moving_Jaw_SO101",
        name="ClevisInnerFillets",
    )

    # Outer transition bevels on clevis bridge (Y = -9.5..-22.0, tapering from Z=+/-24 down to +/-18.5)
    pb.sketch("YZ", offset=-12.0, name="ClevisOuterBevelSketch")
    pb.polyline(
        [
            [-9.5, 24.0],
            [-23.0, 24.0],
            [-23.0, 18.0],
            [-20.5, 20.5],
            [-15.0, 22.0],
        ],
        closed=True,
    )
    pb.polyline(
        [
            [-9.5, -24.0],
            [-23.0, -24.0],
            [-23.0, -18.0],
            [-20.5, -20.5],
            [-15.0, -22.0],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude(
        24.0,
        sketch="ClevisOuterBevelSketch",
        operation="cut",
        targets=["Moving_Jaw_SO101"],
        name="ClevisOuterBevelsCut",
    )

    # Front (+Y) horn relief steps on outer faces of both clevis arms:
    # +Z arm: cut 3.0 mm deep (Z = 21.0..24.5) over the two +Y horn holes (Y > 1.5, leaving central ridge)
    # -Z arm: cut 1.6 mm deep (Z = -24.5..-22.4) over the two +Y horn holes (Y > 1.5)
    pb.sketch("XY", offset="clevis_half_h - 3.0", name="PosZFrontStepSketch")
    pb.polyline(
        [
            [-11.0, 1.5],
            [-2.5, 1.5],
            [0.0, 6.5],
            [2.5, 1.5],
            [11.0, 1.5],
            [11.0, 11.0],
            [-11.0, 11.0],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude(
        4.0,
        sketch="PosZFrontStepSketch",
        operation="cut",
        targets=["Moving_Jaw_SO101"],
        name="PosZFrontStepCut",
    )

    pb.sketch("XY", offset="-clevis_half_h - 1.0", name="NegZFrontStepSketch")
    pb.polyline(
        [
            [-11.0, 1.5],
            [-2.5, 1.5],
            [0.0, 6.5],
            [2.5, 1.5],
            [11.0, 1.5],
            [11.0, 11.0],
            [-11.0, 11.0],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude(
        2.6,  # Z = -25.0 .. -22.4
        sketch="NegZFrontStepSketch",
        operation="cut",
        targets=["Moving_Jaw_SO101"],
        name="NegZFrontStepCut",
    )

    # Inner circular servo-horn recess pocket on -Z arm (R=6.0, Z = -20.4 .. -18.9)
    pb.cylinder(
        2.0,
        radius=6.0,
        base=[0.0, 0.0, -20.4],
        axis=[0, 0, 1],
        operation="cut",
        targets=["Moving_Jaw_SO101"],
        name="NegZInnerHornRecess",
    )

    # ------------------------------------------------------------------
    # 2. Sculpted Stepped Moving Jaw (Y = -21..-82)
    #    Built as (XY stepped profile) INTERSECT (YZ smooth Z-taper silhouette)
    # ------------------------------------------------------------------
    # 2a. XY stepped jaw profile
    pb.sketch("XY", offset="-clevis_half_h", name="JawXYSketch")
    pb.cmd("sketch.line", {
        "points": [
            [-10.0, -21.0],
            [-10.0, -22.0],
            [-8.3, -24.0],
            [-8.3, -62.0],
            [-10.3, -62.0],
            [-10.3, -72.0],
            [-12.3, -72.0],
            [-12.3, -81.0],
        ],
        "closed": False,
    })
    # Rounded jaw tip at Y = -82.0
    pb.cmd("sketch.arc.three_point", {
        "start": [-12.3, -81.0],
        "through": [-10.0, -82.0],
        "end": [-7.3, -81.0],
    })
    # Dual-angle +X outer spine: 26.05 deg (-81..-60) then 6.05 deg (-60..-21)
    pb.cmd("sketch.line", {
        "points": [
            [-7.3, -81.0],
            [3.45, -60.0],
            [7.80, -21.0],
            [-10.0, -21.0],
        ],
        "closed": False,
    })
    pb.finish_sketch()
    pb.extrude(
        "2 * clevis_half_h",
        sketch="JawXYSketch",
        operation="new",
        name="JawXYExtrude",
        body_name="MovingJawBlade",
    )

    # 2b. YZ symmetric smooth Z-taper silhouette (sketch_x = +Y, sketch_y = +Z, normal = +X)
    pb.sketch("YZ", offset=-14.0, name="JawYZTaperSketch")
    pb.cmd("sketch.line", {
        "points": [[-21.0, -19.5], [-21.0, 19.5]],
        "closed": False,
    })
    # +Z taper spline from root (-21, 19.5) to tip apex (-82.0, 0.0)
    pb.cmd("sketch.spline.fit_point", {
        "points": [
            [-21.0, 19.50],
            [-22.5, 16.00],
            [-25.0, 10.89],
            [-30.0, 9.87],
            [-35.0, 9.20],
            [-40.0, 8.71],
            [-50.0, 7.98],
            [-60.0, 7.28],
            [-70.0, 6.18],
            [-75.0, 5.18],
            [-80.0, 3.13],
            [-81.5, 1.63],
            [-82.0, 0.00],
        ]
    })
    # -Z symmetric taper spline back to (-21, -19.5)
    pb.cmd("sketch.spline.fit_point", {
        "points": [
            [-82.0, 0.00],
            [-81.5, -1.63],
            [-80.0, -3.13],
            [-75.0, -5.18],
            [-70.0, -6.18],
            [-60.0, -7.28],
            [-50.0, -7.98],
            [-40.0, -8.71],
            [-35.0, -9.20],
            [-30.0, -9.87],
            [-25.0, -10.89],
            [-22.5, -16.00],
            [-21.0, -19.50],
        ]
    })
    pb.finish_sketch()
    pb.extrude(
        24.0,  # X = -14 .. +10
        sketch="JawYZTaperSketch",
        operation="new",
        name="JawYZTaperExtrude",
        body_name="JawTaperTool",
    )

    pb.combine("MovingJawBlade", ["JawTaperTool"], operation="intersect", name="SculptMovingJaw")
    pb.combine("Moving_Jaw_SO101", ["MovingJawBlade"], operation="join", name="JoinJawToClevis")

    # ------------------------------------------------------------------
    # 3. All 9 Clevis Horn & Pivot Mounting Holes (exact reference specs)
    # ------------------------------------------------------------------
    # Center hole on -Z arm: (0, 0, -24..-20.4), D=3.2 through
    pb.cylinder(
        5.0,
        diameter="horn_hole_d",
        base=[0.0, 0.0, -24.5],
        axis=[0, 0, 1],
        operation="cut",
        targets=["Moving_Jaw_SO101"],
        name="NegZCenterHole",
    )

    # 4x M3 holes on +Z arm and 4x M3 holes on -Z arm on R7.0 BCD at 45/135/225/315 deg
    # Front holes (+4.9497 Y): through the stepped arm (D3.2)
    # Rear holes  (-4.9497 Y): through (D3.2) + counterbore (D5.4 x 3.0 deep on +Z, x 1.6 deep on -Z)
    for idx, (ang, is_rear) in enumerate(
        [(45.0, False), (135.0, False), (225.0, True), (315.0, True)], start=1
    ):
        hx = f"horn_bcd_r * cos({ang} deg)"
        hy = f"horn_bcd_r * sin({ang} deg)"
        # +Z arm through-hole (Z = 17.0..24.5)
        pb.cylinder(
            8.0,
            diameter="horn_hole_d",
            base=[hx, hy, 17.0],
            axis=[0, 0, 1],
            operation="cut",
            targets=["Moving_Jaw_SO101"],
            name=f"PosZHornHole_{idx}",
        )
        # -Z arm through-hole (Z = -24.5..-18.0)
        pb.cylinder(
            7.0,
            diameter="horn_hole_d",
            base=[hx, hy, -24.5],
            axis=[0, 0, 1],
            operation="cut",
            targets=["Moving_Jaw_SO101"],
            name=f"NegZHornHole_{idx}",
        )
        if is_rear:
            # +Z arm counterbore (Z = 21.0..24.5, depth 3.0)
            pb.cylinder(
                3.5,
                diameter="horn_cb_d",
                base=[hx, hy, 21.0],
                axis=[0, 0, 1],
                operation="cut",
                targets=["Moving_Jaw_SO101"],
                name=f"PosZHornCB_{idx}",
            )
            # -Z arm counterbore (Z = -24.5..-22.4, depth 1.6)
            pb.cylinder(
                2.1,
                diameter="horn_cb_d",
                base=[hx, hy, -24.5],
                axis=[0, 0, 1],
                operation="cut",
                targets=["Moving_Jaw_SO101"],
                name=f"NegZHornCB_{idx}",
            )

    # ------------------------------------------------------------------
    # 4. All 11 Grip-Pad / Silicone-Band Pin Holes (D = 1.5 mm)
    # ------------------------------------------------------------------
    # 4 transverse Z-through holes spaced 10 mm along the 6.05-deg spine
    z_through_pts = [
        (1.9730, -28.8314),
        (0.9193, -38.7757),
        (-0.1344, -48.7200),
        (-1.1882, -58.6644),
    ]
    for idx, (hx, hy) in enumerate(z_through_pts, start=1):
        pb.cylinder(
            26.0,
            diameter="pin_hole_d",
            base=[hx, hy, -13.0],
            axis=[0, 0, 1],
            operation="cut",
            targets=["Moving_Jaw_SO101"],
            name=f"JawPinZ_{idx}",
        )

    # 4 angled through holes perpendicular to the 6.05-deg spine (axis = [-0.994433, 0.105371, 0])
    ang6_pts = [
        (7.4541, -24.5546),
        (6.4004, -34.4989),
        (5.3467, -44.4433),
        (4.2930, -54.3876),
    ]
    for idx, (hx, hy) in enumerate(ang6_pts, start=1):
        pb.cylinder(
            22.0,
            diameter="pin_hole_d",
            base=[hx + 2.0 * 0.994433, hy - 2.0 * 0.105371, 0.0],
            axis=[-0.994433, 0.105371, 0.0],
            operation="cut",
            targets=["Moving_Jaw_SO101"],
            name=f"JawPinAng6_{idx}",
        )

    # 1 angled through hole perpendicular to the 26.05-deg tip spine (axis = [-0.898422, 0.439133, 0])
    pb.cylinder(
        18.0,
        diameter="pin_hole_d",
        base=[1.5705 + 2.0 * 0.898422, -63.8519 - 2.0 * 0.439133, 0.0],
        axis=[-0.898422, 0.439133, 0.0],
        operation="cut",
        targets=["Moving_Jaw_SO101"],
        name="JawPinAng26_Through",
    )

    # 2 blind tip pin holes
    pb.cylinder(
        7.0,  # 1 mm lead-in + 6.0 mm blind depth
        diameter="pin_hole_d",
        base=[-2.8208 + 1.0 * 0.898422, -72.8361 - 1.0 * 0.439133, 0.0],
        axis=[-0.898422, 0.439133, 0.0],
        operation="cut",
        targets=["Moving_Jaw_SO101"],
        name="JawPinTipSpineBlind",
    )
    pb.cylinder(
        6.0,  # 1 mm lead-in + 5.0 mm blind depth from X=-10.3 step
        diameter="pin_hole_d",
        base=[-11.3, -67.0, 0.0],
        axis=[1, 0, 0],
        operation="cut",
        targets=["Moving_Jaw_SO101"],
        name="JawPinTipStepBlind",
    )

    pb.print_face("Moving_Jaw_SO101", [0.0, -5.0, 24.0])
    pb.appearance(
        ["Moving_Jaw_SO101"],
        "#e07b39",
        pbr={"metallic": 0.0, "roughness": 0.45, "dielectric_ior": 1.5},
    )
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build_moving_jaw,
        DEFAULT_OUT,
        ref_step=REF_STEP,
        param_tests=[
            {"horn_hole_d": "3.4", "pin_hole_d": "1.7"},
            {"clevis_half_h": "25.0"},
            {"horn_cb_d": "5.8"},
        ],
    )
