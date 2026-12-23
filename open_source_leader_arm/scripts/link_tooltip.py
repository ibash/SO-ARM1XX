#!/usr/bin/env python3
"""Parametric SolidCraft model of open-source-leader-arm `link_tooltip`.

Tooltip link plate (5 mm thick, Z = 5..10 mm) connecting:
- Main hub disc (Ø40 mm at (-28.150651, 0)) with raised Ø10 mm boss (+3 mm to Z = 13 mm)
  and through double-D shaft bore (Ø8.3 mm, 6.3 mm flats).
- Offset tooltip ring (OD Ø30 mm, ID Ø20 mm at (-58.150651, -40)).
- L-shaped 10 mm wide connecting arm with R = 5 mm inner and outer bend fillets.

Coordinate frame matches reference `link_tooltip.step`:
  BBox X: [-73.151, -8.151], Y: [-55.0, 20.0], Z: [5.0, 13.0].
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sc_helpers import PartBuilder, REPO_ROOT, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/open-source-leader-arm/cad_files/step/link_tooltip.step")
DEFAULT_OUT = REPO_ROOT / "open_source_leader_arm" / "parts" / "link_tooltip.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("link_tooltip")

    # Coordinate frame anchor (matches reference STEP)
    hub_x = -28.1506508588791
    hub_y = 0.0
    ring_x = hub_x - 30.0  # -58.1506508588791
    ring_y = -40.0
    arm_x = -28.0970617912930  # midpoint of [-33.097044, -23.097080]
    z0 = 5.0

    # Core parameters
    pb.param("hub_x", hub_x, "mm")
    pb.param("hub_y", hub_y, "mm")
    pb.param("ring_x", ring_x, "mm")
    pb.param("ring_y", ring_y, "mm")
    pb.param("z0", z0, "mm")
    pb.param("plate_t", 5.0, "mm")
    pb.param("hub_d", 40.0, "mm")
    pb.param("boss_d", 10.0, "mm")
    pb.param("boss_h", 3.0, "mm")
    pb.param("ring_od", 30.0, "mm")
    pb.param("ring_id", 20.0, "mm")
    pb.param("arm_w", 10.0, "mm")
    pb.param("bend_r", 5.0, "mm")

    # 1. Main hub disc (Z: 5..10)
    pb.cylinder(
        "plate_t",
        diameter="hub_d",
        base=["hub_x", "hub_y", "z0"],
        axis=[0, 0, 1],
        operation="new",
        name="MainHubDisc",
        body_name="link_tooltip",
    )

    # 2. Tooltip outer ring cylinder (Z: 5..10, joined)
    pb.cylinder(
        "plate_t",
        diameter="ring_od",
        base=["ring_x", "ring_y", "z0"],
        axis=[0, 0, 1],
        operation="join",
        name="TooltipRingOuter",
    )

    # 3. L-shaped connecting arm with R=5 inner and outer corner fillets (Z: 5..10)
    # Arm vertical leg: X in [arm_x - 5, arm_x + 5], extending well into hub disc (Y = -10)
    # Arm horizontal leg: Y in [-45, -35], extending well into tooltip ring (X = -50)
    x_l = arm_x - 5.0   # -33.097062
    x_r = arm_x + 5.0   # -23.097062
    y_bot = -45.0
    y_top = -35.0
    r_b = 5.0

    pb.sketch("XY", offset="z0", name="LArmSketch")
    pb.cmd("sketch.line", {
        "points": [
            [x_r, -10.0],
            [x_r, y_bot + r_b],
        ],
        "closed": False,
    })
    # Outer corner arc: center (x_r - r_b, y_bot + r_b), CW from (x_r, y_bot + r_b) to (x_r - r_b, y_bot)
    pb.cmd("sketch.arc.center_point", {
        "center": [x_r - r_b, y_bot + r_b],
        "start": [x_r, y_bot + r_b],
        "end": [x_r - r_b, y_bot],
        "clockwise": True,
    })
    pb.cmd("sketch.line", {
        "points": [
            [x_r - r_b, y_bot],
            [ring_x + 10.0, y_bot],
            [ring_x + 10.0, y_top],
            [x_l - r_b, y_top],
        ],
        "closed": False,
    })
    # Inner corner arc: center (x_l - r_b, y_top + r_b), CCW from (x_l - r_b, y_top) to (x_l, y_top + r_b)
    pb.cmd("sketch.arc.center_point", {
        "center": [x_l - r_b, y_top + r_b],
        "start": [x_l - r_b, y_top],
        "end": [x_l, y_top + r_b],
    })
    pb.cmd("sketch.line", {
        "points": [
            [x_l, y_top + r_b],
            [x_l, -10.0],
            [x_r, -10.0],
        ],
        "closed": False,
    })
    pb.finish_sketch()

    pb.extrude(
        "plate_t",
        operation="join",
        direction="positive",
        sketch="LArmSketch",
        name="LArmJoin",
    )

    # 4. Central hub boss (Z: 5..13, joined)
    pb.cylinder(
        "plate_t + boss_h",
        diameter="boss_d",
        base=["hub_x", "hub_y", "z0"],
        axis=[0, 0, 1],
        operation="join",
        name="HubBoss",
    )

    # 5. Tooltip ring inner Ø20 mm bore (Z: 5..10)
    pb.cylinder(
        "plate_t + 1",
        diameter="ring_id",
        base=["ring_x", "ring_y", "z0 - 0.5"],
        axis=[0, 0, 1],
        operation="cut",
        name="TooltipRingBore",
    )

    # 6. Double-D shaft bore at main hub (Ø8.3 mm, flats at X = hub_x ± 3.15 mm)
    r_bore = 4.15
    dx = 3.15
    dy = math.sqrt(r_bore * r_bore - dx * dx)

    pb.sketch("XY", offset="z0", name="DoubleDBoreSketch")
    pb.cmd("sketch.line", {"points": [[hub_x + dx, hub_y - dy], [hub_x + dx, hub_y + dy]], "closed": False})
    pb.cmd("sketch.arc.center_point", {"center": [hub_x, hub_y], "start": [hub_x + dx, hub_y + dy], "end": [hub_x - dx, hub_y + dy]})
    pb.cmd("sketch.line", {"points": [[hub_x - dx, hub_y + dy], [hub_x - dx, hub_y - dy]], "closed": False})
    pb.cmd("sketch.arc.center_point", {"center": [hub_x, hub_y], "start": [hub_x - dx, hub_y - dy], "end": [hub_x + dx, hub_y - dy]})
    pb.finish_sketch()

    pb.extrude(
        "plate_t + boss_h + 1",
        operation="cut",
        direction="positive",
        sketch="DoubleDBoreSketch",
        start_offset=-0.5,
        name="DoubleDBoreCut",
    )

    pb.print_face("link_tooltip", [hub_x, 12.0, z0])
    pb.appearance(
        ["link_tooltip"],
        "#d8dce0",
        pbr={"metallic": 0.0, "roughness": 0.45, "dielectric_ior": 1.5},
    )
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build_part,
        DEFAULT_OUT,
        ref_step=REF_STEP,
        param_tests=[
            {"plate_t": "6.0 mm", "boss_h": "4.0 mm"},
            {"ring_id": "18.0 mm", "hub_d": "42.0 mm"},
        ],
    )
