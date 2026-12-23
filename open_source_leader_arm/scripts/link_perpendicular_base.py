#!/usr/bin/env python3
"""Parametric SolidCraft model of open-source-leader-arm `link_perpendicular_base`.

Circular mounting base plate (Ø40 mm, 2 mm thick) with a raised Ø10 mm central boss
(+3 mm), a through double-D shaft bore (Ø8.3 mm with 6.3 mm flats), and two Ø3 mm
mounting holes at Y = ±15 mm.

Coordinate frame matches reference `link_perpendicular_base.step`:
  Center at (50, 0), Z from 1.95 to 6.95 mm.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sc_helpers import PartBuilder, REPO_ROOT, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/open-source-leader-arm/cad_files/step/link_perpendicular_base.step")
DEFAULT_OUT = REPO_ROOT / "open_source_leader_arm" / "parts" / "link_perpendicular_base.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("link_perpendicular_base")

    # Coordinate frame anchor (matches reference STEP)
    cx = 50.0
    cy = 0.0
    z0 = 1.95

    # Core parametric dimensions
    pb.param("cx", cx, "mm")
    pb.param("cy", cy, "mm")
    pb.param("z0", z0, "mm")
    pb.param("flange_d", 40.0, "mm")
    pb.param("flange_t", 2.0, "mm")
    pb.param("boss_d", 10.0, "mm")
    pb.param("boss_h", 3.0, "mm")
    pb.param("bore_d", 8.3, "mm")
    pb.param("bore_flat_w", 6.3, "mm")
    pb.param("mount_hole_d", 3.0, "mm")
    pb.param("mount_hole_offset", 15.0, "mm")

    # 1. Base flange disc (Z: z0 .. z0 + flange_t)
    pb.cylinder(
        "flange_t",
        diameter="flange_d",
        base=["cx", "cy", "z0"],
        axis=[0, 0, 1],
        operation="new",
        name="BaseFlange",
        body_name="link_perpendicular_base",
    )

    # 2. Central shaft boss (Z: z0 .. z0 + flange_t + boss_h, joined)
    pb.cylinder(
        "flange_t + boss_h",
        diameter="boss_d",
        base=["cx", "cy", "z0"],
        axis=[0, 0, 1],
        operation="join",
        name="CenterBoss",
    )

    # 3. Through double-D bore (Ø8.3 mm clipped at X = cx ± 3.15 mm)
    r_bore = 4.15
    dx = 3.15
    dy = math.sqrt(r_bore * r_bore - dx * dx)

    pb.sketch("XY", offset="z0", name="DoubleDBoreSketch")
    pb.cmd("sketch.line", {
        "points": [[cx + dx, cy - dy], [cx + dx, cy + dy]],
        "closed": False,
    })
    pb.cmd("sketch.arc.center_point", {
        "center": [cx, cy],
        "start": [cx + dx, cy + dy],
        "end": [cx - dx, cy + dy],
    })
    pb.cmd("sketch.line", {
        "points": [[cx - dx, cy + dy], [cx - dx, cy - dy]],
        "closed": False,
    })
    pb.cmd("sketch.arc.center_point", {
        "center": [cx, cy],
        "start": [cx - dx, cy - dy],
        "end": [cx + dx, cy - dy],
    })
    pb.finish_sketch()

    pb.extrude(
        "flange_t + boss_h + 1",
        operation="cut",
        direction="positive",
        sketch="DoubleDBoreSketch",
        start_offset=-0.5,
        name="DoubleDBoreCut",
    )

    # 4. Two Ø3.0 mm mounting holes at (cx, cy ± 15)
    pb.cylinder(
        "flange_t + 1",
        diameter="mount_hole_d",
        base=["cx", "cy + mount_hole_offset", "z0 - 0.5"],
        axis=[0, 0, 1],
        operation="cut",
        name="MountHolePosY",
    )
    pb.cylinder(
        "flange_t + 1",
        diameter="mount_hole_d",
        base=["cx", "cy - mount_hole_offset", "z0 - 0.5"],
        axis=[0, 0, 1],
        operation="cut",
        name="MountHoleNegY",
    )

    pb.print_face("link_perpendicular_base", [cx, 10.0, z0])
    pb.appearance(
        ["link_perpendicular_base"],
        "#767b80",
        pbr={"metallic": 0.0, "roughness": 0.45, "dielectric_ior": 1.5},
    )
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build_part,
        DEFAULT_OUT,
        ref_step=REF_STEP,
        param_tests=[
            {"flange_t": "2.5 mm", "boss_h": "4.0 mm"},
            {"flange_d": "44.0 mm", "mount_hole_d": "3.2 mm"},
        ],
    )
