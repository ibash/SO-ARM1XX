#!/usr/bin/env python3
"""Parametric SolidCraft recreation of SO-101 Leader Trigger (Trigger_SO101).

Reference: SO-ARM100/STEP/SO101/Leader_Specific/Trigger_SO101.step
BBox: X=[-32.0, 10.0], Y=[-51.0, 10.0], Z=[-26.0, 6.0] (42.0 x 61.0 x 32.0 mm)
Volume: ~11,177 mm3

Architecture:
1. Shared outer silhouette sketch (R10 horn nose at (0,0), R14 semicircular loop tip
   at (-18,-37), smooth spline cheeks) and R8 inner finger-slot capsule sketch.
2. Build BottomLoop body (Z = -26..-14) with R2 vertical rear corners and R2 top &
   bottom loop rims (outer & inner).
3. Build UpperFlangeAndLegs body (Z = -18..6): top mounting flange (Z = 0..6) plus
   two vertical drop legs descending cleanly into BottomLoop, with R2 vertical leg
   fillets, R2 top flange rims, and R2 underside step fillets.
4. Combine (join) UpperFlangeAndLegs + BottomLoop into one clean closed solid.
5. Cut horn mounting holes at (0,0): D5.2 center through-hole + 4x M3 counterbored
   holes (D3.2 through, CB D5.2 x 2.5 deep from Z=6) on R7.0 bolt circle.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sc_helpers import PartBuilder, REPO_ROOT, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/SO-ARM100/STEP/SO101/Leader_Specific/Trigger_SO101.step")
DEFAULT_OUT = REPO_ROOT / "so101" / "parts" / "trigger_leader.sc"


def _line_intersection(n1: tuple[float, float], d1: float, n2: tuple[float, float], d2: float) -> list[float]:
    """Solve n1 . p = d1 and n2 . p = d2."""
    det = n1[0] * n2[1] - n1[1] * n2[0]
    x = (d1 * n2[1] - n1[1] * d2) / det
    y = (n1[0] * d2 - d1 * n2[0]) / det
    return [round(x, 4), round(y, 4)]


def _draw_outer_profile(pb: PartBuilder) -> None:
    """Draw the shared outer XY silhouette in the active sketch."""
    lcx, lcy, lr = -18.0, -37.0, 14.0
    ux, uy = 18.0 / math.hypot(18.0, 37.0), 37.0 / math.hypot(18.0, 37.0)
    vx, vy = uy, -ux

    loop_r_pt = [round(lcx + lr * vx, 4), round(lcy + lr * vy, 4)]
    loop_l_pt = [round(lcx - lr * vx, 4), round(lcy - lr * vy, 4)]
    loop_bot_pt = [round(lcx - lr * ux, 4), round(lcy - lr * uy, 4)]

    horn_top = [0.0, 10.0]
    horn_mid = [7.808, 6.247]
    horn_right = [9.6968, -2.444]

    pb.cmd("sketch.arc.three_point", {"start": horn_top, "through": horn_mid, "end": horn_right})
    pb.cmd("sketch.spline.fit_point", {
        "points": [
            horn_right,
            [8.639, -6.565],
            [6.742, -13.450],
            [3.936, -22.135],
            [1.456, -28.512],
            [-0.333, -32.615],
            [-2.421, -37.084],
            [-4.197, -40.710],
            loop_r_pt,
        ]
    })
    pb.cmd("sketch.arc.three_point", {"start": loop_r_pt, "through": loop_bot_pt, "end": loop_l_pt})
    pb.cmd("sketch.spline.fit_point", {
        "points": [
            loop_l_pt,
            [-27.811, -25.398],
            [-23.625, -17.067],
            [-20.033, -9.896],
            [-17.085, -4.127],
            [-13.922, 1.620],
            [-10.039, 6.962],
            [-7.368, 8.909],
            [-4.032, 9.820],
            horn_top,
        ]
    })


def build_trigger_leader() -> PartBuilder:
    pb = PartBuilder("Trigger_SO101")

    # Key parametric dimensions (mm)
    pb.param("flange_thick", "6.0", "mm")       # Top horn mounting flange thickness (Z=0..6)
    pb.param("loop_thick", "12.0", "mm")        # Bottom finger loop thickness (Z=-26..-14)
    pb.param("drop_depth", "26.0", "mm")        # Total drop below Z=0 (bottom at Z=-26)
    pb.param("horn_r", "10.0", "mm")            # Outer radius around servo horn origin
    pb.param("loop_outer_r", "14.0", "mm")      # Finger loop outer radius
    pb.param("loop_inner_r", "8.0", "mm")       # Finger slot radius (wall = 6.0 mm)
    pb.param("center_hole_d", "5.2", "mm")      # Central horn boss screw clearance
    pb.param("bolt_circle_r", "7.0", "mm")      # STS3215 horn bolt circle radius (14mm BCD)
    pb.param("bolt_hole_d", "3.2", "mm")        # M3 horn screw clearance
    pb.param("bolt_cb_d", "5.2", "mm")          # M3 screw head counterbore diameter
    pb.param("bolt_cb_depth", "2.5", "mm")      # Counterbore depth from Z=6
    pb.param("fillet_r", "2.0", "mm")           # Uniform ergonomic edge fillet radius

    # Step-plane polygons
    nL = (0.7686, 0.6397)
    nR = (0.5154, 0.8569)
    p_in_corner = _line_intersection(nL, -18.606, nR, -21.399)
    p_in_L = [round(p_in_corner[0] - 0.6397 * 30.0, 4), round(p_in_corner[1] + 0.7686 * 30.0, 4)]
    p_in_R = [round(p_in_corner[0] + 0.8569 * 30.0, 4), round(p_in_corner[1] - 0.5154 * 30.0, 4)]
    under_poly = [p_in_corner, p_in_L, [-35.0, 20.0], [20.0, 20.0], [20.0, -35.0], p_in_R]

    p_out_corner = _line_intersection(nL, -24.606, nR, -29.399)
    p_out_L = [round(p_out_corner[0] - 0.6397 * 30.0, 4), round(p_out_corner[1] + 0.7686 * 30.0, 4)]
    p_out_R = [round(p_out_corner[0] + 0.8569 * 30.0, 4), round(p_out_corner[1] - 0.5154 * 30.0, 4)]
    above_poly = [p_out_corner, p_out_L, [-45.0, -10.0], [-45.0, -60.0], [15.0, -60.0], p_out_R]

    # ------------------------------------------------------------------
    # 1. Bottom Finger Loop (Z = -drop_depth .. -drop_depth + loop_thick)
    # ------------------------------------------------------------------
    pb.sketch("XY", offset="-drop_depth", name="LoopOuterSketch")
    _draw_outer_profile(pb)
    pb.finish_sketch()
    pb.extrude(
        "loop_thick",
        sketch="LoopOuterSketch",
        operation="new",
        name="LoopBlank",
        body_name="Trigger_SO101",
    )

    pb.sketch("XY", offset="-drop_depth - 1", name="LoopSlotSketch")
    pb.slot_c2c([-18.0, -37.0], [-12.327, -25.339], "2 * loop_inner_r")
    pb.finish_sketch()
    pb.extrude(
        "loop_thick + 2",
        sketch="LoopSlotSketch",
        operation="cut",
        targets=["Trigger_SO101"],
        name="LoopSlotCut",
    )

    pb.sketch("XY", offset="-drop_depth - 1", name="LoopRearTrimSketch")
    pb.polyline(under_poly, closed=True)
    pb.finish_sketch()
    pb.extrude(
        "loop_thick + 2",
        sketch="LoopRearTrimSketch",
        operation="cut",
        targets=["Trigger_SO101"],
        name="LoopRearTrim",
    )

    # Fillet bottom loop vertical rear corners and top/bottom rims (all R2)
    pb.fillet(
        edges=[
            [-18.8, -6.5, -20.0],
            [-9.272, -17.945, -20.0],
            [2.0, -26.2, -20.0],
            [-5.102, -21.904, -20.0],
        ],
        radius="fillet_r",
        body="Trigger_SO101",
        name="LoopVertFillets",
    )
    pb.fillet(
        edges=[
            [-24.12, -49.59, -26.0],   # Bottom outer rim
            [-21.50, -44.20, -26.0],   # Bottom inner rim
            [-24.12, -49.59, -14.0],   # Top outer rim
            [-21.50, -44.20, -14.0],   # Top inner rim
        ],
        radius="fillet_r",
        body="Trigger_SO101",
        name="LoopRimFillets",
    )

    # ------------------------------------------------------------------
    # 2. Upper Flange + Vertical Drop Legs (Z = -20 .. +flange_thick)
    # ------------------------------------------------------------------
    pb.sketch("XY", offset="-drop_depth + loop_thick / 2", name="UpperOuterSketch")
    _draw_outer_profile(pb)
    pb.finish_sketch()
    pb.extrude(
        "drop_depth - loop_thick / 2 + flange_thick",
        sketch="UpperOuterSketch",
        operation="new",
        name="UpperBlank",
        body_name="UpperTrigger",
    )

    pb.sketch("XY", offset="-drop_depth + loop_thick / 2 - 1", name="UpperSlotSketch")
    pb.slot_c2c([-18.0, -37.0], [-12.327, -25.339], "2 * loop_inner_r")
    pb.finish_sketch()
    pb.extrude(
        "drop_depth - loop_thick / 2 + flange_thick + 2",
        sketch="UpperSlotSketch",
        operation="cut",
        targets=["UpperTrigger"],
        name="UpperSlotCut",
    )

    pb.sketch("XY", offset="-drop_depth + loop_thick / 2 - 1", name="UnderFlangeCutSketch")
    pb.polyline(under_poly, closed=True)
    pb.finish_sketch()
    pb.extrude(
        "drop_depth - loop_thick / 2 + 1",
        sketch="UnderFlangeCutSketch",
        operation="cut",
        targets=["UpperTrigger"],
        name="UnderFlangeCut",
    )

    pb.sketch("XY", offset="-drop_depth + loop_thick / 2 - 1", name="AboveLoopCutSketch")
    pb.polyline(above_poly, closed=True)
    pb.finish_sketch()
    pb.extrude(
        "drop_depth - loop_thick / 2 + flange_thick + 2",
        sketch="AboveLoopCutSketch",
        operation="cut",
        targets=["UpperTrigger"],
        name="AboveLoopCut",
    )

    # Fillet vertical leg corners, top flange rim, and underside step on UpperTrigger
    pb.fillet(
        edges=[
            [-18.8, -6.5, -7.0],
            [-9.272, -17.945, -7.0],
            [-21.2, -13.0, -7.0],
            [-16.570, -18.557, -7.0],
            [2.0, -26.2, -7.0],
            [-5.102, -21.904, -7.0],
            [-0.4, -34.1, -7.0],
            [-6.254, -30.547, -7.0],
        ],
        radius="fillet_r",
        body="UpperTrigger",
        name="VerticalLegFillets",
    )
    pb.fillet(
        edges=[
            [7.808, 6.247, 6.0],       # Top flange outer rim
            [-10.0, -17.68, 6.0],      # Top slot inner rim
        ],
        radius="fillet_r",
        body="UpperTrigger",
        name="TopRimFillet",
    )
    pb.cmd("solid.fillet", {
        "edges": [
            [-14.5, -11.7, 0.0],       # Underside step of left leg
            [-0.2, -24.8, 0.0],        # Underside step of right leg
        ],
        "radius": "fillet_r",
        "tangent_chain": False,
        "body": "UpperTrigger",
        "name": "FlangeUnderStepFillet",
    })

    # ------------------------------------------------------------------
    # 3. Combine Bottom Loop + Upper Flange & Legs into one solid
    # ------------------------------------------------------------------
    pb.combine("Trigger_SO101", ["UpperTrigger"], operation="join", name="JoinTriggerBodies")

    # ------------------------------------------------------------------
    # 4. Horn mounting holes (central D5.2 + 4x M3 CB on R7.0 BCD)
    # ------------------------------------------------------------------
    pb.cylinder(
        "flange_thick + 2",
        diameter="center_hole_d",
        base=[0, 0, -1],
        axis=[0, 0, 1],
        operation="cut",
        name="CenterHole",
    )

    base_ang = math.degrees(math.atan2(5.981212, 3.636634))  # 58.69785 deg
    for k in range(4):
        ang = base_ang + k * 90.0
        x_expr = f"bolt_circle_r * cos({ang:.4f} deg)"
        y_expr = f"bolt_circle_r * sin({ang:.4f} deg)"
        pb.cylinder(
            "flange_thick + 2",
            diameter="bolt_hole_d",
            base=[x_expr, y_expr, -1],
            axis=[0, 0, 1],
            operation="cut",
            name=f"HornHole_{k+1}",
        )
        pb.cylinder(
            "bolt_cb_depth + 1",
            diameter="bolt_cb_d",
            base=[x_expr, y_expr, "flange_thick - bolt_cb_depth"],
            axis=[0, 0, 1],
            operation="cut",
            name=f"HornCB_{k+1}",
        )

    pb.print_face("Trigger_SO101", [0.0, 5.0, 6.0])
    pb.appearance(
        ["Trigger_SO101"],
        "#e07b39",
        pbr={"metallic": 0.0, "roughness": 0.45, "dielectric_ior": 1.5},
    )
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build_trigger_leader,
        DEFAULT_OUT,
        ref_step=REF_STEP,
        param_tests=[
            {"flange_thick": "7.0"},
            {"bolt_hole_d": "3.4", "center_hole_d": "5.5"},
            {"fillet_r": "1.5"},
        ],
    )
