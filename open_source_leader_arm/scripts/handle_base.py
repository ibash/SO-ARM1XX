#!/usr/bin/env python3
"""Parametric SolidCraft model of open-source-leader-arm `handle_base`.

Perpendicular L-bracket handle mount consisting of:
- Horizontal base plate (5 mm thick, Z = -23.2..-18.2 mm) with R = 20 mm rounded
  -X nose centered at (100, 0) extending to X = 130 mm, an open 5 mm wide U-slot
  from the nose to (100, 0) (R = 2.5 mm rounded end), and 4 Ø3 mm mounting holes
  on R = 17.0 mm at -20°/70°/160°/250°.
- Vertical upright flange (5 mm thick, X = 125..130 mm, top semicircle R = 20 mm
  centered at Y = 0, Z = -3.2 mm) with R = 2 mm inner corner fillets relieved by a
  Ø40 mm circular clearance pocket for the mating flange.
- Upright holes: Ø15 mm central bore, 4 Ø3 mm outer holes on R = 15.525 mm
  (bottom hole at Z = -18.725 mm terminates flush at X = 125 mm), plus two 45°
  tapered alignment pins on +X (+0.7 mm) and two 45° recesses on -X (1.0 mm deep).

Coordinate frame matches reference `handle_base.step`:
  BBox X: [80.157, 130.7], Y: [-20.0, 20.0], Z: [-23.2, 16.8].
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sc_helpers import PartBuilder, REPO_ROOT, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/open-source-leader-arm/cad_files/step/handle_base.step")
DEFAULT_OUT = REPO_ROOT / "open_source_leader_arm" / "parts" / "handle_base.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("handle_base")

    # Coordinate frame anchor (matches reference STEP)
    cx_base = 100.0
    x_wall_in = 125.0
    x_wall_out = 130.0
    z_bot = -23.2
    z_top = -18.2
    z_hub = -3.2

    # Core parameters
    pb.param("cx_base", cx_base, "mm")
    pb.param("x_wall_in", x_wall_in, "mm")
    pb.param("wall_t", 5.0, "mm")
    pb.param("z_bot", z_bot, "mm")
    pb.param("z_hub", z_hub, "mm")
    pb.param("flange_r", 20.0, "mm")
    pb.param("slot_w", 5.0, "mm")
    pb.param("fillet_r", 2.0, "mm")
    pb.param("bearing_bore_d", 15.0, "mm")
    pb.param("mount_hole_d", 3.0, "mm")
    pb.param("pin_h", 0.7, "mm")
    pb.param("pin_r_base", 1.5, "mm")
    pb.param("pin_r_top", 0.8, "mm")
    pb.param("recess_depth", 1.0, "mm")
    pb.param("recess_r_open", 1.65, "mm")
    pb.param("recess_r_bottom", 0.65, "mm")

    # 1. Horizontal base plate: semicircle R=20 at (100, 0) + rect to X = 130, Z = -23.2..-18.2
    pb.sketch("XY", offset="z_bot", name="BasePlateSketch")
    pb.cmd("sketch.line", {
        "points": [
            [cx_base, -20.0],
            [x_wall_out, -20.0],
            [x_wall_out, 20.0],
            [cx_base, 20.0],
        ],
        "closed": False,
    })
    pb.cmd("sketch.arc.center_point", {
        "center": [cx_base, 0.0],
        "start": [cx_base, 20.0],
        "end": [cx_base, -20.0],
    })
    pb.finish_sketch()

    pb.extrude(
        "wall_t",
        operation="new",
        direction="positive",
        sketch="BasePlateSketch",
        name="BasePlate",
        body_name="handle_base",
    )

    # 2. Vertical upright flange: X = 125..130, Y = -20..20, Z = -18.2..-3.2 + top semicircle R=20
    # YZ plane: sketch x = +Y, sketch y = +Z, normal = +X
    pb.sketch("YZ", offset="x_wall_in", name="UprightFlangeSketch")
    pb.cmd("sketch.line", {
        "points": [
            [-20.0, z_top],
            [20.0, z_top],
            [20.0, z_hub],
        ],
        "closed": False,
    })
    pb.cmd("sketch.arc.center_point", {
        "center": [0.0, z_hub],
        "start": [20.0, z_hub],
        "end": [-20.0, z_hub],
    })
    pb.cmd("sketch.line", {
        "points": [[-20.0, z_hub], [-20.0, z_top]],
        "closed": False,
    })
    pb.finish_sketch()

    pb.extrude(
        "wall_t",
        operation="join",
        direction="positive",
        sketch="UprightFlangeSketch",
        name="UprightFlange",
    )

    # 3. Inner corner R = 2.0 mm fillet along (X = 125, Z = -18.2)
    pb.fillet(
        edges=[[x_wall_in, 0.0, z_top]],
        radius="fillet_r",
        body="handle_base",
        name="InnerCornerFillet",
    )

    # 4. Circular clearance relief cut for mating Ø40 mm flange on -X face of upright
    # Cuts away only the central portion of the R=2 fillet inside R=20 around (Y=0, Z=-3.2),
    # bounded below by Z = -18.2 so the base plate top face stays flush.
    y_rel = math.sqrt(20.0 * 20.0 - (z_hub - z_top) ** 2)  # sqrt(400 - 225) = 13.228757
    pb.sketch("YZ", offset="x_wall_in", name="FilletReliefSketch")
    pb.cmd("sketch.line", {"points": [[-y_rel, z_top], [y_rel, z_top]], "closed": False})
    pb.cmd("sketch.arc.center_point", {
        "center": [0.0, z_hub],
        "start": [y_rel, z_top],
        "end": [-y_rel, z_top],
    })
    pb.finish_sketch()

    pb.extrude(
        "fillet_r + 1",
        operation="cut",
        direction="negative",
        sketch="FilletReliefSketch",
        name="FilletReliefCut",
    )

    # 5. Open U-slot in horizontal base plate (Y = -2.5..+2.5, X <= 100 + semicircle R=2.5 at (100, 0))
    pb.sketch("XY", offset="z_bot - 0.5", name="BaseSlotSketch")
    pb.cmd("sketch.line", {
        "points": [
            [cx_base, -2.5],
            [cx_base - 25.0, -2.5],
            [cx_base - 25.0, 2.5],
            [cx_base, 2.5],
        ],
        "closed": False,
    })
    pb.cmd("sketch.arc.center_point", {
        "center": [cx_base, 0.0],
        "start": [cx_base, 2.5],
        "end": [cx_base, -2.5],
        "clockwise": True,
    })
    pb.finish_sketch()

    pb.extrude(
        "wall_t + 1",
        operation="cut",
        direction="positive",
        sketch="BaseSlotSketch",
        name="BaseSlotCut",
    )

    # 6. Four Ø3.0 mm mounting holes in horizontal base plate on R = 17.0 mm at -20°, 70°, 160°, 250°
    for idx, deg in enumerate([-20.0, 70.0, 160.0, 250.0], 1):
        rad = math.radians(deg)
        hx = cx_base + 17.0 * math.cos(rad)
        hy = 17.0 * math.sin(rad)
        pb.cylinder(
            "wall_t + 1",
            diameter="mount_hole_d",
            base=[hx, hy, "z_bot - 0.5"],
            axis=[0, 0, 1],
            operation="cut",
            name=f"BaseHole{idx}",
        )

    # 7. Upright central Ø15 mm bearing bore
    pb.cylinder(
        "wall_t + 2",
        diameter="bearing_bore_d",
        base=["x_wall_in - 1", 0, "z_hub"],
        axis=[1, 0, 0],
        operation="cut",
        name="UprightBearingBore",
    )

    # 8. Upright 4 outer Ø3.0 mm holes at R = 15.525 mm (0°/90°/180°/270°)
    # Note: bottom hole (0, -15.525 -> Z = -18.725) extends from X = 130.5 down to X = 125.0
    # so it stops flush at the inside face of the upright without gouging the base plate.
    for tag, oy, oz in [
        ("Top", 0.0, 15.525),
        ("Bot", 0.0, -15.525),
        ("PosY", 15.525, 0.0),
        ("NegY", -15.525, 0.0),
    ]:
        pb.cylinder(
            "wall_t + 0.5",
            diameter="mount_hole_d",
            base=["x_wall_in + wall_t + 0.5", oy, f"z_hub + ({oz})"],
            axis=[-1, 0, 0],
            operation="cut",
            name=f"UprightHole{tag}",
        )

    # 9. Tapered alignment pins on +X face (X = 130..130.7) and recesses on -X face (X = 125..126)
    # Located at R = 15.525 mm: (-14.588728, z_hub + 5.309863) and (+14.588728, z_hub - 5.309863)
    ang = math.radians(20.0)
    py = 15.525 * math.cos(ang)  # 14.5887279377
    pz = 15.525 * math.sin(ang)  # 5.3098627251
    for idx, (dy_p, dz_p) in enumerate([(-py, pz), (py, -pz)], 1):
        pb.cone(
            "pin_h",
            radius="pin_r_base",
            top_radius="pin_r_top",
            base=["x_wall_in + wall_t", dy_p, f"z_hub + ({dz_p})"],
            axis=[1, 0, 0],
            operation="join",
            name=f"AlignPin{idx}",
        )
        pb.cone(
            "recess_depth",
            radius="recess_r_open",
            top_radius="recess_r_bottom",
            base=["x_wall_in", dy_p, f"z_hub + ({dz_p})"],
            axis=[1, 0, 0],
            operation="cut",
            name=f"AlignRecess{idx}",
        )

    pb.print_face("handle_base", [110.0, 0.0, z_bot])
    pb.appearance(
        ["handle_base"],
        "#b6c9d9",
        pbr={"metallic": 0.0, "roughness": 0.45, "dielectric_ior": 1.5},
    )
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build_part,
        DEFAULT_OUT,
        ref_step=REF_STEP,
        param_tests=[
            {"bearing_bore_d": "16.0 mm", "mount_hole_d": "3.2 mm"},
            {"fillet_r": "1.5 mm", "pin_h": "0.9 mm"},
        ],
    )
