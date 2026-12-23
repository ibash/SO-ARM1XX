# SO-ARM1XX — Native Parametric SolidCraft CAD Recreation

Native, 100% parametric [SolidCraft](https://solidcraft.dev) (`.sc`) recreations and rebuildable generator scripts for all 3D-printed parts and assemblies across three open-source robot arm projects:

1. **SO-101 Follower & Leader Arms** (15 printed parts + 2 assemblies) — recreated from `SO-ARM100/STEP/SO101`
2. **SO-ARM100/101/102 Parallel Gripper** (11 printed parts + 2 assemblies, including SO-101 integration) — recreated from `SO-ARM100-101-102-Parallel-Gripper/models`
3. **Open-Source Leader Arm** (19 printed parts + 1 full 44-part assembly) — recreated from `open-source-leader-arm/cad_files/step`

All 45 printed parts are modeled natively in SolidCraft (no STEP/STL imports in saved part `.sc` files), with print faces marked (`body.print_face`), key mating/wall/clearance dimensions exposed as user parameters ready for Phase 2 printability branches, and exact local coordinate frames matching the original STEP/URDF assets.

## Repository Layout

```text
SO-ARM1XX/
├── build.py                       # Parallel rebuild & verification runner
├── sc_helpers.py                  # Shared SolidCraft CLI wrapper & PartBuilder API
├── .gitattributes                 # Enables `solidcraft-cli textconv` git diffs for *.sc
├── so101/
│   ├── scripts/                   # 15 part scripts + kinematics + follower/leader assemblies
│   ├── parts/                     # 15 native parametric .sc part files
│   └── assemblies/                # so101_follower.sc, so101_leader.sc
├── parallel_gripper/
│   ├── scripts/                   # 11 part scripts + gripper & SO-101+gripper assemblies
│   ├── parts/                     # 11 native parametric .sc part files
│   └── assemblies/                # parallel_gripper.sc, so101_with_parallel_gripper.sc
└── open_source_leader_arm/
    ├── scripts/                   # 19 part scripts + full leader arm assembly
    ├── parts/                     # 19 native parametric .sc part files
    └── assemblies/                # open_source_leader_arm.sc
```

## Quick Start

### Rebuild & Verify Everything

```bash
# Rebuild all 45 parts and 5 assemblies
python3 build.py

# Rebuild and run parameter-sweep rebuild tests, STEP comparisons, and interference checks
python3 build.py --verify

# Rebuild a single subsystem
python3 build.py --group so101 --verify
python3 build.py --group parallel_gripper --verify
python3 build.py --group open_source_leader_arm --verify
```

### Export Printable STL / 3MF with Custom Parameters

Every part exposes parametric dimensions and has its build-plate face marked (`body.print_face`), so you can override parameters and lay parts flat on the print bed directly with `solidcraft-cli`:

```bash
# Example: export Parallel Gripper clamp with 6.2 mm rod holes
solidcraft-cli run --in parallel_gripper/parts/clamp.sc \
  --param rod_hole_d="6.2 mm" \
  --out clamp_D6.2.stl

# Example: export Open-Source Leader Arm bearing housing with tighter bearing bore
solidcraft-cli run --in open_source_leader_arm/parts/bearing_housing.sc \
  --param bearing_od="22.1 mm" \
  --out bearing_housing_tight.stl
```

### Readable Git Diffs for `.sc` Files

Enable SolidCraft's `textconv` driver once per clone (`.gitattributes` is already configured):

```bash
git config diff.solidcraft.textconv "solidcraft-cli textconv"
```

## Parts Inventory

### 1. SO-101 (`so101/parts/`, 15 parts)
| Part | File | Category | Key Parameters |
|---|---|---|---|
| Base | `base.sc` | Shared | `bolt_dia`, `shaft_bore_dia`, `motor_screw_dia` |
| Base Motor Holder | `base_motor_holder.sc` | Shared | `top_wall`, `screw_dia` |
| Motor Holder (Base) | `motor_holder_base.sc` | Shared | `wall`, `screw_dia` |
| Motor Holder (Wrist) | `motor_holder_wrist.sc` | Shared | `wall`, `screw_dia` |
| Rotation Pitch | `rotation_pitch.sc` | Shared | `housing_wall_x`, `fork_screw_dia` |
| Upper Arm | `upper_arm.sc` | Shared | `back_wall_y`, `horn_screw_dia` |
| Under Arm | `under_arm.sc` | Shared | `back_wall_y`, `horn_screw_dia` |
| Wrist Roll Pitch | `wrist_roll_pitch.sc` | Shared | `fork_screw_dia`, `bearing_recess_dia` |
| Waveshare Mounting Plate | `waveshare_mounting_plate.sc` | Shared | `plate_thickness`, `hole_dia` |
| Seeedstudio Mounting Plate | `seeedstudio_mounting_plate.sc` | Shared | `plate_thickness`, `hole_dia` |
| Wrist Roll (Follower) | `wrist_roll_follower.sc` | Follower | `wire_hole_d`, `cheek_m3_d`, `pin_hole_d`, `horn_bolt_d` |
| Moving Jaw | `moving_jaw.sc` | Follower | `horn_hole_d`, `pin_hole_d`, `clevis_half_h`, `horn_cb_d` |
| Wrist Roll (Leader) | `wrist_roll_leader.sc` | Leader | `wire_hole_d`, `horn_bolt_d`, `servo_screw_d`, `dovetail_top_z` |
| Handle (Leader) | `handle_leader.sc` | Leader | `handle_width`, `screw_hole_d`, `screw_cb_d`, `grip_fillet_r` |
| Trigger (Leader) | `trigger_leader.sc` | Leader | `flange_thick`, `bolt_hole_d`, `center_hole_d`, `fillet_r` |

### 2. Parallel Gripper (`parallel_gripper/parts/`, 11 parts)
| Part | Ref ID | File | Key Parameters |
|---|---|---|---|
| Main Frame | `RB9.01.062.010` | `main_frame.sc` | `rod_d`, `gear_bore_d`, `base_t` |
| Finger Clamp (D6.0–D6.3) | `RB9.01.062.020/021` | `clamp.sc` | `rod_hole_d` (6.0–6.3 mm 10-ray star bore), `tip_w`, `arm_wall` |
| Gear Rack (v030) | `RB9.01.062.030` | `gear_rack_030.sc` | `thickness`, `slot_w`, `head_bevel` (m=0.8, 20 teeth) |
| Gear Rack (v031 nail-lock) | `RB9.01.062.031` | `gear_rack_031.sc` | `thickness`, `key_w`, `head_bevel` (m=0.8, 20 teeth) |
| Drive Gear | `RB9.01.062.040` | `drive_gear.sc` | `gear_face_w`, `bore_d`, `horn_hole_d` (m=0.8, z=18 involute) |
| Locking Nail | `RB9.01.062.100` | `nail.sc` | `total_h`, `rib_h`, `body_x`, `body_y` |
| Plain Wrist Holder | `RB9.01.060.080` | `holder_plain.sc` | `flange_hole_d`, `center_bore_d` |
| Camera Holder (30° universal) | `RB9.01.060.074` | `camera_holder.sc` | `flange_hole_d`, `cam_m3_d`, `cam_m2_d` |
| Camera Spacer | `RB9.01.060.090` | `camera_spacer.sc` | `thickness`, `hole_d` |
| Intel RealSense D405 Holder | `RB9.01.060.110` | `d405_holder.sc` | `flange_hole_d`, `cam_m3_d`, `cam_m2_d` |
| Star-Hole Rod Test Plate | `6.0-6.3` | `rod_test_plate.sc` | `plate_h`, `text_emboss` |

### 3. Open-Source Leader Arm (`open_source_leader_arm/parts/`, 19 parts)
All 19 parts (`base`, `base_connector`, `bearing_housing`, `encoder_housing`, `encoder_cap`, `rotor`, `washer_round`, `washer_perpendicular_link`, `wire_holder`, `rubberband_housing`, `link_perpendicular_base`, `link_perpendicular_body`, `link_shoulder_to_elbow`, `link_elbow_to_wrist`, `link_tooltip`, `handle_base`, `handle_body`, `rest_pose_holder_base`, `rest_pose_holder_body`) pass `inspect.compare` as **geometrically identical** (`identical: true`, 0.000 mm bbox error, ≤ 0.13 mm max surface deviation) to their reference STEP files.

## Assemblies
- `so101/assemblies/so101_follower.sc` — Complete SO-101 Follower arm + 6× STS3215 servos
- `so101/assemblies/so101_leader.sc` — Complete SO-101 Leader arm + 6× STS3215 servos
- `parallel_gripper/assemblies/parallel_gripper.sc` — Complete Parallel Gripper (frame, racks, pinion, clamps, nails, camera holder & spacer, Ø6×125 mm guide rods, MF106ZZ bearings)
- `parallel_gripper/assemblies/so101_with_parallel_gripper.sc` — SO-101 Follower arm integrated with the Parallel Gripper on the wrist roll servo
- `open_source_leader_arm/assemblies/open_source_leader_arm.sc` — Complete 44-part Open-Source Leader Arm assembled upright on Z=0
