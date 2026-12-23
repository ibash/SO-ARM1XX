#!/usr/bin/env python3
"""Parametric SolidCraft recreation of open-source-leader-arm `encoder_housing`."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from sc_helpers import PartBuilder, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/open-source-leader-arm/cad_files/step/encoder_housing.step")
OUT_SC = ROOT / "open_source_leader_arm" / "parts" / "encoder_housing.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("encoder_housing")

    # Coordinate frame matching reference STEP
    pb.param("cx", 0.0, "mm")
    pb.param("cy", 100.0, "mm")
    pb.param("z0", 1.8, "mm")

    # Main cylinder & AS5600 encoder pocket
    pb.param("od", 40.0, "mm")
    pb.param("height", 13.0, "mm")
    pb.param("pocket_w", 23.2, "mm")
    pb.param("floor_t", 3.0, "mm")
    pb.param("cross_slot_w", 10.0, "mm")
    pb.param("cross_fillet_r", 1.0, "mm")

    # Hole circles & alignment sockets
    pb.param("clearance_bc_r", 15.525, "mm")
    pb.param("clearance_hole_d", 5.6, "mm")
    pb.param("cap_bc_r", 17.0, "mm")
    pb.param("cap_angle_deg", 20.0, "deg")
    pb.param("cap_hole_d", 3.0, "mm")
    pb.param("cap_hole_depth", 8.0, "mm")
    pb.param("pcb_bc_r", 11.3, "mm")
    pb.param("pcb_hole_d", 3.0, "mm")
    pb.param("socket_angle_deg", -20.0, "deg")
    pb.param("socket_r", 1.65, "mm")
    pb.param("socket_depth", 1.0, "mm")

    # 1. Main cylindrical housing
    pb.cylinder(
        height="height",
        diameter="od",
        base=["cx", "cy", "z0"],
        operation="new",
        name="housing_body",
        body_name="encoder_housing",
    )

    # 2. Central square encoder PCB pocket above the floor
    pb.box(
        length="pocket_w",
        width="pocket_w",
        height="height - floor_t + 1",
        corner=["cx - pocket_w / 2", "cy - pocket_w / 2", "z0 + floor_t"],
        operation="cut",
        targets=["encoder_housing"],
        name="encoder_pocket",
    )

    # 3. Cross-shaped through cutout in the floor (two perpendicular slots)
    pb.box(
        length="cross_slot_w",
        width="pocket_w",
        height="floor_t + 2",
        corner=["cx - cross_slot_w / 2", "cy - pocket_w / 2", "z0 - 1"],
        operation="cut",
        targets=["encoder_housing"],
        name="cross_slot_y",
    )
    pb.box(
        length="pocket_w",
        width="cross_slot_w",
        height="floor_t + 2",
        corner=["cx - pocket_w / 2", "cy - cross_slot_w / 2", "z0 - 1"],
        operation="cut",
        targets=["encoder_housing"],
        name="cross_slot_x",
    )

    # 4. Fillet all 12 vertical corners of the floor cross cutout (R=1.0 mm)
    # 4 inner corners of corner pads + 8 transitions to the square pocket walls
    z_mid = 3.3
    cross_edges = [
        [5.0, 105.0, z_mid],
        [-5.0, 105.0, z_mid],
        [-5.0, 95.0, z_mid],
        [5.0, 95.0, z_mid],
        [5.0, 111.6, z_mid],
        [-5.0, 111.6, z_mid],
        [5.0, 88.4, z_mid],
        [-5.0, 88.4, z_mid],
        [11.6, 105.0, z_mid],
        [11.6, 95.0, z_mid],
        [-11.6, 105.0, z_mid],
        [-11.6, 95.0, z_mid],
    ]
    pb.fillet(cross_edges, "cross_fillet_r", body="encoder_housing", name="cross_corner_fillets")

    # 5. Four Ø5.6 mm through clearance holes (bolt circle R=15.525 at 0, 90, 180, 270 deg)
    for idx, ang in enumerate((0, 90, 180, 270)):
        pb.cylinder(
            height="height + 2",
            diameter="clearance_hole_d",
            base=[
                f"cx + clearance_bc_r * cos({ang})",
                f"cy + clearance_bc_r * sin({ang})",
                "z0 - 1",
            ],
            operation="cut",
            targets=["encoder_housing"],
            name=f"clearance_hole_{idx + 1}",
        )

    # 6. Four blind M3 encoder-cap holes (R=17.0 at 20, 110, 200, 290 deg, depth 8.0)
    for idx, off in enumerate((0, 90, 180, 270)):
        pb.cylinder(
            height="cap_hole_depth + 1",
            diameter="cap_hole_d",
            base=[
                f"cx + cap_bc_r * cos(cap_angle_deg + {off})",
                f"cy + cap_bc_r * sin(cap_angle_deg + {off})",
                "z0 + height - cap_hole_depth",
            ],
            operation="cut",
            targets=["encoder_housing"],
            name=f"cap_hole_{idx + 1}",
        )

    # 7. Four M3 PCB mounting through-holes in corner pads (R=11.3 at 45, 135, 225, 315 deg)
    for idx, ang in enumerate((45, 135, 225, 315)):
        pb.cylinder(
            height="floor_t + 2",
            diameter="pcb_hole_d",
            base=[
                f"cx + pcb_bc_r * cos({ang})",
                f"cy + pcb_bc_r * sin({ang})",
                "z0 - 1",
            ],
            operation="cut",
            targets=["encoder_housing"],
            name=f"pcb_hole_{idx + 1}",
        )

    # 8. Two female 45-deg conical alignment sockets on bottom face (-20 deg and 160 deg)
    for idx, off in enumerate((0, 180)):
        pb.cone(
            height="socket_depth + 0.5",
            radius="socket_r + 0.5",
            top_radius="socket_r - socket_depth",
            base=[
                f"cx + clearance_bc_r * cos(socket_angle_deg + {off})",
                f"cy + clearance_bc_r * sin(socket_angle_deg + {off})",
                "z0 - 0.5",
            ],
            axis=[0, 0, 1],
            operation="cut",
            targets=["encoder_housing"],
            name=f"bottom_socket_{idx + 1}",
        )

    pb.print_face("encoder_housing", [10.0, 115.0, 1.8])
    pb.appearance(["encoder_housing"], "#3553a4")
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build_part,
        OUT_SC,
        ref_step=REF_STEP,
        param_tests=[
            {"height": "14.0"},
            {"clearance_hole_d": "5.8"},
        ],
    )
