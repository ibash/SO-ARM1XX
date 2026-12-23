"""Exact forward kinematics for SO-101 assemblies (from official SO-101 URDFs)."""
from __future__ import annotations

import math
from pathlib import Path
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
SO101_PARTS = REPO_ROOT / "so101" / "parts"
STS3215_STEP = Path("/home/ibash/Projects/SO-ARM100/STEP/SO100/STS3215_03a.step")


def rpy_xyz_to_T(xyz_m: tuple[float, float, float], rpy: tuple[float, float, float]) -> np.ndarray:
    """Convert URDF origin (xyz in meters, rpy in radians) to 4x4 homogeneous transform in mm."""
    r, p, y = rpy
    cr, sr = math.cos(r), math.sin(r)
    cp, sp = math.cos(p), math.sin(p)
    cy, sy = math.cos(y), math.sin(y)
    Rx = np.array([[1, 0, 0], [0, cr, -sr], [0, sr, cr]], dtype=float)
    Ry = np.array([[cp, 0, sp], [0, 1, 0], [-sp, 0, cp]], dtype=float)
    Rz = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]], dtype=float)
    T = np.eye(4, dtype=float)
    T[:3, :3] = Rz @ Ry @ Rx
    T[:3, 3] = np.array(xyz_m, dtype=float) * 1000.0
    return T


def rot_z(angle_rad: float) -> np.ndarray:
    c, s = math.cos(angle_rad), math.sin(angle_rad)
    T = np.eye(4, dtype=float)
    T[0, 0] = c; T[0, 1] = -s
    T[1, 0] = s; T[1, 1] = c
    return T


def T_to_mat12(T: np.ndarray) -> list[float]:
    """Convert 4x4 homogeneous transform to SolidCraft 12-float row-major matrix (exact orthogonal R)."""
    # Re-orthonormalize R via SVD so |R^T R - I| < 1e-15
    U, _, Vt = np.linalg.svd(T[:3, :3])
    R = U @ Vt
    if np.linalg.det(R) < 0:
        U[:, -1] *= -1
        R = U @ Vt
    out = []
    for r in range(3):
        for c in range(3):
            out.append(float(R[r, c]))
        out.append(float(T[r, 3]))
    return out


def compute_link_frames(
    q_deg: dict[str, float] | None = None,
) -> dict[str, np.ndarray]:
    """Compute world 4x4 transforms (in mm, base flat on Z=0) for all SO-101 kinematic links."""
    q = {k: math.radians(v) for k, v in (q_deg or {}).items()}
    # Base offset so base_so101 bottom sits at Z = 0.0 (base_so101 local Y=0..72 mapped to Z=-2.4..69.6 -> shift Z +2.4)
    T_base = np.eye(4, dtype=float)
    T_base[2, 3] = 2.4

    T_shoulder = (
        T_base
        @ rpy_xyz_to_T((0.0388353, -8.97657e-09, 0.0624), (math.pi, 0.0, -math.pi))
        @ rot_z(q.get("shoulder_pan", 0.0))
    )
    T_upper = (
        T_shoulder
        @ rpy_xyz_to_T((-0.0303992, -0.0182778, -0.0542), (-math.pi / 2, -math.pi / 2, 0.0))
        @ rot_z(q.get("shoulder_lift", 0.0))
    )
    T_lower = (
        T_upper
        @ rpy_xyz_to_T((-0.11257, -0.028, 0.0), (0.0, 0.0, math.pi / 2))
        @ rot_z(q.get("elbow_flex", 0.0))
    )
    T_wrist = (
        T_lower
        @ rpy_xyz_to_T((-0.1349, 0.0052, 0.0), (0.0, 0.0, -math.pi / 2))
        @ rot_z(q.get("wrist_flex", 0.0))
    )
    T_gripper = (
        T_wrist
        @ rpy_xyz_to_T((0.0, -0.0611, 0.0181), (math.pi / 2, 0.0486795, math.pi))
        @ rot_z(q.get("wrist_roll", 0.0))
    )
    T_jaw = (
        T_gripper
        @ rpy_xyz_to_T((0.0202, 0.0188, -0.0234), (math.pi / 2, 0.0, 0.0))
        @ rot_z(q.get("gripper", 0.0))
    )
    return {
        "base_link": T_base,
        "shoulder_link": T_shoulder,
        "upper_arm_link": T_upper,
        "lower_arm_link": T_lower,
        "wrist_link": T_wrist,
        "gripper_link": T_gripper,
        "jaw_link": T_jaw,
    }


# Shared printed parts across SO-101 Follower, Leader, and Parallel-Gripper arms
SHARED_PARTS: list[tuple[str, str, str, tuple[float, float, float], tuple[float, float, float]]] = [
    ("base", "base_link", "base.sc", (-0.00636471, 0.0, -0.0024), (math.pi / 2, 0.0, math.pi / 2)),
    ("base_motor_holder", "base_link", "base_motor_holder.sc", (-0.00636471, -9.94414e-05, -0.0024), (math.pi / 2, 0.0, math.pi / 2)),
    ("waveshare_mounting_plate", "base_link", "waveshare_mounting_plate.sc", (-0.0309827, -0.000199441, 0.0474), (math.pi / 2, 0.0, math.pi / 2)),
    ("rotation_pitch", "shoulder_link", "rotation_pitch.sc", (0.0122008, 2.22413e-05, 0.0464), (-math.pi / 2, 0.0, 0.0)),
    ("motor_holder_base", "shoulder_link", "motor_holder_base.sc", (-0.0675992, -0.000177759, 0.0158499), (math.pi / 2, -math.pi / 2, 0.0)),
    ("upper_arm", "upper_arm_link", "upper_arm.sc", (-0.065085, 0.012, 0.0182), (math.pi, 0.0, 0.0)),
    ("under_arm", "lower_arm_link", "under_arm.sc", (-0.0648499, -0.032, 0.0182), (math.pi, 0.0, 0.0)),
    ("motor_holder_wrist", "lower_arm_link", "motor_holder_wrist.sc", (-0.0648499, -0.032, 0.018), (-math.pi, 0.0, 0.0)),
    ("wrist_roll_pitch", "wrist_link", "wrist_roll_pitch.sc", (0.0, -0.028, 0.0181), (-math.pi / 2, -math.pi / 2, 0.0)),
]

# 5 arm servos (base through wrist_roll) + 6th gripper/trigger servo
ARM_SERVOS: list[tuple[str, str, tuple[float, float, float], tuple[float, float, float]]] = [
    ("servo_1_pan", "base_link", (0.0263353, 0.0, 0.0437), (0.0, 0.0, 0.0)),
    ("servo_2_lift", "shoulder_link", (-0.0303992, 0.000422241, -0.0417), (math.pi / 2, math.pi / 2, 0.0)),
    ("servo_3_elbow", "upper_arm_link", (-0.11257, -0.0155, 0.0187), (-math.pi, 0.0, -math.pi / 2)),
    ("servo_4_wrist_flex", "lower_arm_link", (-0.1224, 0.0052, 0.0187), (-math.pi, 0.0, -math.pi)),
    ("servo_5_wrist_roll", "wrist_link", (0.0, -0.0424, 0.0306), (math.pi / 2, math.pi / 2, 0.0)),
]

GRIPPER_SERVO = ("servo_6_gripper", "gripper_link", (0.0077, 0.0001, -0.0234), (-math.pi / 2, 0.0, 0.0))


def insert_shared_arm(pb, frames: dict[str, np.ndarray], *, include_servos: bool = True) -> None:
    for occ_name, link, filename, xyz, rpy in SHARED_PARTS:
        T = frames[link] @ rpy_xyz_to_T(xyz, rpy)
        pb.cmd("component.insert_design", {
            "path": str(SO101_PARTS / filename),
            "name": occ_name,
            "matrix": T_to_mat12(T),
        })
    pb.cmd("occurrence.ground", {"occurrence": "base", "grounded": True})
    if include_servos and STS3215_STEP.exists():
        for occ_name, link, xyz, rpy in ARM_SERVOS:
            T = frames[link] @ rpy_xyz_to_T(xyz, rpy)
            pb.cmd("file.insert_step", {
                "path": str(STS3215_STEP),
                "name": occ_name,
                "matrix": T_to_mat12(T),
            })
