#!/usr/bin/env python3
"""Parametric SolidCraft model of Base_motor_holder_SO101."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from sc_helpers import PartBuilder, standard_cli_main

REF_STEP = Path("/home/ibash/Projects/SO-ARM100/STEP/SO101/Base_motor_holder_SO101.step")
DEFAULT_OUT = ROOT / "so101" / "parts" / "base_motor_holder.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("Base_motor_holder_SO101")

    # Coordinate frame and envelope parameters
    pb.param("y_front", "38.1 mm")
    pb.param("arch_depth", "20.0 mm")       # y: 38.1 -> 58.1
    pb.param("rear_depth", "11.4 mm")       # y: 58.1 -> 69.5
    pb.param("outer_half_w", "22.35 mm")    # x: -22.35 -> +22.35
    pb.param("inner_half_w", "17.449 mm")   # lower inner pocket half-width
    pb.param("z_bottom", "-20.8 mm")
    pb.param("z_inner_floor", "-16.0 mm")
    pb.param("z_top", "59.4 mm")
    pb.param("top_wall", "4.0 mm")          # z_inner_top = 55.4
    pb.param("top_outer_r", "5.0 mm")
    pb.param("inner_bot_r", "2.9 mm")

    # Dovetail slot parameters (mates with WaveShare / Seeedstudio mounting plates)
    pb.param("slot_x_min", "-9.159 mm")
    pb.param("slot_y_center", "49.75 mm")
    pb.param("slot_neck_w", "16.1 mm")
    pb.param("slot_flange_w", "18.3 mm")
    pb.param("slot_neck_h", "1.2 mm")
    pb.param("slot_flare_h", "1.382 mm")
    pb.param("slot_top_h", "1.2 mm")

    # Side M2 counterbored screw holes
    pb.param("screw_y", "48.1 mm")
    pb.param("screw_z", "-4.497758 mm")
    pb.param("screw_dia", "2.0 mm")
    pb.param("screw_cb_dia", "3.6 mm")
    pb.param("screw_cb_depth", "2.0 mm")

    # 1. Main tall tapered arch outer body (XZ plane: sketch x=+X, sketch y=-Z, normal=+Y)
    pb.sketch("XZ", offset="y_front", name="ArchOuterSketch")
    pb.polyline(
        [
            ["-outer_half_w", "-z_bottom"],
            ["outer_half_w", "-z_bottom"],
            ["outer_half_w", "-7.004"],
            ["15.518", "-z_top"],
            ["-15.518", "-z_top"],
            ["-outer_half_w", "-7.004"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("arch_depth", operation="new", name="MainArchOuter", body_name="Base_motor_holder")

    # Fillet top outer corners (R=5.0)
    pb.fillet(
        [[15.518, 48.1, 59.4], [-15.518, 48.1, 59.4]],
        "top_outer_r",
        name="TopArchFillets",
    )

    # 2. Rear lower saddle extension (y = 58.1 -> 69.5)
    pb.sketch("XZ", offset="y_front + arch_depth", name="RearExtensionSketch")
    pb.polyline(
        [
            ["-outer_half_w", "-z_bottom"],
            ["outer_half_w", "-z_bottom"],
            ["outer_half_w", "-7.004"],
            ["inner_half_w", "-14.004"],
            ["-inner_half_w", "-14.004"],
            ["-outer_half_w", "-7.004"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("rear_depth", operation="join", name="RearExtension")

    # 3. Cut inner arch opening through full Y depth
    pb.sketch("XZ", offset="y_front - 1", name="InnerOpeningSketch")
    pb.polyline(
        [
            ["-inner_half_w", "-z_inner_floor"],
            ["inner_half_w", "-z_inner_floor"],
            ["inner_half_w", "-14.003"],
            ["16.838", "-18.651"],
            ["14.348", "-18.433"],
            ["14.348", "-37.589"],
            ["12.4", "-52.4"],
            ["9.4", "-(z_top - top_wall)"],
            ["-9.4", "-(z_top - top_wall)"],
            ["-12.4", "-52.4"],
            ["-14.348", "-37.589"],
            ["-14.348", "-18.433"],
            ["-16.838", "-18.651"],
            ["-inner_half_w", "-14.003"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("arch_depth + rear_depth + 2", operation="cut", name="InnerOpeningCut")

    # Fillet inner bottom corners (R=2.9)
    pb.fillet(
        [[17.449, 53.8, -16.0], [-17.449, 53.8, -16.0]],
        "inner_bot_r",
        name="InnerBottomFillets",
    )

    # 4. Bottom dovetail mounting slot (YZ plane: sketch x=+Y, sketch y=+Z, normal=+X)
    pb.sketch("YZ", offset="slot_x_min", name="DovetailSlotSketch")
    pb.polyline(
        [
            ["slot_y_center - slot_neck_w/2", "z_bottom - 0.5"],
            ["slot_y_center + slot_neck_w/2", "z_bottom - 0.5"],
            ["slot_y_center + slot_neck_w/2", "z_bottom + slot_neck_h"],
            ["slot_y_center + slot_flange_w/2", "z_bottom + slot_neck_h + slot_flare_h"],
            ["slot_y_center + slot_flange_w/2", "z_bottom + slot_neck_h + slot_flare_h + slot_top_h"],
            ["slot_y_center - slot_flange_w/2", "z_bottom + slot_neck_h + slot_flare_h + slot_top_h"],
            ["slot_y_center - slot_flange_w/2", "z_bottom + slot_neck_h + slot_flare_h"],
            ["slot_y_center - slot_neck_w/2", "z_bottom + slot_neck_h"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("outer_half_w - slot_x_min + 2", operation="cut", name="DovetailSlotCut")

    # 5. Side cable retention clip on +X slanted wall (y = 44.7 -> 53.7)
    # Upper and lower jaws protruding ~3.9 mm normal to the slanted outer face
    pb.sketch("XZ", offset="44.7", name="CableClipSketch")
    # Upper jaw
    pb.polyline(
        [
            ["19.5", "-25.3"],
            ["23.7", "-25.3"],
            ["24.5", "-20.5"],
            ["22.4", "-20.3"],
            ["21.8", "-21.6"],
            ["20.0", "-21.6"],
        ],
        closed=True,
    )
    # Lower jaw
    pb.polyline(
        [
            ["20.3", "-18.4"],
            ["22.7", "-18.4"],
            ["23.6", "-19.1"],
            ["25.2", "-18.5"],
            ["24.6", "-13.1"],
            ["21.0", "-13.1"],
        ],
        closed=True,
    )
    pb.finish_sketch()
    pb.extrude("9.0", operation="join", name="CableClip")

    # 6. Counterbored M2 side mounting holes (from -X and +X outer walls inward)
    # -X side hole
    pb.cylinder(
        "outer_half_w - inner_half_w + 1.0",
        diameter="screw_dia",
        base=["-outer_half_w - 0.5", "screw_y", "screw_z"],
        axis=[1, 0, 0],
        operation="cut",
        name="LeftScrewThrough",
    )
    pb.cylinder(
        "screw_cb_depth + 0.5",
        diameter="screw_cb_dia",
        base=["-outer_half_w - 0.5", "screw_y", "screw_z"],
        axis=[1, 0, 0],
        operation="cut",
        name="LeftScrewCB",
    )
    # +X side hole
    pb.cylinder(
        "outer_half_w - inner_half_w + 1.0",
        diameter="screw_dia",
        base=["outer_half_w + 0.5", "screw_y", "screw_z"],
        axis=[-1, 0, 0],
        operation="cut",
        name="RightScrewThrough",
    )
    pb.cylinder(
        "screw_cb_depth + 0.5",
        diameter="screw_cb_dia",
        base=["outer_half_w + 0.5", "screw_y", "screw_z"],
        axis=[-1, 0, 0],
        operation="cut",
        name="RightScrewCB",
    )

    # 7. Clean bottom outer edge fillets (R=1.2)
    pb.fillet(
        [[0.0, 38.1, -20.8], [0.0, 69.5, -20.8], [-22.35, 53.8, -20.8]],
        "1.2 mm",
        name="BottomEdgeFillets",
    )

    pb.print_face("Base_motor_holder", [0.0, 38.1, 57.5])
    pb.appearance(
        ["Base_motor_holder"],
        "#d8d8d5",
        pbr={"metallic": 0.0, "roughness": 0.55, "dielectric_ior": 1.5},
    )
    return pb


if __name__ == "__main__":
    standard_cli_main(
        build_part,
        DEFAULT_OUT,
        ref_step=REF_STEP,
        param_tests=[
            {"top_wall": "5.0 mm"},
            {"screw_dia": "2.2 mm"},
        ],
    )
