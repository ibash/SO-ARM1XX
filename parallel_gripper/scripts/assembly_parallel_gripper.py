#!/usr/bin/env python3
"""Full Parallel Gripper SolidCraft assembly (printed parts + guide rods + bearings)."""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))
from sc_helpers import PartBuilder, run_cli, take_snapshot

PARTS_DIR = REPO_ROOT / "parallel_gripper" / "parts"
DEFAULT_OUT = REPO_ROOT / "parallel_gripper" / "assemblies" / "parallel_gripper.sc"


def build_assembly(jaw_half_opening: float = 38.0) -> PartBuilder:
    """Assemble the Parallel Gripper centered on MainFrame (Z=0 print base, +Z fingers).

    `jaw_half_opening` is the inner gripping-face X distance from center (default 38.0 mm,
    open pose with clean rack-head clearance to the MainFrame end fillet).
    """
    pb = PartBuilder("ParallelGripper_Assembly")
    dx = jaw_half_opening - 42.0  # jaw travel offset along X (0 = full endstop at ±42 mm)

    # 1. Main frame (grounded at identity: [-64,-24,0]..[64,35.5,24])
    pb.cmd("component.insert_design", {
        "path": str(PARTS_DIR / "main_frame.sc"),
        "name": "main_frame",
        "matrix": [1, 0, 0, 0,  0, 1, 0, 0,  0, 0, 1, 0],
    })
    pb.cmd("occurrence.ground", {"occurrence": "main_frame", "grounded": True})

    # 2. Drive gear (m=0.8 z=18) at center (0, 0, Z=4.2..12.2), rotated slightly to mesh cleanly
    theta = math.radians(10.0)
    cg, sg = math.cos(theta), math.sin(theta)
    pb.cmd("component.insert_design", {
        "path": str(PARTS_DIR / "drive_gear.sc"),
        "name": "drive_gear",
        "matrix": [cg, -sg, 0, 0,  sg, cg, 0, 0,  0, 0, 1, 4.2],
    })

    # 3. Right gear rack (031): X=[-3..58]+dx, Y=[-13.35..-4.0], Z=[7.0..11.5], teeth facing +Y
    pb.cmd("component.insert_design", {
        "path": str(PARTS_DIR / "gear_rack_031.sc"),
        "name": "gear_rack_right",
        "matrix": [1, 0, 0, -3.0 + dx,  0, -1, 0, -4.0,  0, 0, -1, 11.5],
    })

    # 4. Left gear rack (031): X=[-58..3]-dx, Y=[4.0..13.35], Z=[7.0..11.5], teeth facing -Y
    pb.cmd("component.insert_design", {
        "path": str(PARTS_DIR / "gear_rack_031.sc"),
        "name": "gear_rack_left",
        "matrix": [-1, 0, 0, 3.0 - dx,  0, 1, 0, 4.0,  0, 0, -1, 11.5],
    })

    # 5. Right clamp jaw: inner face X=42+dx, outer X=58+dx, Y=[-23..23], Z=[6.5..86.5]
    pb.cmd("component.insert_design", {
        "path": str(PARTS_DIR / "clamp.sc"),
        "name": "clamp_right",
        "matrix": [0, 0, -1, 58.0 + dx,  -1, 0, 0, 23.0,  0, 1, 0, 6.5],
    })

    # 6. Left clamp jaw: inner face X=-42-dx, outer X=-58-dx, Y=[-23..23], Z=[6.5..86.5]
    pb.cmd("component.insert_design", {
        "path": str(PARTS_DIR / "clamp.sc"),
        "name": "clamp_left",
        "matrix": [0, 0, 1, -58.0 - dx,  1, 0, 0, -23.0,  0, 1, 0, 6.5],
    })

    # 7. Locking nails (2x) inserted through clamp rack boss + rack 031 keyway
    pb.cmd("component.insert_design", {
        "path": str(PARTS_DIR / "nail.sc"),
        "name": "nail_right",
        "matrix": [1, 0, 0, 50.15 + dx,  0, 1, 0, -8.5,  0, 0, 1, 6.5],
    })
    pb.cmd("component.insert_design", {
        "path": str(PARTS_DIR / "nail.sc"),
        "name": "nail_left",
        "matrix": [-1, 0, 0, -50.15 - dx,  0, -1, 0, 8.5,  0, 0, 1, 6.5],
    })

    # 8. Camera holder bracket underneath main frame (matching STEP [-26,-11.7,-44]..[26,84.75,-4.44])
    pb.cmd("component.insert_design", {
        "path": str(PARTS_DIR / "camera_holder.sc"),
        "name": "camera_holder",
        "matrix": [0, 0, 1, -26.0,  0, 1, 0, -11.7,  -1, 0, 0, -4.44],
    })

    # 8b. Camera spacer mounted flush on the 30-deg tilted camera plate (STEP Скругление2)
    # Tilted plate top face normal in world: (0, -sin(30), cos(30))? Wait: in local camera_holder,
    # plate normal is (cos 30, sin 30, 0) -> via camera_holder matrix (x_w=z_l-26, y_w=y_l-11.7, z_w=-4.44-x_l):
    # world plate normal = (0, sin 30, -cos 30), spacer sits on front face (normal (0, -sin 30, cos 30))
    # Centered at X=0, Y=64.815, Z=-14.075 (STEP bbox [-19,47.86,-32.44+8=-24.44]..[19,81.77,-11.71+8=-3.71])
    c30, s30 = math.cos(math.radians(30.0)), math.sin(math.radians(30.0))
    pb.cmd("component.insert_design", {
        "path": str(PARTS_DIR / "camera_spacer.sc"),
        "name": "camera_spacer",
        "matrix": [1, 0, 0, 0.0,  0, c30, -s30, 65.315,  0, s30, c30, -14.941],
    })

    # 9. Off-the-shelf hardware reference bodies: 2x D6 x 125 mm stainless steel guide rods
    pb.cmd("component.create", {"name": "GuideRods_Ref", "activate": True})
    for idx, y_rod in enumerate((-16.0, 16.0), 1):
        pb.cylinder(
            125.0,
            diameter=6.0,
            base=[-62.5, y_rod, 19.0],
            axis=[1, 0, 0],
            operation="new",
            name=f"GuideRod{idx}",
            body_name=f"GuideRod_{idx}",
        )
    pb.appearance(
        ["GuideRod_1", "GuideRod_2"],
        "#b8c2cc",
        pbr={"metallic": 0.9, "roughness": 0.25, "dielectric_ior": 1.5},
    )

    # 10. Off-the-shelf hardware reference bodies: 2x MF106ZZ flanged bearings on Y=±18 posts
    pb.cmd("component.create", {"name": "Bearings_MF106_Ref", "activate": True, "parent": 0})
    for idx, y_b in enumerate((-18.0, 18.0), 1):
        bname = f"Bearing_MF106_{idx}"
        pb.cylinder(3.0, diameter=10.0, base=[0.0, y_b, 7.5], operation="new", name=f"BrgBody{idx}", body_name=bname)
        pb.cylinder(0.6, diameter=11.2, base=[0.0, y_b, 7.5], operation="join", name=f"BrgFlange{idx}", targets=[bname])
        pb.cylinder(5.0, diameter=6.0, base=[0.0, y_b, 6.5], operation="cut", name=f"BrgBore{idx}", targets=[bname])
    pb.appearance(
        ["Bearing_MF106_1", "Bearing_MF106_2"],
        "#9aa5b1",
        pbr={"metallic": 0.9, "roughness": 0.2, "dielectric_ior": 1.5},
    )

    return pb


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--snapshot", type=Path, default=None)
    args = ap.parse_args()

    pb = build_assembly()
    res = pb.build(args.save, param_check="off")
    print(f"[OK] ParallelGripper_Assembly -> {args.save} | bodies={res.get('body_count')} vol={res['total']['volume_mm3']:.1f} mm3")

    if args.verify:
        # Fast targeted interference check on structural/bearing/frame interfaces
        proc = run_cli([
            "exec", "--in", str(args.save), "inspect.interference",
            json.dumps({
                "bodies": ["MainFrame"],
                "against": ["GearRack031", "GearRack031 (2)", "DriveGear", "CameraHolder", "CameraSpacer", "Bearing_MF106_1", "Bearing_MF106_2", "Clamp", "Clamp (2)"],
            }),
        ])
        intf = json.loads(proc.stdout)
        print(f"  [INTERFERENCE MainFrame] count={intf.get('count')} unchecked={len(intf.get('unchecked', []))}")
        for item in intf.get("interferences", [])[:15]:
            print(f"    {item['a']} <-> {item['b']} vol={item['volume_mm3']:.2f} mm3")
        if intf.get("count", 0) > 0:
            raise RuntimeError(f"Unexpected MainFrame interference: {intf['interferences']}")
    if args.snapshot:
        take_snapshot(args.save, args.snapshot, view="iso", width=960, height=720)


if __name__ == "__main__":
    main()
