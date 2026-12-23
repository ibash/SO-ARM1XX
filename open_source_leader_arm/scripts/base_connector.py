#!/usr/bin/env python3
"""Parametric SolidCraft recreation of open-source-leader-arm `base_connector`."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from sc_helpers import PartBuilder, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/open-source-leader-arm/cad_files/step/base_connector.step")
OUT_SC = ROOT / "open_source_leader_arm" / "parts" / "base_connector.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("base_connector")

    # Coordinate frame matching reference STEP
    pb.param("cx", -28.1506508588791, "mm")
    pb.param("cy", 0.0, "mm")
    pb.param("z0", 5.0, "mm")

    # Disc geometry
    pb.param("od", 60.0, "mm")
    pb.param("thickness", 5.0, "mm")
    pb.param("bore_d", 15.0, "mm")
    pb.param("hole_d", 3.0, "mm")

    # Bolt circle radii & angular offsets
    pb.param("outer_bc_r", 26.25, "mm")
    pb.param("mid_bc_r", 15.525, "mm")
    pb.param("inner_bc_r", 11.3, "mm")
    pb.param("inner_angle_deg", 1.63200076344, "deg")

    # 45-degree conical alignment features
    pb.param("outer_pin_r", 1.5, "mm")
    pb.param("inner_pin_r", 1.65, "mm")
    pb.param("pin_h", 0.7, "mm")
    pb.param("pin_angle_deg", 25.0, "deg")
    pb.param("socket_r", 1.65, "mm")
    pb.param("socket_depth", 1.0, "mm")

    # 1. Main circular flange disc
    pb.cylinder(
        height="thickness",
        diameter="od",
        base=["cx", "cy", "z0"],
        operation="new",
        name="flange_disc",
        body_name="base_connector",
    )

    # 2. Center wire/shaft clearance bore
    pb.cylinder(
        height="thickness + 2",
        diameter="bore_d",
        base=["cx", "cy", "z0 - 1"],
        operation="cut",
        targets=["base_connector"],
        name="center_bore",
    )

    # 3. Outer 4 M3 holes (R=26.25 at 0, 90, 180, 270 deg)
    for idx, ang in enumerate((0, 90, 180, 270)):
        pb.cylinder(
            height="thickness + 2",
            diameter="hole_d",
            base=[f"cx + outer_bc_r * cos({ang})", f"cy + outer_bc_r * sin({ang})", "z0 - 1"],
            operation="cut",
            targets=["base_connector"],
            name=f"outer_hole_{idx + 1}",
        )

    # 4. Mid 4 M3 holes (R=15.525 at 45, 135, 225, 315 deg)
    for idx, ang in enumerate((45, 135, 225, 315)):
        pb.cylinder(
            height="thickness + 2",
            diameter="hole_d",
            base=[f"cx + mid_bc_r * cos({ang})", f"cy + mid_bc_r * sin({ang})", "z0 - 1"],
            operation="cut",
            targets=["base_connector"],
            name=f"mid_hole_{idx + 1}",
        )

    # 5. Inner 4 M3 holes (R=11.3 at inner_angle_deg + 0/90/180/270)
    for idx, base_ang in enumerate((0, 90, 180, 270)):
        pb.cylinder(
            height="thickness + 2",
            diameter="hole_d",
            base=[
                f"cx + inner_bc_r * cos(inner_angle_deg + {base_ang})",
                f"cy + inner_bc_r * sin(inner_angle_deg + {base_ang})",
                "z0 - 1",
            ],
            operation="cut",
            targets=["base_connector"],
            name=f"inner_hole_{idx + 1}",
        )

    # 6. Outer 2 male 45-deg alignment pins on top (R=26.25 at 45 and 225 deg)
    # Overlap 0.5 mm into disc with matching 45-deg expansion (r + 0.5 at z_top - 0.5)
    for idx, ang in enumerate((45, 225)):
        pb.cone(
            height="pin_h + 0.5",
            radius="outer_pin_r + 0.5",
            top_radius="outer_pin_r - pin_h",
            base=[
                f"cx + outer_bc_r * cos({ang})",
                f"cy + outer_bc_r * sin({ang})",
                "z0 + thickness - 0.5",
            ],
            axis=[0, 0, 1],
            operation="join",
            targets=["base_connector"],
            name=f"outer_top_pin_{idx + 1}",
        )

    # 7. Inner 2 male 45-deg alignment pins on top (R=15.525 at 25 and 205 deg)
    for idx, off in enumerate((0, 180)):
        pb.cone(
            height="pin_h + 0.5",
            radius="inner_pin_r + 0.5",
            top_radius="inner_pin_r - pin_h",
            base=[
                f"cx + mid_bc_r * cos(pin_angle_deg + {off})",
                f"cy + mid_bc_r * sin(pin_angle_deg + {off})",
                "z0 + thickness - 0.5",
            ],
            axis=[0, 0, 1],
            operation="join",
            targets=["base_connector"],
            name=f"inner_top_pin_{idx + 1}",
        )

    # 8. Inner 2 female 45-deg alignment sockets on bottom (R=15.525 at 25 and 205 deg)
    for idx, off in enumerate((0, 180)):
        pb.cone(
            height="socket_depth + 0.5",
            radius="socket_r + 0.5",
            top_radius="socket_r - socket_depth",
            base=[
                f"cx + mid_bc_r * cos(pin_angle_deg + {off})",
                f"cy + mid_bc_r * sin(pin_angle_deg + {off})",
                "z0 - 0.5",
            ],
            axis=[0, 0, 1],
            operation="cut",
            targets=["base_connector"],
            name=f"bottom_socket_{idx + 1}",
        )

    pb.print_face("base_connector", [-28.151, 20.0, 5.0])
    pb.appearance(["base_connector"], "#3553a4")
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build_part,
        OUT_SC,
        ref_step=REF_STEP,
        param_tests=[
            {"thickness": "6.0"},
            {"bore_d": "16.0"},
        ],
    )
