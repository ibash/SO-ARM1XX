#!/usr/bin/env python3
"""Parametric SolidCraft model of WaveShare_Mounting_Plate_SO101 (support-free M2 + adjustable fit).

Recreated from `obj_2_WaveShare_Mounting_Plate_SO101 - board.step.stl` with two printability
and usability improvements:
  1. Adjustable robot-interface dovetail tolerance (`fit_clearance` per side in XY, plus
     `z_clearance` in Z) referenced directly to the mating `Base_motor_holder_SO101` slot
     (16.10 mm neck / 18.30 mm flange / 3.78 mm depth) for easy fit-test printing.
  2. Completely flat bottom face (Z = 0, zero supports needed) replacing the opposing PCB
     standoffs with four M2 clearance through-holes (37 x 28 mm WaveShare pitch) and recessed
     M2 hex nut / screw-head pockets on the +Z robot face so fasteners sit flush below the
     mating surface.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from sc_helpers import PartBuilder, eval_design, run_cli, take_snapshot

DEFAULT_OUT = ROOT / "so101" / "parts" / "waveshare_mounting_plate.sc"


def build_part() -> PartBuilder:
    pb = PartBuilder("WaveShare_Mounting_Plate_SO101")

    # Main plate parameters (51 x 42 mm footprint matching obj_2_WaveShare_Mounting_Plate_SO101)
    pb.param("plate_length", "51.0 mm")
    pb.param("plate_width", "42.0 mm")
    pb.param("plate_thickness", "4.0 mm")    # 1.8 mm solid floor + 2.2 mm flush M2 nut/head recess
    pb.param("corner_radius", "4.0 mm")      # Matches obj_2 plate corner radius

    # Robot dovetail slot nominal dimensions (from Base_motor_holder_SO101)
    pb.param("slot_neck_w", "16.10 mm")      # Mating slot neck width
    pb.param("slot_flange_w", "18.30 mm")    # Mating slot top flange width
    pb.param("slot_total_h", "3.78 mm")      # Mating slot total depth

    # Adjustable fit-test tolerance parameters (increase fit_clearance for a looser slide fit)
    # Reference obj_2 was 0.10 mm/side (15.90 / 18.10 mm), which is too tight on most FDM prints.
    #   0.20 mm/side -> snug FDM slide fit (15.70 mm neck / 17.90 mm flange)
    #   0.25 mm/side -> default comfortable slide fit (15.60 mm neck / 17.80 mm flange)
    #   0.30 mm/side -> easy slide fit (15.50 mm neck / 17.70 mm flange)
    pb.param("fit_clearance", "0.25 mm")     # Per-side XY clearance from mating dovetail slot
    pb.param("z_clearance", "0.25 mm")       # Z clearance from mating slot depth (3.53 mm boss)
    pb.param("boss_neck_h", "1.40 mm")       # Straight neck height (clears 1.20 mm slot lip by 0.20 mm)
    pb.param("boss_flare_h", "1.11 mm")      # 45-deg dovetail flare height (<=45 deg overhang)

    # WaveShare Bus Servo Adapter M2 mounting pattern (37 x 28 mm pitch)
    pb.param("hole_pitch_x", "37.0 mm")
    pb.param("hole_pitch_y", "28.0 mm")
    pb.param("m2_hole_d", "2.4 mm")          # Standard M2 clearance through-hole
    pb.param("nut_af", "4.3 mm")             # M2 hex nut (4.0 mm AF) + 0.3 mm FDM print clearance
    pb.param("nut_depth", "2.2 mm")          # Recessed flush on +Z robot face (fits 1.6 mm M2 nut or 2.0 mm SHCS head)

    # 1. Base rounded-rectangle plate on XY plane (Z: 0 -> plate_thickness)
    # Bottom face Z = 0 is 100% flat for support-free printing.
    pb.sketch("XY", name="BasePlateSketch")
    pb.rect_rounded(
        ["-plate_length/2", "-plate_width/2"],
        ["plate_length/2", "plate_width/2"],
        "corner_radius",
    )
    pb.finish_sketch()
    pb.extrude("plate_thickness", operation="new", name="BasePlate", body_name="WaveShare_Mounting_Plate")

    # 2. Dovetail boss neck (Z: plate_thickness -> plate_thickness + boss_neck_h)
    # Width = slot_neck_w - 2 * fit_clearance in both X and Y.
    neck_half = "(slot_neck_w - 2*fit_clearance)/2"
    flange_half = "(slot_flange_w - 2*fit_clearance)/2"

    pb.sketch("XY", offset="plate_thickness", name="BossNeckSketch")
    pb.rect_two_point([f"-({neck_half})", f"-({neck_half})"], [neck_half, neck_half])
    pb.finish_sketch()
    pb.extrude("boss_neck_h", operation="join", name="BossNeck")

    # 3. Dovetail boss 45-deg flared transition via loft (keeps slope constant as fit_clearance changes)
    pb.sketch("XY", offset="plate_thickness + boss_neck_h", name="BossFlareBotSketch")
    pb.rect_two_point([f"-({neck_half})", f"-({neck_half})"], [neck_half, neck_half])
    pb.finish_sketch()

    pb.sketch("XY", offset="plate_thickness + boss_neck_h + boss_flare_h", name="BossFlareTopSketch")
    pb.rect_two_point([f"-({flange_half})", f"-({flange_half})"], [flange_half, flange_half])
    pb.finish_sketch()

    pb.cmd(
        "solid.loft",
        {
            "sections": [
                {"sketch": "BossFlareBotSketch"},
                {"sketch": "BossFlareTopSketch"},
            ],
            "operation": "join",
            "name": "BossFlare",
        },
    )

    # 4. Dovetail boss top flange (Z: up to plate_thickness + slot_total_h - z_clearance)
    pb.extrude(
        "slot_total_h - z_clearance - boss_neck_h - boss_flare_h",
        sketch="BossFlareTopSketch",
        operation="join",
        name="BossTopFlange",
    )

    # 5. Four M2 clearance through-holes at (±hole_pitch_x/2, ±hole_pitch_y/2)
    pb.sketch("XY", offset="plate_thickness", name="M2HolesSketch")
    for sx in ("-1", "1"):
        for sy in ("-1", "1"):
            pb.circle([f"{sx}*hole_pitch_x/2", f"{sy}*hole_pitch_y/2"], diameter="m2_hole_d")
    pb.finish_sketch()
    pb.extrude("plate_thickness + 1", direction="negative", operation="cut", name="M2ThroughHoles")

    # 6. Four recessed M2 hex nut / screw-head traps on the +Z robot face (Z: plate_thickness - nut_depth -> plate_thickness)
    # Opens upward on +Z so it prints straight up with zero overhang and zero supports, while keeping
    # the fastener completely flush below the robot-mating surface.
    pb.sketch("XY", offset="plate_thickness", name="M2NutPocketsSketch")
    # Regular hexagon with across-flats = nut_af -> circumradius R = nut_af / sqrt(3)
    inv_sqrt3 = 1.0 / math.sqrt(3.0)
    for sx in ("-1", "1"):
        for sy in ("-1", "1"):
            cx = f"{sx}*hole_pitch_x/2"
            cy = f"{sy}*hole_pitch_y/2"
            pts = []
            for k in range(6):
                ang = math.radians(60 * k)
                ca = round(math.cos(ang) * inv_sqrt3, 7)
                sa = round(math.sin(ang) * inv_sqrt3, 7)
                px = f"{cx} + ({ca})*nut_af" if ca >= 0 else f"{cx} - ({abs(ca)})*nut_af"
                py = f"{cy} + ({sa})*nut_af" if sa >= 0 else f"{cy} - ({abs(sa)})*nut_af"
                pts.append([px, py])
            pb.polyline(pts, closed=True)
    pb.finish_sketch()
    pb.extrude("nut_depth", direction="negative", operation="cut", name="M2NutPockets")

    # Flat bottom face on build plate (Z = 0) -> completely support-free!
    pb.print_face("WaveShare_Mounting_Plate", [0.0, 0.0, 0.0])
    pb.appearance(
        ["WaveShare_Mounting_Plate"],
        "#d8d8d5",
        pbr={"metallic": 0.0, "roughness": 0.55, "dielectric_ior": 1.5},
    )
    return pb


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--dump-json", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--snapshot", type=Path, default=None)
    ap.add_argument(
        "--export-fit-tests",
        type=Path,
        default=None,
        help="Export ready-to-print STL fit-test sweep into this directory",
    )
    ap.add_argument(
        "--clearances",
        type=float,
        nargs="+",
        default=[0.20, 0.30],
        help="Per-side XY fit_clearance values (mm) to export with --export-fit-tests",
    )
    args = ap.parse_args()

    pb = build_part()
    if args.dump_json:
        print(json.dumps(pb.to_dict(), indent=2))
        return

    res = pb.build(args.save)
    b0 = res["bodies"][0]
    mn, mx = b0["bbox"]["min"], b0["bbox"]["max"]
    sz = [round(mx[i] - mn[i], 2) for i in range(3)]
    print(
        f"[OK] {pb.name} -> {args.save} | bodies={len(res['bodies'])} "
        f"size={sz} vol={b0['volume_mm3']:.1f} mm3 closed={b0['closed']}"
    )

    if args.verify:
        # 1. Verify fit_clearance sweep across full fit-test range + M2 & thickness changes
        param_tests = [
            {"fit_clearance": "0.05 mm"},
            {"fit_clearance": "0.10 mm"},
            {"fit_clearance": "0.15 mm"},
            {"fit_clearance": "0.20 mm"},
            {"fit_clearance": "0.25 mm"},
            {"fit_clearance": "0.30 mm"},
            {"z_clearance": "0.25 mm"},
            {"m2_hole_d": "2.2 mm", "nut_af": "4.2 mm"},
            {"plate_thickness": "5.0 mm"},
        ]
        for pt in param_tests:
            ev = eval_design(args.save, params=pt)
            errs = [t for t in ev.get("timeline", []) if t.get("error")]
            if errs:
                raise RuntimeError(f"Param rebuild failed for {pt}: {errs}")
            print(f"  [PARAM OK] {pt} -> vol={ev['total']['volume_mm3']:.1f} mm3")

        # 2. Verify holes (4x M2 clearance at ±18.5, ±14.0)
        holes = json.loads(run_cli(["exec", "--in", str(args.save), "inspect.holes", "{}"]).stdout)
        hlist = holes.get("holes", [])
        if len(hlist) != 4:
            raise RuntimeError(f"Expected 4 M2 holes, found {len(hlist)}")
        for h in hlist:
            if abs(h["diameter"] - 2.4) > 0.02:
                raise RuntimeError(f"Unexpected hole diameter: {h}")
            if abs(abs(h["center"][0]) - 18.5) > 0.02 or abs(abs(h["center"][1]) - 14.0) > 0.02:
                raise RuntimeError(f"Unexpected hole center: {h}")
        print(f"  [HOLES OK] 4x D={hlist[0]['diameter']:.2f} mm at (±18.5, ±14.0), bearing depth={hlist[0]['depth']:.2f} mm")

        # 3. Verify overhang (support-free check at 45 deg)
        ov = json.loads(
            run_cli(["exec", "--in", str(args.save), "inspect.overhang.report", '{"angle": 45}']).stdout
        )
        print(f"  [OVERHANG 45deg] {json.dumps(ov)}")

        # 4. Verify minimum wall thickness
        th = json.loads(
            run_cli(["exec", "--in", str(args.save), "inspect.thickness", '{"min": "1.5 mm"}']).stdout
        )
        print(f"  [THICKNESS] thinnest={th.get('thinnest')}")

    if args.export_fit_tests:
        args.export_fit_tests.mkdir(parents=True, exist_ok=True)
        for c in args.clearances:
            out_stl = args.export_fit_tests / f"waveshare_plate_m2_tol_{c:.2f}mm.stl"
            run_cli([
                "run",
                "--in",
                str(args.save),
                "--param",
                f"fit_clearance={c:.2f} mm",
                "--out",
                str(out_stl),
            ])
            print(f"  [EXPORT STL] fit_clearance={c:.2f} mm -> {out_stl}")

    if args.snapshot:
        take_snapshot(args.save, args.snapshot, view="iso", width=640, height=480)


if __name__ == "__main__":
    main()
