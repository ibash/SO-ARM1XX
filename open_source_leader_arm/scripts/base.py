#!/usr/bin/env python3
"""Parametric SolidCraft recreation of open-source-leader-arm `base`."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from sc_helpers import PartBuilder, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/open-source-leader-arm/cad_files/step/base.step")
OUT_SC = ROOT / "open_source_leader_arm" / "parts" / "base.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("base")

    # Main rectangular base plate (X: -80..80, Y: -50..50, Z: -10..10)
    pb.param("plate_l", 160.0, "mm")
    pb.param("plate_w", 100.0, "mm")
    pb.param("plate_h", 20.0, "mm")
    pb.param("plate_z0", -10.0, "mm")
    pb.param("plate_corner_r", 5.0, "mm")

    # Electronics bay pocket on +X side (X: 0..75, Y: -47..47, Z: -5..10)
    pb.param("bay_x0", 0.0, "mm")
    pb.param("bay_l", 75.0, "mm")
    pb.param("bay_w", 94.0, "mm")
    pb.param("bay_depth", 15.0, "mm")
    pb.param("bay_corner_r", 1.0, "mm")

    # Four PCB standoffs inside bay & three cover lid holes
    pb.param("standoff_od", 6.0, "mm")
    pb.param("standoff_hole_d", 3.0, "mm")
    pb.param("lid_hole_d", 3.0, "mm")
    pb.param("lid_hole_depth", 10.0, "mm")

    # Cylindrical arm mounting tower on -X side (center -40, 10)
    pb.param("tower_cx", -40.0, "mm")
    pb.param("tower_cy", 10.0, "mm")
    pb.param("tower_od", 60.0, "mm")
    pb.param("tower_h", 53.6, "mm")
    pb.param("tower_base_fillet_r", 5.0, "mm")
    pb.param("tower_id", 45.0, "mm")
    pb.param("tower_bore_depth", 50.0, "mm")
    pb.param("tower_bore_fillet_r", 3.0, "mm")

    # Wire pass-through slot on +X wall of tower
    pb.param("wire_slot_w", 10.0, "mm")
    pb.param("wire_slot_depth", 25.0, "mm")

    # Tower top mounting holes & conical alignment sockets
    pb.param("tower_bc_r", 26.25, "mm")
    pb.param("tower_hole_d", 3.0, "mm")
    pb.param("tower_hole_depth", 10.0, "mm")
    pb.param("socket_r", 1.65, "mm")
    pb.param("socket_depth", 1.0, "mm")

    # 1. Base plate with R=5 vertical corner fillets
    pb.box(
        length="plate_l",
        width="plate_w",
        height="plate_h",
        corner=["-plate_l / 2", "-plate_w / 2", "plate_z0"],
        operation="new",
        name="base_plate",
        body_name="base",
    )
    pb.fillet(
        [[-80.0, -50.0, 0.0], [80.0, -50.0, 0.0], [80.0, 50.0, 0.0], [-80.0, 50.0, 0.0]],
        "plate_corner_r",
        body="base",
        name="plate_corner_fillets",
    )

    # 2. Electronics bay pocket with R=1 inner vertical corner fillets
    pb.box(
        length="bay_l",
        width="bay_w",
        height="bay_depth + 1",
        corner=["bay_x0", "-bay_w / 2", "plate_z0 + plate_h - bay_depth"],
        operation="cut",
        targets=["base"],
        name="electronics_bay",
    )
    pb.fillet(
        [[0.0, -47.0, 2.5], [75.0, -47.0, 2.5], [75.0, 47.0, 2.5], [0.0, 47.0, 2.5]],
        "bay_corner_r",
        body="base",
        name="bay_corner_fillets",
    )

    # 3. Four PCB standoffs inside bay + blind M3 holes
    standoff_xy = [
        (4.75, -41.4),
        (4.75, 41.4),
        (69.25, -41.4),
        (69.25, 41.4),
    ]
    for idx, (sx, sy) in enumerate(standoff_xy):
        pb.cylinder(
            height="bay_depth + 0.5",
            diameter="standoff_od",
            base=[sx, sy, "plate_z0 + plate_h - bay_depth - 0.5"],
            operation="join",
            targets=["base"],
            name=f"pcb_standoff_{idx + 1}",
        )
        pb.cylinder(
            height="bay_depth + 1",
            diameter="standoff_hole_d",
            base=[sx, sy, "plate_z0 + plate_h - bay_depth"],
            operation="cut",
            targets=["base"],
            name=f"pcb_standoff_hole_{idx + 1}",
        )

    # 4. Three cover-lid blind M3 holes on plate top (z=10 down to z=0)
    for idx, (lx, ly) in enumerate([(-5.0, -40.0), (-5.0, 40.0), (77.0, 0.0)]):
        pb.cylinder(
            height="lid_hole_depth + 1",
            diameter="lid_hole_d",
            base=[lx, ly, "plate_z0 + plate_h - lid_hole_depth"],
            operation="cut",
            targets=["base"],
            name=f"lid_hole_{idx + 1}",
        )

    # 5. Cylindrical arm mounting tower + R=5 base fillet
    pb.cylinder(
        height="tower_h + 1",
        diameter="tower_od",
        base=["tower_cx", "tower_cy", "plate_z0 + plate_h - 1"],
        operation="join",
        targets=["base"],
        name="arm_tower",
    )
    pb.fillet(
        [[-40.0, 40.0, 10.0]],
        "tower_base_fillet_r",
        body="base",
        name="tower_base_fillet",
    )

    # 6. Hollow tower bore + R=3 inner bottom fillet
    pb.cylinder(
        height="tower_bore_depth + 1",
        diameter="tower_id",
        base=["tower_cx", "tower_cy", "plate_z0 + plate_h + tower_h - tower_bore_depth"],
        operation="cut",
        targets=["base"],
        name="tower_bore",
    )
    pb.fillet(
        [[-40.0, 32.5, 13.6]],
        "tower_bore_fillet_r",
        body="base",
        name="tower_bore_fillet",
    )

    # 7. Wire pass-through slot on +X side of tower wall (z = 38.6..63.6, y = 5..15)
    pb.box(
        length="tower_od / 2 - tower_id / 2 + 6",
        width="wire_slot_w",
        height="wire_slot_depth + 1",
        corner=[
            "tower_cx + tower_id / 2 - 3",
            "tower_cy - wire_slot_w / 2",
            "plate_z0 + plate_h + tower_h - wire_slot_depth",
        ],
        operation="cut",
        targets=["base"],
        name="tower_wire_slot",
    )

    # 8. Four blind M3 mounting holes on top of tower (R=26.25 at 45, 135, 225, 315 deg)
    for idx, ang in enumerate((45, 135, 225, 315)):
        pb.cylinder(
            height="tower_hole_depth + 1",
            diameter="tower_hole_d",
            base=[
                f"tower_cx + tower_bc_r * cos({ang})",
                f"tower_cy + tower_bc_r * sin({ang})",
                "plate_z0 + plate_h + tower_h - tower_hole_depth",
            ],
            operation="cut",
            targets=["base"],
            name=f"tower_mount_hole_{idx + 1}",
        )

    # 9. Two female 45-deg conical alignment sockets on top of tower (-40, 10 +/- 26.25)
    for idx, sign in enumerate(("-1", "1")):
        pb.cone(
            height="socket_depth + 0.5",
            radius="socket_r + 0.5",
            top_radius="socket_r - socket_depth",
            base=[
                "tower_cx",
                f"tower_cy + ({sign}) * tower_bc_r",
                "plate_z0 + plate_h + tower_h + 0.5",
            ],
            axis=[0, 0, -1],
            operation="cut",
            targets=["base"],
            name=f"tower_alignment_socket_{idx + 1}",
        )

    pb.print_face("base", [0.0, 0.0, -10.0])
    pb.appearance(["base"], "#8c8f94")
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build_part,
        OUT_SC,
        ref_step=REF_STEP,
        param_tests=[
            {"tower_h": "58.0"},
            {"wire_slot_w": "12.0"},
        ],
    )
