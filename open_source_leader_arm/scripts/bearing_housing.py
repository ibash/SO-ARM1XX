#!/usr/bin/env python3
"""Parametric SolidCraft recreation of open-source-leader-arm `bearing_housing`."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from sc_helpers import PartBuilder, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/open-source-leader-arm/cad_files/step/bearing_housing.step")
OUT_SC = ROOT / "open_source_leader_arm" / "parts" / "bearing_housing.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("bearing_housing")

    # Coordinate frame matching reference STEP
    pb.param("z0", 0.0, "mm")

    # Main cylinder & 608 bearing pocket
    pb.param("od", 40.0, "mm")
    pb.param("height", 12.8, "mm")
    pb.param("bore_d", 12.0, "mm")
    pb.param("bearing_od", 22.1, "mm")
    pb.param("floor_t", 3.0, "mm")
    pb.param("bearing_h", 7.1, "mm")
    pb.param("retainer_slot_w", 12.0, "mm")

    # Mounting holes & conical alignment pins
    pb.param("bolt_circle_r", 15.525, "mm")
    pb.param("mount_hole_d", 3.0, "mm")
    pb.param("mount_hole_depth", 5.0, "mm")
    pb.param("pin_angle_deg", -20.0, "deg")
    pb.param("pin_r", 1.5, "mm")
    pb.param("pin_h", 0.7, "mm")

    # 1. Main cylindrical housing
    pb.cylinder(
        height="height",
        diameter="od",
        base=[0, 0, "z0"],
        operation="new",
        name="housing_body",
        body_name="bearing_housing",
    )

    # 2. Central shaft clearance through-bore
    pb.cylinder(
        height="height + 2",
        diameter="bore_d",
        base=[0, 0, "z0 - 1"],
        operation="cut",
        targets=["bearing_housing"],
        name="center_bore",
    )

    # 3. 608 bearing seat cavity (z = floor_t .. floor_t + bearing_h)
    pb.cylinder(
        height="bearing_h",
        diameter="bearing_od",
        base=[0, 0, "z0 + floor_t"],
        operation="cut",
        targets=["bearing_housing"],
        name="bearing_pocket",
    )

    # 4. Upper double-D bearing retainer cutout (z = floor_t + bearing_h .. height)
    pb.cylinder(
        height="height - floor_t - bearing_h + 1.5",
        diameter="bearing_od",
        base=[0, 0, "z0 + floor_t + bearing_h - 0.5"],
        operation="new",
        name="retainer_cyl",
        body_name="retainer_tmp",
    )
    pb.box(
        length="retainer_slot_w",
        width="bearing_od + 2",
        height="height - floor_t - bearing_h + 1.5",
        center=[0, 0, "z0 + (floor_t + bearing_h + height + 0.5) / 2"],
        operation="new",
        name="retainer_clip",
        body_name="retainer_clip_tmp",
    )
    pb.combine("retainer_tmp", ["retainer_clip_tmp"], operation="intersect", name="retainer_double_d")
    pb.combine("bearing_housing", ["retainer_tmp"], operation="cut", name="cut_retainer_slot")

    # 5. Four blind M3 mounting holes from top face
    for idx, ang in enumerate((0, 90, 180, 270)):
        pb.cylinder(
            height="mount_hole_depth + 1",
            diameter="mount_hole_d",
            base=[
                f"bolt_circle_r * cos({ang})",
                f"bolt_circle_r * sin({ang})",
                "z0 + height - mount_hole_depth",
            ],
            operation="cut",
            targets=["bearing_housing"],
            name=f"mount_hole_{idx + 1}",
        )

    # 6. Two male 45-deg conical alignment pins on top face (-20 deg and 160 deg)
    for idx, off in enumerate((0, 180)):
        pb.cone(
            height="pin_h + 0.5",
            radius="pin_r + 0.5",
            top_radius="pin_r - pin_h",
            base=[
                f"bolt_circle_r * cos(pin_angle_deg + {off})",
                f"bolt_circle_r * sin(pin_angle_deg + {off})",
                "z0 + height - 0.5",
            ],
            axis=[0, 0, 1],
            operation="join",
            targets=["bearing_housing"],
            name=f"alignment_pin_{idx + 1}",
        )

    pb.print_face("bearing_housing", [15.0, 0.0, 0.0])
    pb.appearance(["bearing_housing"], "#6e7175")
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build_part,
        OUT_SC,
        ref_step=REF_STEP,
        param_tests=[
            {"bearing_od": "22.3"},
            {"mount_hole_depth": "6.0"},
        ],
    )
