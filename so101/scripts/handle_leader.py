#!/usr/bin/env python3
"""Parametric SolidCraft recreation of SO-101 Leader Handle (Handle_SO101).

Reference: SO-ARM100/STEP/SO101/Leader_Specific/Handle_SO101.step
BBox: X=[-93.879, -5.754], Y=[-12.5, 12.5], Z=[36.700, 96.768] (88.1 x 25.0 x 60.1 mm)
Volume: ~69,665 mm3

Architecture:
1. Extrude the ergonomic pistol-grip profile in the XZ plane symmetrically from
   Y = -handle_width/2 to +handle_width/2 (25 mm).
2. Fillet the entire outer grip perimeter on both Y = +/-12.5 side faces with
   R = grip_fillet_r (8.0 mm), leaving a 9 mm flat spine and rounded palm grip.
3. Build the exact 18-deg dovetail mating saddle tool body (trimmed by the 42-deg
   rear ramp plane matching Wrist_Roll_SO101's top boss) and subtract it.
4. Cut the 18-deg angled M2 retaining screw through-hole (D2.2) and counterbore
   (D4.0) from the rear underside into the dovetail ramp.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sc_helpers import PartBuilder, REPO_ROOT, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/SO-ARM100/STEP/SO101/Leader_Specific/Handle_SO101.step")
DEFAULT_OUT = REPO_ROOT / "so101" / "parts" / "handle_leader.sc"


def build_handle_leader() -> PartBuilder:
    pb = PartBuilder("Handle_SO101")

    # Key parametric dimensions
    pb.param("handle_width", "25.0", "mm")         # Overall handle width in Y (-12.5..+12.5)
    pb.param("grip_fillet_r", "8.0", "mm")         # Large ergonomic side-edge fillet radius
    pb.param("dovetail_top_z", "41.75", "mm")      # Dovetail pocket ceiling Z
    pb.param("dovetail_base_z", "37.95", "mm")     # Dovetail pocket base Z
    pb.param("dovetail_top_hw", "6.0", "mm")       # Half-width of dovetail at top (wider)
    pb.param("dovetail_bot_hw", "4.633", "mm")     # Half-width of dovetail at bottom (18 deg)
    pb.param("screw_hole_d", "2.2", "mm")          # M2 retaining screw clearance diameter
    pb.param("screw_cb_d", "4.0", "mm")            # M2 screw head counterbore diameter
    pb.param("screw_angle", "18.0", "deg")         # Screw axis tilt below +X

    # ------------------------------------------------------------------
    # 1. Main ergonomic grip extrusion in XZ plane (sketch y = -Z, normal = +Y)
    # ------------------------------------------------------------------
    pb.sketch("XZ", offset="-handle_width / 2", name="HandleProfile")

    # Front vertical face: X = -5.754, Z = 37.0 .. 63.0
    pb.cmd("sketch.line", {
        "points": [[-5.754, -37.0], [-5.754, -63.0]],
        "closed": False,
    })

    # Upper curved spine: (-5.754, 63.0) -> top crest (-76.619, 96.768)
    pb.cmd("sketch.spline.fit_point", {
        "points": [
            [-5.754, -63.000],
            [-17.500, -69.458],
            [-31.913, -79.422],
            [-48.000, -90.000],
            [-62.146, -94.915],
            [-76.619, -96.768],
        ]
    })

    # Rear palm + lower finger grip curve: (-76.619, 96.768) -> (-35.2, 37.0)
    # Constructed with an explicit circular arc around the rear palm nose (R ~ 12.2 mm)
    # joined cleanly to the upper slant and lower finger-grip spline so curvature stays
    # > 11 mm everywhere and the R8 ergonomic fillet rolls cleanly.
    pb.cmd("sketch.line", {
        "points": [[-76.619, -96.768], [-88.800, -84.200]],
        "closed": False,
    })
    pb.cmd("sketch.arc.three_point", {
        "start": [-88.800, -84.200],
        "through": [-93.879, -71.723],
        "end": [-83.500, -61.400],
    })
    pb.cmd("sketch.spline.fit_point", {
        "points": [
            [-83.500, -61.400],
            [-68.000, -56.600],
            [-52.000, -52.500],
            [-41.500, -48.500],
            [-36.500, -43.200],
            [-35.200, -37.000],
        ]
    })

    # Flat bottom baseline (Z = 37.0) so R8 fillet terminates cleanly; exact saddle contour
    # (Z = 37.1..38.0) is trimmed right after the fillet.
    pb.cmd("sketch.line", {
        "points": [[-35.200, -37.000], [-5.754, -37.000]],
        "closed": False,
    })
    pb.finish_sketch()

    pb.extrude(
        "handle_width",
        sketch="HandleProfile",
        operation="new",
        name="HandleBase",
        body_name="Handle_SO101",
    )

    # ------------------------------------------------------------------
    # 2. Large R8 ergonomic side fillets on both Y = +12.5 and Y = -12.5
    # ------------------------------------------------------------------
    pb.cmd("solid.fillet", {
        "edges": [
            # +Y side face edges (front vertical, top spine, rear slant, rear nose arc, underside)
            [-5.754, 12.5, 50.0],
            [-40.906, 12.5, 85.935],
            [-82.7, 12.5, 90.5],
            [-93.879, 12.5, 71.723],
            [-60.0, 12.5, 54.5],
            # -Y side face edges
            [-5.754, -12.5, 50.0],
            [-40.906, -12.5, 85.935],
            [-82.7, -12.5, 90.5],
            [-93.879, -12.5, 71.723],
            [-60.0, -12.5, 54.5],
        ],
        "radius": "grip_fillet_r",
        "tangent_chain": False,
        "body": "Handle_SO101",
        "name": "GripSideFillets",
    })

    # Trim the bottom saddle clearance (Z=38.0 front flat, Z=36.7..37.1 rear curve)
    pb.sketch("XZ", offset="-handle_width / 2 - 1", name="BottomSaddleTrim")
    pb.polyline(
        [
            [-36.0, -36.0],
            [-4.0, -36.0],
            [-4.0, -38.0],
            [-21.837, -38.0],
            [-26.474, -37.565],
            [-30.220, -36.797],
            [-32.117, -36.724],
            [-33.784, -37.100],
            [-36.0, -37.100],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude(
        "handle_width + 2",
        sketch="BottomSaddleTrim",
        operation="cut",
        name="BottomSaddleCut",
    )

    # ------------------------------------------------------------------
    # 3. Dovetail mating pocket (tool body trimmed by 42-deg rear ramp)
    # ------------------------------------------------------------------
    # YZ sketch: sketch_x = +Y, sketch_y = +Z, normal = +X
    pb.sketch("YZ", offset=-30.0, name="DovetailProfile")
    pb.polyline(
        [
            ["-dovetail_bot_hw", 35.0],
            ["-dovetail_bot_hw", "dovetail_base_z"],
            ["-dovetail_top_hw", "dovetail_top_z"],
            ["dovetail_top_hw", "dovetail_top_z"],
            ["dovetail_bot_hw", "dovetail_base_z"],
            ["dovetail_bot_hw", 35.0],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude(
        26.0,
        sketch="DovetailProfile",
        operation="new",
        name="DovetailTool",
        body_name="DovetailToolBody",
    )

    # Trim the rear of DovetailToolBody along the 42-deg ramp plane:
    # 0.6691*x - 0.7431*z = -46.329 -> passes through (-22.873, 41.75) and (-27.860, 37.259)
    pb.sketch("XZ", offset=-10.0, name="DovetailRampTrim")
    pb.polyline(
        [
            [-32.0, -44.0],
            [-20.37, -44.0],    # on ramp line at Z=44.0: x = (-46.329 + 0.7431*44)/0.6691 = -20.374
            [-30.36, -35.0],    # on ramp line at Z=35.0: x = (-46.329 + 0.7431*35)/0.6691 = -30.370
            [-32.0, -35.0],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude(
        20.0,
        sketch="DovetailRampTrim",
        operation="cut",
        targets=["DovetailToolBody"],
        name="TrimDovetailRear",
    )

    pb.combine(
        "Handle_SO101",
        ["DovetailToolBody"],
        operation="cut",
        name="DovetailPocketCut",
    )

    # Small R1.0 front fillet at the entry of the dovetail roof (X=-5.754, Z=41.75)
    pb.fillet(
        edges=[[-5.754, 0.0, 41.75]],
        radius=1.0,
        body="Handle_SO101",
        name="DovetailFrontFillet",
    )

    # ------------------------------------------------------------------
    # 4. Angled 18-deg M2 retaining screw hole + counterbore
    # ------------------------------------------------------------------
    # Hole axis: [cos(18 deg), 0, -sin(18 deg)] = [0.951057, 0, -0.309017]
    # Passes through (-38.4697, 0, 43.6377) -> (-24.864, 0, 39.217)
    # Counterbore bottom at (-27.260, 0, 39.996)
    pb.cylinder(
        18.0,
        diameter="screw_hole_d",
        base=[-40.3718, 0.0, 44.2558],
        axis=["cos(screw_angle)", 0, "-sin(screw_angle)"],
        operation="cut",
        name="RetainingScrewHole",
    )
    pb.cylinder(
        15.5,
        diameter="screw_cb_d",
        base=[-42.000, 0.0, 44.785],
        axis=["cos(screw_angle)", 0, "-sin(screw_angle)"],
        operation="cut",
        name="RetainingScrewCB",
    )

    pb.print_face("Handle_SO101", [-45.0, 12.5, 65.0])
    pb.appearance(
        ["Handle_SO101"],
        "#e07b39",
        pbr={"metallic": 0.0, "roughness": 0.45, "dielectric_ior": 1.5},
    )
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build_handle_leader,
        DEFAULT_OUT,
        ref_step=REF_STEP,
        param_tests=[
            {"handle_width": "27.0"},
            {"screw_hole_d": "2.5", "screw_cb_d": "4.4"},
            {"grip_fillet_r": "7.0"},
        ],
    )
