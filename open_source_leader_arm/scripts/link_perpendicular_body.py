#!/usr/bin/env python3
"""Parametric SolidCraft model of open-source-leader-arm `link_perpendicular_body`.

Perpendicular L-bracket link consisting of:
- Circular base disc (Ø40 mm, 3 mm thick, Z = 2..5 mm) with double-D central bore
  (Ø8.3 mm, 6.3 mm flats) and two Ø3 mm mounting holes at Y = ±15 mm.
- Vertical upright flange (5 mm thick, X = -8.5..-3.5 mm, circular top R = 20 mm
  centered at Y = 0, Z = 30 mm) with R = 2 mm base fillets, central Ø15 mm bearing
  bore, 4 inner Ø3 mm holes (R = 11.3 mm at 45°), 4 outer Ø3 mm holes (R = 15.525 mm
  at 0°/90°/180°/270°), two 45° tapered alignment pins on -X (+0.7 mm), and two 45°
  tapered alignment recesses on +X (depth 1.0 mm).

Coordinate frame matches reference `link_perpendicular_body.step`:
  BBox X: [-20, 20], Y: [-20, 20], Z: [2, 50].
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sc_helpers import PartBuilder, REPO_ROOT, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/open-source-leader-arm/cad_files/step/link_perpendicular_body.step")
DEFAULT_OUT = REPO_ROOT / "open_source_leader_arm" / "parts" / "link_perpendicular_body.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("link_perpendicular_body")

    # Core parameters
    pb.param("z0", 2.0, "mm")
    pb.param("base_d", 40.0, "mm")
    pb.param("base_t", 3.0, "mm")
    pb.param("upright_x0", -8.5, "mm")
    pb.param("upright_t", 5.0, "mm")
    pb.param("upright_center_z", 30.0, "mm")
    pb.param("upright_r", 20.0, "mm")
    pb.param("fillet_r", 2.0, "mm")
    pb.param("bearing_bore_d", 15.0, "mm")
    pb.param("mount_hole_d", 3.0, "mm")
    pb.param("inner_bcd_r", 11.3, "mm")
    pb.param("outer_bcd_r", 15.525, "mm")
    pb.param("base_mount_offset", 15.0, "mm")
    pb.param("pin_h", 0.7, "mm")
    pb.param("pin_r_base", 1.5, "mm")
    pb.param("pin_r_top", 0.8, "mm")
    pb.param("recess_depth", 1.0, "mm")
    pb.param("recess_r_open", 1.65, "mm")
    pb.param("recess_r_bottom", 0.65, "mm")

    # 1. Base disc (temporarily oversized by +4 mm in radius so the R=2 base fillets
    #    do not collide with the R=20 outer boundary; trimmed back to base_d after filleting)
    pb.cylinder(
        "base_t",
        diameter="base_d + 8",
        base=[0, 0, "z0"],
        axis=[0, 0, 1],
        operation="new",
        name="BaseDiscBlank",
        body_name="link_perpendicular_body",
    )

    # 2. Upright flange extruded from YZ plane at X = -8.5 in +X by 5.0 mm
    # YZ plane has sketch x = +Y, sketch y = +Z, normal = +X.
    # Chord half-width of base disc (R=20) at X = -8.5 is sqrt(20^2 - 8.5^2) = 18.103867.
    # Note: the reference STEP's +Y neck wall tilts slightly from (18.103867, 5.0)
    # to (18.473580, 22.336655) on the R=20 circle; we match it faithfully.
    y_chord = math.sqrt(20.0 * 20.0 - 8.5 * 8.5)  # 18.10386699023169
    z_left_top = 30.0 - 8.5  # 21.5
    y_right_top = 18.473580
    z_right_top = 30.0 - math.sqrt(20.0 * 20.0 - y_right_top * y_right_top)  # 22.336655

    pb.sketch("YZ", offset="upright_x0", name="UprightSketch")
    pb.cmd("sketch.line", {
        "points": [
            [-y_chord, 5.0],
            [y_chord, 5.0],
            [y_right_top, z_right_top],
        ],
        "closed": False,
    })
    pb.cmd("sketch.arc.center_point", {
        "center": [0.0, 30.0],
        "start": [y_right_top, z_right_top],
        "end": [-y_chord, z_left_top],
    })
    pb.cmd("sketch.line", {
        "points": [[-y_chord, z_left_top], [-y_chord, 5.0]],
        "closed": False,
    })
    pb.finish_sketch()

    pb.extrude(
        "upright_t",
        operation="join",
        direction="positive",
        sketch="UprightSketch",
        name="UprightFlange",
    )

    # 3. R = 2.0 mm fillets at base junction (-X back edge and ±Y side edges)
    pb.fillet(
        edges=[
            [-8.5, 0.0, 5.0],
            [-6.0, -y_chord, 5.0],
            [-6.0, y_chord, 5.0],
        ],
        radius="fillet_r",
        body="link_perpendicular_body",
        name="BaseJunctionFillets",
    )

    # 3b. Trim base disc and fillet wings cleanly back to base_d (R = 20 mm)
    pb.sketch("XY", offset="z0 - 0.5", name="BaseTrimSketch")
    pb.circle([0, 0], diameter="base_d")
    pb.circle([0, 0], diameter="base_d + 16")
    pb.finish_sketch()
    pb.extrude(
        "base_t + fillet_r + 3",
        operation="cut",
        direction="positive",
        sketch="BaseTrimSketch",
        name="BaseOuterTrim",
    )

    # 4. Base disc double-D bore (Z: 2..5)
    r_bore = 4.15
    dx = 3.15
    dy = math.sqrt(r_bore * r_bore - dx * dx)

    pb.sketch("XY", offset="z0", name="DoubleDBoreSketch")
    pb.cmd("sketch.line", {"points": [[dx, -dy], [dx, dy]], "closed": False})
    pb.cmd("sketch.arc.center_point", {"center": [0.0, 0.0], "start": [dx, dy], "end": [-dx, dy]})
    pb.cmd("sketch.line", {"points": [[-dx, dy], [-dx, -dy]], "closed": False})
    pb.cmd("sketch.arc.center_point", {"center": [0.0, 0.0], "start": [-dx, -dy], "end": [dx, -dy]})
    pb.finish_sketch()

    pb.extrude(
        "base_t + 1",
        operation="cut",
        direction="positive",
        sketch="DoubleDBoreSketch",
        start_offset=-0.5,
        name="BaseDoubleDBore",
    )

    # 5. Two Ø3.0 mm base mounting holes at (0, ±15)
    for tag, sgn in [("PosY", "+"), ("NegY", "-")]:
        pb.cylinder(
            "base_t + 1",
            diameter="mount_hole_d",
            base=[0, f"{sgn}base_mount_offset", "z0 - 0.5"],
            axis=[0, 0, 1],
            operation="cut",
            name=f"BaseMountHole{tag}",
        )

    # 6. Upright central bearing bore (Ø15 mm) and 8 mounting holes (Ø3 mm)
    pb.cylinder(
        "upright_t + 2",
        diameter="bearing_bore_d",
        base=["upright_x0 - 1", 0, "upright_center_z"],
        axis=[1, 0, 0],
        operation="cut",
        name="UprightBearingBore",
    )

    # 4 outer Ø3 holes at R = 15.525 mm (0, 90, 180, 270 deg)
    outer_pts = [
        ("Top", 0.0, 15.525),
        ("Bot", 0.0, -15.525),
        ("PosY", 15.525, 0.0),
        ("NegY", -15.525, 0.0),
    ]
    for tag, oy, oz in outer_pts:
        pb.cylinder(
            "upright_t + 2",
            diameter="mount_hole_d",
            base=["upright_x0 - 1", oy, f"upright_center_z + ({oz})"],
            axis=[1, 0, 0],
            operation="cut",
            name=f"OuterHole{tag}",
        )

    # 4 inner Ø3 holes at R = 11.3 mm (45, 135, 225, 315 deg)
    d45 = 11.3 / math.sqrt(2.0)
    for idx, (sy, sz) in enumerate([(1, 1), (1, -1), (-1, 1), (-1, -1)], 1):
        pb.cylinder(
            "upright_t + 2",
            diameter="mount_hole_d",
            base=["upright_x0 - 1", sy * d45, f"upright_center_z + ({sz * d45})"],
            axis=[1, 0, 0],
            operation="cut",
            name=f"InnerHole{idx}",
        )

    # 7. Tapered alignment pins on -X face (X = -8.5 to -9.2) and recesses on +X face (X = -3.5 to -4.5)
    # Located at R = 15.525 mm, angle +20° and -160° from +Y axis
    ang = math.radians(20.0)
    py = 15.525 * math.cos(ang)  # 14.5887279377
    pz = 15.525 * math.sin(ang)  # 5.3098627251

    for idx, (dy_p, dz_p) in enumerate([(py, pz), (-py, -pz)], 1):
        # Protruding 45° pin on -X face (base at upright_x0, axis -X)
        pb.cone(
            "pin_h",
            radius="pin_r_base",
            top_radius="pin_r_top",
            base=["upright_x0", dy_p, f"upright_center_z + ({dz_p})"],
            axis=[-1, 0, 0],
            operation="join",
            name=f"AlignPin{idx}",
        )
        # Recessed 45° socket on +X face (base at upright_x0 + upright_t, axis -X)
        pb.cone(
            "recess_depth",
            radius="recess_r_open",
            top_radius="recess_r_bottom",
            base=["upright_x0 + upright_t", dy_p, f"upright_center_z + ({dz_p})"],
            axis=[-1, 0, 0],
            operation="cut",
            name=f"AlignRecess{idx}",
        )

    pb.print_face("link_perpendicular_body", [10.0, 0.0, 2.0])
    pb.appearance(
        ["link_perpendicular_body"],
        "#e07a16",
        pbr={"metallic": 0.0, "roughness": 0.45, "dielectric_ior": 1.5},
    )
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build_part,
        DEFAULT_OUT,
        ref_step=REF_STEP,
        param_tests=[
            {"base_t": "3.5 mm", "fillet_r": "1.5 mm"},
            {"bearing_bore_d": "16.0 mm", "mount_hole_d": "3.2 mm"},
        ],
    )
