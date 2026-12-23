#!/usr/bin/env python3
"""Parametric SolidCraft model of open-source-leader-arm `rest_pose_holder_body`.

Curved cradle arm (10 mm thick, Z = 5..15 mm) with:
- Upper circular cradle hook (inner arc R = 20.3 mm around (144.722, -28.644),
  outer arc R = 25.3 mm around (144.722, -28.632), 45° beveled tip).
- Lower mounting wedge with a vertical +X face at X = 131.922 mm and a 10°
  tilted -X mating face.
- Two angled counterbored through holes (normal to the 10° tilted face, spaced
  13.0 mm apart at Z = 10.0 mm): Ø3.0 mm through bore and Ø6.0 mm counterbore
  leaving exactly 5.0 mm wall thickness from the 10° tilted face.

Coordinate frame matches reference `rest_pose_holder_body.step`:
  BBox X: [119.422, 131.922], Y: [-76.650, -10.742], Z: [5.0, 15.0].
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sc_helpers import PartBuilder, REPO_ROOT, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/open-source-leader-arm/cad_files/step/rest_pose_holder_body.step")
DEFAULT_OUT = REPO_ROOT / "open_source_leader_arm" / "parts" / "rest_pose_holder_body.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("rest_pose_holder_body")

    # Core parameters
    pb.param("z0", 5.0, "mm")
    pb.param("thickness", 10.0, "mm")
    pb.param("hole_d", 3.0, "mm")
    pb.param("cb_d", 6.0, "mm")
    pb.param("wall_under_cb", 5.0, "mm")

    # Exact 2D profile vertices & arc centers (matches reference STEP)
    v0 = [120.160574829542, -46.6114212405357]
    v4 = [125.457178289413, -76.6499521482272]
    v8 = [131.922008299828, -76.6440911889076]
    v10 = [131.922008299828, -44.4000424454963]
    v14 = [130.373654131690, -14.2839124760331]
    v16 = [126.832206735808, -10.7424650801508]
    v1 = [123.176528965444, -41.8943298415630]

    c_in = [144.722008299827, -28.6440911889076]   # R = 20.3
    c_out = [144.722008299827, -28.6322666441705]  # R = 25.3

    # 1. Main extruded cradle body (Z = 5..15)
    pb.sketch("XY", offset="z0", name="CradleBodySketch")
    pb.cmd("sketch.line", {
        "points": [v0, v4, v8, v10],
        "closed": False,
    })
    # Inner cradle arc R = 20.3 mm CW from v10 to v14
    pb.cmd("sketch.arc.center_point", {
        "center": c_in,
        "start": v10,
        "end": v14,
        "clockwise": True,
    })
    # 45° top tip face from v14 to v16
    pb.cmd("sketch.line", {
        "points": [v14, v16],
        "closed": False,
    })
    # Outer cradle arc R = 25.3 mm CCW from v16 to v1
    pb.cmd("sketch.arc.center_point", {
        "center": c_out,
        "start": v16,
        "end": v1,
    })
    # Transition step from v1 back to v0
    pb.cmd("sketch.line", {
        "points": [v1, v0],
        "closed": False,
    })
    pb.finish_sketch()

    pb.extrude(
        "thickness",
        operation="new",
        direction="positive",
        sketch="CradleBodySketch",
        name="CradleBody",
        body_name="rest_pose_holder_body",
    )

    # 2. Two angled counterbored through holes perpendicular to the 10° tilted face
    # Axis pointing outward (+X/+Y side, normal to counterbore floor):
    ux = math.cos(math.radians(10.0))   # 0.984807753012208
    uy = math.sin(math.radians(10.0))   # 0.173648177666930

    # Counterbore floor centers (exactly 5.0 mm along +u from the 10° tilted -X face, spaced 13.0 mm)
    holes_cb_floor = [
        ("Upper", 127.255549856470, -58.055171705673),
        ("Lower", 129.512976166140, -70.857672494831),
    ]
    for tag, fx, fy in holes_cb_floor:
        # Through Ø3.0 mm bore passing through the entire wedge
        pb.cylinder(
            20.0,
            diameter="hole_d",
            base=[fx - 10.0 * ux, fy - 10.0 * uy, "z0 + thickness / 2"],
            axis=[ux, uy, 0.0],
            operation="cut",
            name=f"ThroughHole{tag}",
        )
        # Ø6.0 mm counterbore starting at the floor plane (5.0 mm from tilted -X face)
        # and breaking out cleanly through the +X face
        pb.cylinder(
            12.0,
            diameter="cb_d",
            base=[
                f"({fx}) + (wall_under_cb - 5) * ({ux})",
                f"({fy}) + (wall_under_cb - 5) * ({uy})",
                "z0 + thickness / 2",
            ],
            axis=[ux, uy, 0.0],
            operation="cut",
            name=f"Counterbore{tag}",
        )

    pb.print_face("rest_pose_holder_body", [126.0, -60.0, 5.0])
    pb.appearance(
        ["rest_pose_holder_body"],
        "#e0a800",
        pbr={"metallic": 0.0, "roughness": 0.45, "dielectric_ior": 1.5},
    )
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build_part,
        DEFAULT_OUT,
        ref_step=REF_STEP,
        param_tests=[
            {"thickness": "12.0 mm", "hole_d": "3.2 mm"},
            {"cb_d": "6.4 mm", "wall_under_cb": "4.5 mm"},
        ],
    )
