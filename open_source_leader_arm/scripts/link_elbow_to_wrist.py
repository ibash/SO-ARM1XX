#!/usr/bin/env python3
"""Parametric SolidCraft model of open-source-leader-arm `link_elbow_to_wrist`.

135 mm center-to-center forearm link (5 mm plate, Z = 0..5 mm) connecting:
- Bearing/encoder flange end (Ø40 mm at (210.008009, 15.647541)) with Ø15 mm
  central bore, 4 inner Ø3.0 mm holes (R = 11.3 mm at 45°), 4 outer Ø2.85 mm
  holes (R = 15.525 mm at 0°/90°/180°/270°), two 45° tapered alignment pins on
  top (+0.7 mm) and two 45° tapered recesses on bottom (1.0 mm deep) at -20°/160°.
- Shaft hub end (Ø40 mm at (210.008009, -119.352459)) with raised Ø10 mm boss
  (+3 mm to Z = 8 mm) and through double-D bore (Ø8.3 mm, 6.3 mm flats).
- 25 mm wide connecting beam with R = 1 mm blend fillets on the -X disc junctions,
  two 5x5 mm square wire-holder cutouts (at Y = -36.852 and -66.852), and a
  3-arc-slot + Ø2.85 mm wire/rubberband mount at Y = y_bot + 26.5 mm (-92.852).

Coordinate frame matches reference `link_elbow_to_wrist.step`:
  BBox X: [190.008, 230.008], Y: [-139.352, 35.648], Z: [0.0, 8.0].
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sc_helpers import PartBuilder, REPO_ROOT, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/open-source-leader-arm/cad_files/step/link_elbow_to_wrist.step")
DEFAULT_OUT = REPO_ROOT / "open_source_leader_arm" / "parts" / "link_elbow_to_wrist.sc"


def _add_arc_slot_cluster(pb: PartBuilder, cx: float, cy: float, r_in: float = 4.0, r_out: float = 6.0, half_w: float = 1.5) -> None:
    """Cut 3 annular arc-slots (+Y, -Y, -X) of radii [r_in, r_out] and width 2*half_w."""
    dy_in = math.sqrt(r_in * r_in - half_w * half_w)
    dy_out = math.sqrt(r_out * r_out - half_w * half_w)

    # Slot 1: +Y (top)
    pb.sketch("XY", offset=-0.5, name="ArcSlotPosY")
    pb.cmd("sketch.line", {"points": [[cx + half_w, cy + dy_in], [cx + half_w, cy + dy_out]], "closed": False})
    pb.cmd("sketch.arc.center_point", {"center": [cx, cy], "start": [cx + half_w, cy + dy_out], "end": [cx - half_w, cy + dy_out]})
    pb.cmd("sketch.line", {"points": [[cx - half_w, cy + dy_out], [cx - half_w, cy + dy_in]], "closed": False})
    pb.cmd("sketch.arc.center_point", {"center": [cx, cy], "start": [cx - half_w, cy + dy_in], "end": [cx + half_w, cy + dy_in], "clockwise": True})
    pb.finish_sketch()
    pb.extrude("plate_t + 1", operation="cut", direction="positive", sketch="ArcSlotPosY", name="CutArcSlotPosY")

    # Slot 2: -Y (bottom)
    pb.sketch("XY", offset=-0.5, name="ArcSlotNegY")
    pb.cmd("sketch.line", {"points": [[cx - half_w, cy - dy_in], [cx - half_w, cy - dy_out]], "closed": False})
    pb.cmd("sketch.arc.center_point", {"center": [cx, cy], "start": [cx - half_w, cy - dy_out], "end": [cx + half_w, cy - dy_out]})
    pb.cmd("sketch.line", {"points": [[cx + half_w, cy - dy_out], [cx + half_w, cy - dy_in]], "closed": False})
    pb.cmd("sketch.arc.center_point", {"center": [cx, cy], "start": [cx + half_w, cy - dy_in], "end": [cx - half_w, cy - dy_in], "clockwise": True})
    pb.finish_sketch()
    pb.extrude("plate_t + 1", operation="cut", direction="positive", sketch="ArcSlotNegY", name="CutArcSlotNegY")

    # Slot 3: -X (left)
    pb.sketch("XY", offset=-0.5, name="ArcSlotNegX")
    pb.cmd("sketch.line", {"points": [[cx - dy_in, cy + half_w], [cx - dy_out, cy + half_w]], "closed": False})
    pb.cmd("sketch.arc.center_point", {"center": [cx, cy], "start": [cx - dy_out, cy + half_w], "end": [cx - dy_out, cy - half_w]})
    pb.cmd("sketch.line", {"points": [[cx - dy_out, cy - half_w], [cx - dy_in, cy - half_w]], "closed": False})
    pb.cmd("sketch.arc.center_point", {"center": [cx, cy], "start": [cx - dy_in, cy - half_w], "end": [cx - dy_in, cy + half_w], "clockwise": True})
    pb.finish_sketch()
    pb.extrude("plate_t + 1", operation="cut", direction="positive", sketch="ArcSlotNegX", name="CutArcSlotNegX")


def build_part() -> PartBuilder:
    pb = PartBuilder("link_elbow_to_wrist")

    # Coordinate frame anchor (matches reference STEP)
    cx = 210.008008566147
    y_top = 15.6475413356893
    y_bot = -119.3524586643107  # y_top - 135.0
    y_sq1 = y_top - 52.5        # -36.8524586643107
    y_sq2 = y_top - 82.5        # -66.8524586643107
    y_slot = y_bot + 26.5       # -92.8524586643107

    # Core parameters
    pb.param("cx", cx, "mm")
    pb.param("y_top", y_top, "mm")
    pb.param("y_bot", y_bot, "mm")
    pb.param("plate_t", 5.0, "mm")
    pb.param("end_d", 40.0, "mm")
    pb.param("beam_w", 25.0, "mm")
    pb.param("neck_fillet_r", 1.0, "mm")
    pb.param("boss_d", 10.0, "mm")
    pb.param("boss_h", 3.0, "mm")
    pb.param("bearing_bore_d", 15.0, "mm")
    pb.param("inner_hole_d", 3.0, "mm")
    pb.param("outer_hole_d", 2.85, "mm")
    pb.param("sq_cut_size", 5.0, "mm")
    pb.param("pin_h", 0.7, "mm")
    pb.param("pin_r_base", 1.5, "mm")
    pb.param("pin_r_top", 0.8, "mm")
    pb.param("recess_depth", 1.0, "mm")
    pb.param("recess_r_open", 1.65, "mm")
    pb.param("recess_r_bottom", 0.65, "mm")

    # 1. Connecting beam (Z: 0..5)
    pb.box(
        "beam_w",
        "y_top - y_bot",
        "plate_t",
        corner=["cx - beam_w / 2", "y_bot", 0],
        operation="new",
        name="LinkBeam",
        body_name="link_elbow_to_wrist",
    )

    # 2. Top & bottom Ø40 end discs (Z: 0..5, joined)
    pb.cylinder(
        "plate_t",
        diameter="end_d",
        base=["cx", "y_top", 0],
        axis=[0, 0, 1],
        operation="join",
        name="TopEndDisc",
    )
    pb.cylinder(
        "plate_t",
        diameter="end_d",
        base=["cx", "y_bot", 0],
        axis=[0, 0, 1],
        operation="join",
        name="BottomEndDisc",
    )

    # 3. Two R = 1.0 mm fillets on the -X beam-to-disc junctions
    y_junc_off = math.sqrt(20.0 * 20.0 - 12.5 * 12.5)  # 15.612495
    pb.fillet(
        edges=[
            [cx - 12.5, y_top - y_junc_off, 2.5],
            [cx - 12.5, y_bot + y_junc_off, 2.5],
        ],
        radius="neck_fillet_r",
        body="link_elbow_to_wrist",
        name="NegXNeckFillets",
    )

    # 4. Raised shaft boss at bottom hub (Z: 0..8, joined)
    pb.cylinder(
        "plate_t + boss_h",
        diameter="boss_d",
        base=["cx", "y_bot", 0],
        axis=[0, 0, 1],
        operation="join",
        name="ShaftHubBoss",
    )

    # 5. Double-D shaft bore at bottom hub (Ø8.3 mm, flats at cx ± 3.15 mm)
    r_bore = 4.15
    dx = 3.15
    dy = math.sqrt(r_bore * r_bore - dx * dx)

    pb.sketch("XY", offset=-0.5, name="DoubleDBoreSketch")
    pb.cmd("sketch.line", {"points": [[cx + dx, y_bot - dy], [cx + dx, y_bot + dy]], "closed": False})
    pb.cmd("sketch.arc.center_point", {"center": [cx, y_bot], "start": [cx + dx, y_bot + dy], "end": [cx - dx, y_bot + dy]})
    pb.cmd("sketch.line", {"points": [[cx - dx, y_bot + dy], [cx - dx, y_bot - dy]], "closed": False})
    pb.cmd("sketch.arc.center_point", {"center": [cx, y_bot], "start": [cx - dx, y_bot - dy], "end": [cx + dx, y_bot - dy]})
    pb.finish_sketch()
    pb.extrude(
        "plate_t + boss_h + 1",
        operation="cut",
        direction="positive",
        sketch="DoubleDBoreSketch",
        name="DoubleDBoreCut",
    )

    # 6. Top flange bearing bore (Ø15 mm)
    pb.cylinder(
        "plate_t + 1",
        diameter="bearing_bore_d",
        base=["cx", "y_top", -0.5],
        axis=[0, 0, 1],
        operation="cut",
        name="BearingBore",
    )

    # 7. 4 inner Ø3.0 mm holes at R = 11.3 mm (45°/135°/225°/315°)
    d45 = 11.3 / math.sqrt(2.0)
    for idx, (sx, sy) in enumerate([(1, 1), (1, -1), (-1, 1), (-1, -1)], 1):
        pb.cylinder(
            "plate_t + 1",
            diameter="inner_hole_d",
            base=[cx + sx * d45, y_top + sy * d45, -0.5],
            axis=[0, 0, 1],
            operation="cut",
            name=f"InnerHole{idx}",
        )

    # 8. 4 outer Ø2.85 mm holes at R = 15.525 mm (0°/90°/180°/270°)
    for tag, ox, oy in [
        ("PosY", 0.0, 15.525),
        ("NegY", 0.0, -15.525),
        ("PosX", 15.525, 0.0),
        ("NegX", -15.525, 0.0),
    ]:
        pb.cylinder(
            "plate_t + 1",
            diameter="outer_hole_d",
            base=[cx + ox, y_top + oy, -0.5],
            axis=[0, 0, 1],
            operation="cut",
            name=f"OuterHole{tag}",
        )

    # 9. Tapered alignment pins (top) and recesses (bottom) at R = 15.525 mm, -20° / 160°
    ang = math.radians(-20.0)
    px = 15.525 * math.cos(ang)
    py = 15.525 * math.sin(ang)
    for idx, (dx_p, dy_p) in enumerate([(px, py), (-px, -py)], 1):
        pb.cone(
            "pin_h",
            radius="pin_r_base",
            top_radius="pin_r_top",
            base=[cx + dx_p, y_top + dy_p, "plate_t"],
            axis=[0, 0, 1],
            operation="join",
            name=f"AlignPin{idx}",
        )
        pb.cone(
            "recess_depth",
            radius="recess_r_open",
            top_radius="recess_r_bottom",
            base=[cx + dx_p, y_top + dy_p, 0],
            axis=[0, 0, 1],
            operation="cut",
            name=f"AlignRecess{idx}",
        )

    # 10. Two 5x5 mm square through-cutouts along the beam
    for idx, ys in enumerate([y_sq1, y_sq2], 1):
        pb.box(
            "sq_cut_size",
            "sq_cut_size",
            "plate_t + 1",
            corner=["cx - sq_cut_size / 2", f"({ys}) - sq_cut_size / 2", -0.5],
            operation="cut",
            name=f"SquareCutout{idx}",
        )

    # 11. Rubberband/wire mount cluster at (cx, y_slot): Ø2.85 center hole + 3 arc-slots
    pb.cylinder(
        "plate_t + 1",
        diameter="outer_hole_d",
        base=["cx", y_slot, -0.5],
        axis=[0, 0, 1],
        operation="cut",
        name="SlotCenterHole",
    )
    _add_arc_slot_cluster(pb, cx, y_slot)

    pb.print_face("link_elbow_to_wrist", [cx, y_bot - 10.0, 0.0])
    pb.appearance(
        ["link_elbow_to_wrist"],
        "#a8adb2",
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
            {"sq_cut_size": "6.0 mm", "inner_hole_d": "3.2 mm"},
        ],
    )
