#!/usr/bin/env python3
"""RB9.01.062.040 Gear — m=0.8 z=18 involute drive pinion with STS3215 servo horn flange."""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sc_helpers import PartBuilder, standard_cli_main

OUT_SC = Path(__file__).resolve().parents[1] / "parts" / "drive_gear.sc"


def _involute_gear_points(
    module: float = 0.8,
    teeth: int = 18,
    pressure_angle_deg: float = 20.0,
    backlash: float = 0.06,
    flank_pts: int = 5,
) -> list[list[float]]:
    """Generate a closed 2D polyline for an involute spur gear centered at (0, 0).

    For m=0.8, z=18, alpha=20 deg:
      r_pitch = 7.2 mm, r_add = 8.0 mm, r_root = 6.2 mm, r_base = 6.7658 mm.
    Matches RB9.01.062.040 Gear (STEP vol ~ 1291.6 mm3).
    """
    alpha = math.radians(pressure_angle_deg)
    r_pitch = 0.5 * module * teeth
    r_add = r_pitch + module
    r_root = r_pitch - 1.25 * module
    r_base = r_pitch * math.cos(alpha)

    def inv(a: float) -> float:
        return math.tan(a) - a

    # Half tooth angular thickness at pitch circle (reduced by backlash / 2 on each flank)
    pitch_step = 2.0 * math.pi / teeth
    half_tooth_pitch = (math.pi * module / 2.0 - backlash) / (2.0 * r_pitch)
    half_tooth_base = half_tooth_pitch + inv(alpha)

    # Sample involute from max(r_base, r_root) to r_add
    r_start = max(r_base, r_root)
    flank_r = [r_start + (r_add - r_start) * i / (flank_pts - 1) for i in range(flank_pts)]
    flank_angles = []
    for r in flank_r:
        a = math.acos(min(1.0, r_base / r))
        # Angle from tooth centerline to flank at radius r
        flank_angles.append(half_tooth_base - inv(a))

    # Root transition angle (slightly wider than base flank for clean radial root)
    root_half_ang = half_tooth_base + 0.012  # ~0.7 deg root relief

    pts: list[list[float]] = []
    for k in range(teeth):
        # Tooth k centered at (k + 0.5) * pitch_step (matches STL tooth centers at ±10°, ±30°, ...)
        c_ang = (k + 0.5) * pitch_step

        # Root arc start -> left flank root -> involute up to tip
        pts.append([round(r_root * math.cos(c_ang - root_half_ang), 5),
                    round(r_root * math.sin(c_ang - root_half_ang), 5)])
        for r, d_ang in zip(flank_r, flank_angles):
            ang = c_ang - d_ang
            pts.append([round(r * math.cos(ang), 5), round(r * math.sin(ang), 5)])

        # Tip to right flank -> involute down to root
        for r, d_ang in zip(reversed(flank_r), reversed(flank_angles)):
            ang = c_ang + d_ang
            pts.append([round(r * math.cos(ang), 5), round(r * math.sin(ang), 5)])
        pts.append([round(r_root * math.cos(c_ang + root_half_ang), 5),
                    round(r_root * math.sin(c_ang + root_half_ang), 5)])

    return pts


def build() -> PartBuilder:
    pb = PartBuilder("DriveGear")

    # Parametric dimensions (mm) matching RB9.01.062.040 Gear
    # Gear: m=0.8, z=18 (pitch D=14.4, OD=16.0, root D=12.4)
    # Flange: OD=20.0, thickness=2.0; Total height=8.0 mm; Center bore D=6.0 mm
    # Servo horn mounting holes: 4x D=2.8 mm on BCD=14.0 mm, depth=3.0 mm from flange back
    pb.param("flange_d", "20.0 mm")
    pb.param("flange_h", "2.0 mm")
    pb.param("gear_face_w", "6.0 mm")
    pb.param("bore_d", "6.0 mm")
    pb.param("horn_bcd", "14.0 mm")
    pb.param("horn_hole_d", "2.8 mm")
    pb.param("horn_hole_depth", "3.0 mm")

    # 1. Back flange cylinder (Z = 0..flange_h)
    pb.cylinder(
        "flange_h",
        diameter="flange_d",
        base=[0, 0, 0],
        operation="new",
        name="Flange",
        body_name="DriveGear",
    )

    # 2. Involute spur gear teeth (m=0.8, z=18) extruded on top of flange (Z = flange_h .. flange_h + gear_face_w)
    gear_pts = _involute_gear_points(module=0.8, teeth=18, pressure_angle_deg=20.0, backlash=0.02, flank_pts=6)
    pb.sketch("XY", offset="flange_h", name="GearProfile")
    pb.polyline(gear_pts, closed=True)
    pb.finish_sketch()
    pb.extrude("gear_face_w", operation="join", name="GearTeeth", targets=["DriveGear"])

    # 3. Center through bore (D = 6.0 mm)
    pb.cylinder(
        "flange_h + gear_face_w + 2",
        diameter="bore_d",
        base=[0, 0, -1],
        operation="cut",
        name="CenterBore",
        targets=["DriveGear"],
    )

    # 4. Four STS3215 servo horn mounting holes on BCD=14.0 mm, depth=3.0 mm from Z=0
    # Cut via sketch + extrude so cutting across curved gear flanks succeeds cleanly
    pb.sketch("XY", name="HornHolesSketch")
    pb.circle(["horn_bcd/2", 0], diameter="horn_hole_d")
    pb.circle(["-horn_bcd/2", 0], diameter="horn_hole_d")
    pb.circle([0, "horn_bcd/2"], diameter="horn_hole_d")
    pb.circle([0, "-horn_bcd/2"], diameter="horn_hole_d")
    pb.finish_sketch()
    pb.extrude("horn_hole_depth + 1", start_offset=-1.0, operation="cut", name="HornHoles", targets=["DriveGear"])

    pb.print_face("DriveGear", [0.0, 8.5, 0.0])
    pb.appearance(["DriveGear"], "#2c3e50", pbr={"metallic": 0.0, "roughness": 0.45, "dielectric_ior": 1.5})
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build,
        OUT_SC,
        param_tests=[
            {"gear_face_w": "7.0 mm"},
            {"bore_d": "6.2 mm"},
            {"horn_hole_d": "3.0 mm"},
        ],
    )
