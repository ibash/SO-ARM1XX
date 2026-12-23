#!/usr/bin/env python3
"""Parametric SolidCraft model of open-source-leader-arm `handle_body`.

Cylindrical grip handle consisting of:
- Base flange disc (Ø40 mm, 5 mm thick, Z = 0..5 mm).
- Cylindrical grip shaft (OD Ø20 mm, top at Z = 105 mm) with R = 3 mm fillet at
  base junction and a blind Ø10 mm axial bore from Z = 105 mm down to Z = 5 mm
  with an R = 3 mm bottom floor fillet.
- 4 Ø3 mm mounting holes on R = 15.525 mm at 0°/90°/180°/270°.
- Two 45° tapered alignment pins on top of flange (Z = 5..5.7 mm) and two 45°
  tapered alignment recesses on bottom of flange (Z = 0..1.0 mm) at R = 15.525 mm,
  angles -20° and 160°.

Coordinate frame matches reference `handle_body.step`:
  BBox X: [-20, 20], Y: [-20, 20], Z: [0, 105].
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sc_helpers import PartBuilder, REPO_ROOT, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/open-source-leader-arm/cad_files/step/handle_body.step")
DEFAULT_OUT = REPO_ROOT / "open_source_leader_arm" / "parts" / "handle_body.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("handle_body")

    # Core parameters
    pb.param("flange_d", 40.0, "mm")
    pb.param("flange_t", 5.0, "mm")
    pb.param("shaft_od", 20.0, "mm")
    pb.param("shaft_id", 10.0, "mm")
    pb.param("total_h", 105.0, "mm")
    pb.param("fillet_r", 3.0, "mm")
    pb.param("mount_hole_d", 3.0, "mm")
    pb.param("bcd_r", 15.525, "mm")
    pb.param("pin_h", 0.7, "mm")
    pb.param("pin_r_base", 1.5, "mm")
    pb.param("pin_r_top", 0.8, "mm")
    pb.param("recess_depth", 1.0, "mm")
    pb.param("recess_r_open", 1.65, "mm")
    pb.param("recess_r_bottom", 0.65, "mm")

    # 1. Base flange disc (Z: 0 .. flange_t)
    pb.cylinder(
        "flange_t",
        diameter="flange_d",
        base=[0, 0, 0],
        axis=[0, 0, 1],
        operation="new",
        name="BaseFlange",
        body_name="handle_body",
    )

    # 2. Grip shaft cylinder (Z: flange_t .. total_h, joined)
    pb.cylinder(
        "total_h - flange_t",
        diameter="shaft_od",
        base=[0, 0, "flange_t"],
        axis=[0, 0, 1],
        operation="join",
        name="GripShaft",
    )

    # 3. Outer R = 3 mm fillet at shaft-to-flange junction (R = 10, Z = 5)
    pb.fillet(
        edges=[[10.0, 0.0, 5.0]],
        radius="fillet_r",
        body="handle_body",
        name="OuterBaseFillet",
    )

    # 4. Blind axial bore from Z = total_h down to Z = flange_t
    pb.cylinder(
        "total_h - flange_t + 1",
        diameter="shaft_id",
        base=[0, 0, "flange_t"],
        axis=[0, 0, 1],
        operation="cut",
        name="AxialBore",
    )

    # 5. Inner R = 3 mm fillet at bottom of blind bore (R = 5, Z = 5)
    pb.fillet(
        edges=[[5.0, 0.0, 5.0]],
        radius="fillet_r",
        body="handle_body",
        name="InnerBoreFillet",
    )

    # 6. Four Ø3.0 mm mounting holes on R = 15.525 mm at 0/90/180/270 deg
    for tag, bx, by in [
        ("PosX", "bcd_r", 0),
        ("NegX", "-bcd_r", 0),
        ("PosY", 0, "bcd_r"),
        ("NegY", 0, "-bcd_r"),
    ]:
        pb.cylinder(
            "flange_t + 1",
            diameter="mount_hole_d",
            base=[bx, by, -0.5],
            axis=[0, 0, 1],
            operation="cut",
            name=f"MountHole{tag}",
        )

    # 7. Tapered alignment pins on top (+Z) and recesses on bottom (+Z into base)
    # Located at R = 15.525 mm, angle -20° and +160°
    ang = math.radians(-20.0)
    px = 15.525 * math.cos(ang)  # +14.5887279377
    py = 15.525 * math.sin(ang)  # -5.3098627251

    for idx, (cx_p, cy_p) in enumerate([(px, py), (-px, -py)], 1):
        pb.cone(
            "pin_h",
            radius="pin_r_base",
            top_radius="pin_r_top",
            base=[cx_p, cy_p, "flange_t"],
            axis=[0, 0, 1],
            operation="join",
            name=f"AlignPin{idx}",
        )
        pb.cone(
            "recess_depth",
            radius="recess_r_open",
            top_radius="recess_r_bottom",
            base=[cx_p, cy_p, 0],
            axis=[0, 0, 1],
            operation="cut",
            name=f"AlignRecess{idx}",
        )

    pb.print_face("handle_body", [0.0, 0.0, 0.0])
    pb.appearance(
        ["handle_body"],
        "#c8ccd0",
        pbr={"metallic": 0.0, "roughness": 0.45, "dielectric_ior": 1.5},
    )
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build_part,
        DEFAULT_OUT,
        ref_step=REF_STEP,
        param_tests=[
            {"total_h": "115.0 mm", "fillet_r": "2.5 mm"},
            {"flange_d": "44.0 mm", "mount_hole_d": "3.2 mm"},
        ],
    )
