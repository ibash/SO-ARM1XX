#!/usr/bin/env python3
"""RB9.01.062.100 Nail — locking wedge pin for SO-ARM parallel gripper."""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sc_helpers import PartBuilder, standard_cli_main

OUT_SC = Path(__file__).resolve().parents[1] / "parts" / "nail.sc"


def build() -> PartBuilder:
    pb = PartBuilder("Nail")

    # Parametric dimensions (mm) matching RB9.01.062.100 Nail.STL
    # Overall bbox: 4.2 x 5.0 x 9.0 mm, vol ~ 128.15 mm3
    pb.param("body_x", "3.3 mm")          # Main shank thickness in X
    pb.param("body_y", "4.0 mm")          # Main shank width in Y (from -2.0 to +2.0)
    pb.param("skirt_flare", "0.5 mm")     # 45-deg bottom flare on ±Y sides (total Y = 5.0)
    pb.param("total_h", "9.0 mm")         # Overall height in Z
    pb.param("rib_protrude", "0.9 mm")    # Trapezoidal wedge rib protrusion (+X, total X = 4.2)
    pb.param("rib_h", "4.5 mm")           # Wedge rib height in Z
    pb.param("edge_chamfer", "0.3 mm")    # Back vertical edge & top perimeter chamfer

    # 1. Main shank + 45-deg bottom skirt extruded along +X (0..body_x)
    # Sketch on YZ plane: sketch x = world +Y, sketch y = world +Z, normal = +X
    pb.sketch("YZ", name="ShankProfile")
    pb.polyline([
        ["-(body_y/2 + skirt_flare)", 0],
        ["body_y/2 + skirt_flare", 0],
        ["body_y/2", "skirt_flare"],
        ["body_y/2", "total_h"],
        ["-body_y/2", "total_h"],
        ["-body_y/2", "skirt_flare"],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude("body_x", operation="new", name="Shank", body_name="Nail")

    # 2. Front 60-deg trapezoidal locking rib on +X face (Z = 0..rib_h)
    # Taper angle is 60 deg from Y (normal = (cos 30, ±sin 30, 0)):
    # inset along Y = rib_protrude * sqrt(3) = 0.9 * 1.73205 = 1.55885 -> tip half-width = 2.0 - 1.55885 = 0.44115
    pb.sketch("XY", name="RibProfile")
    pb.polyline([
        ["body_x", "-body_y/2"],
        ["body_x + rib_protrude", "-(body_y/2 - rib_protrude * 1.7320508)"],
        ["body_x + rib_protrude", "body_y/2 - rib_protrude * 1.7320508"],
        ["body_x", "body_y/2"],
    ], closed=True)
    pb.finish_sketch()
    pb.extrude("rib_h", operation="join", name="LockRib", targets=["Nail"])

    # 3. Chamfer the 2 vertical back edges at X=0 by edge_chamfer (0.3 mm)
    pb.chamfer(
        edges=[
            [0.0, -2.0, 5.0],
            [0.0, 2.0, 5.0],
        ],
        distance="edge_chamfer",
        body="Nail",
        name="BackEdgeChamfers",
    )

    # 4. Chamfer the top perimeter edges at Z=9.0 by edge_chamfer (0.3 mm)
    pb.chamfer(
        edges=[
            [0.0, 0.0, 9.0],
            [3.3, 0.0, 9.0],
            [1.65, -2.0, 9.0],
            [1.65, 2.0, 9.0],
        ],
        distance="edge_chamfer",
        body="Nail",
        name="TopChamfer",
    )

    pb.print_face("Nail", [1.5, 0.0, 0.0])
    pb.appearance(["Nail"], "#e67e22", pbr={"metallic": 0.0, "roughness": 0.45, "dielectric_ior": 1.5})
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build,
        OUT_SC,
        param_tests=[
            {"total_h": "10.0 mm"},
            {"rib_h": "5.0 mm"},
        ],
    )
