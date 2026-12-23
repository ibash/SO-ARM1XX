"""Shared SolidCraft CLI helper library for SO-ARM1XX parametric part & assembly scripts."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent
SOLIDCRAFT_CLI = os.environ.get(
    "SOLIDCRAFT_CLI",
    shutil.which("solidcraft-cli") or "/home/ibash/.local/bin/solidcraft-cli",
)


def run_cli(
    args: list[str],
    *,
    stdin_json: dict[str, Any] | None = None,
    check: bool = True,
) -> subprocess.CompletedProcess[str]:
    cmd = [SOLIDCRAFT_CLI, *args]
    input_str = json.dumps(stdin_json) if stdin_json is not None else None
    proc = subprocess.run(
        cmd,
        input=input_str,
        text=True,
        capture_output=True,
    )
    if check and proc.returncode != 0:
        msg = (
            f"solidcraft-cli failed (rc={proc.returncode}): {' '.join(cmd)}\n"
            f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
        )
        raise RuntimeError(msg)
    return proc


class PartBuilder:
    """Fluent builder for a SolidCraft JSON command script."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.commands: list[dict[str, Any]] = []

    def cmd(self, command: str, params: dict[str, Any] | None = None) -> "PartBuilder":
        self.commands.append({"command": command, "params": params or {}})
        return self

    def param(self, name: str, expression: str | int | float, unit: str | None = None) -> "PartBuilder":
        p: dict[str, Any] = {"name": name, "expression": str(expression)}
        if unit is not None:
            p["unit"] = unit
        return self.cmd("parameters.add", p)

    def box(
        self,
        length: Any,
        width: Any,
        height: Any,
        *,
        corner: list[Any] | None = None,
        center: list[Any] | None = None,
        operation: str = "new",
        name: str | None = None,
        body_name: str | None = None,
        targets: list[str] | None = None,
    ) -> "PartBuilder":
        p: dict[str, Any] = {
            "length": length,
            "width": width,
            "height": height,
            "operation": operation,
        }
        if corner is not None:
            p["corner"] = corner
        if center is not None:
            p["center"] = center
        if name is not None:
            p["name"] = name
        if body_name is not None:
            p["body_name"] = body_name
        if targets is not None:
            p["targets"] = targets
        return self.cmd("solid.box", p)

    def cylinder(
        self,
        height: Any,
        *,
        diameter: Any | None = None,
        radius: Any | None = None,
        base: list[Any] | None = None,
        axis: list[Any] | str | None = None,
        operation: str = "new",
        name: str | None = None,
        body_name: str | None = None,
        targets: list[str] | None = None,
    ) -> "PartBuilder":
        p: dict[str, Any] = {"height": height, "operation": operation}
        if diameter is not None:
            p["diameter"] = diameter
        if radius is not None:
            p["radius"] = radius
        if base is not None:
            p["base"] = base
        if axis is not None:
            p["axis"] = axis
        if name is not None:
            p["name"] = name
        if body_name is not None:
            p["body_name"] = body_name
        if targets is not None:
            p["targets"] = targets
        return self.cmd("solid.cylinder", p)

    def cone(
        self,
        height: Any,
        *,
        radius: Any | None = None,
        diameter: Any | None = None,
        top_radius: Any | None = None,
        top_diameter: Any | None = None,
        base: list[Any] | None = None,
        axis: list[Any] | str | None = None,
        operation: str = "new",
        name: str | None = None,
        body_name: str | None = None,
        targets: list[str] | None = None,
    ) -> "PartBuilder":
        p: dict[str, Any] = {"height": height, "operation": operation}
        if radius is not None:
            p["radius"] = radius
        if diameter is not None:
            p["diameter"] = diameter
        if top_radius is not None:
            p["top_radius"] = top_radius
        if top_diameter is not None:
            p["top_diameter"] = top_diameter
        if base is not None:
            p["base"] = base
        if axis is not None:
            p["axis"] = axis
        if name is not None:
            p["name"] = name
        if body_name is not None:
            p["body_name"] = body_name
        if targets is not None:
            p["targets"] = targets
        return self.cmd("solid.cone", p)

    def sketch(
        self,
        plane: str | dict[str, Any] = "XY",
        *,
        offset: Any | None = None,
        name: str | None = None,
    ) -> "PartBuilder":
        p: dict[str, Any] = {"plane": plane}
        if offset is not None:
            p["offset"] = offset
        if name is not None:
            p["name"] = name
        return self.cmd("sketch.create", p)

    def finish_sketch(self) -> "PartBuilder":
        return self.cmd("sketch.finish", {})

    def polyline(self, points: list[list[Any]], *, closed: bool = True) -> "PartBuilder":
        return self.cmd("sketch.line", {"points": points, "closed": closed})

    def circle(self, center: list[Any], radius: Any | None = None, *, diameter: Any | None = None) -> "PartBuilder":
        p: dict[str, Any] = {"center": center}
        if diameter is not None:
            p["radius"] = diameter / 2 if isinstance(diameter, (int, float)) else f"({diameter})/2"
        elif radius is not None:
            p["radius"] = radius
        return self.cmd("sketch.circle.center", p)

    def rect_center(self, center: list[Any], corner: list[Any], **kw: Any) -> "PartBuilder":
        p: dict[str, Any] = {"center": center, "corner": corner, **kw}
        return self.cmd("sketch.rectangle.center", p)

    def rect_two_point(self, p0: list[Any], p1: list[Any], **kw: Any) -> "PartBuilder":
        p: dict[str, Any] = {"p0": p0, "p1": p1, **kw}
        return self.cmd("sketch.rectangle.two_point", p)

    def rect_rounded(self, p0: list[Any], p1: list[Any], radius: Any, **kw: Any) -> "PartBuilder":
        p: dict[str, Any] = {"p0": p0, "p1": p1, "radius": radius, **kw}
        return self.cmd("sketch.rectangle.rounded", p)

    def slot_c2c(self, p0: list[Any], p1: list[Any], width: Any) -> "PartBuilder":
        return self.cmd("sketch.slot.center_to_center", {"p0": p0, "p1": p1, "width": width})

    def slot_overall(self, p0: list[Any], p1: list[Any], width: Any) -> "PartBuilder":
        return self.cmd("sketch.slot.overall", {"p0": p0, "p1": p1, "width": width})

    def draw_dim(self, command: str, params: dict[str, Any], dimensions: dict[str, Any]) -> "PartBuilder":
        return self.cmd("sketch.draw.dimensioned", {"command": command, "params": params, "dimensions": dimensions})

    def extrude(
        self,
        distance: Any,
        *,
        operation: str = "new",
        direction: str = "positive",
        sketch: str | None = None,
        profiles: list[Any] | None = None,
        start_offset: Any | None = None,
        through_all: bool = False,
        name: str | None = None,
        body_name: str | None = None,
        targets: list[str] | None = None,
    ) -> "PartBuilder":
        p: dict[str, Any] = {"operation": operation, "direction": direction}
        if through_all:
            p["through_all"] = True
        else:
            p["distance"] = distance
        if sketch is not None:
            p["sketch"] = sketch
        if profiles is not None:
            p["profiles"] = profiles
        if start_offset is not None:
            p["start_offset"] = start_offset
        if name is not None:
            p["name"] = name
        if body_name is not None:
            p["body_name"] = body_name
        if targets is not None:
            p["targets"] = targets
        return self.cmd("solid.extrude", p)

    def hole(self, **params: Any) -> "PartBuilder":
        return self.cmd("solid.hole", params)

    def fillet(
        self,
        edges: list[Any],
        radius: Any,
        *,
        body: str | None = None,
        name: str | None = None,
    ) -> "PartBuilder":
        p: dict[str, Any] = {"edges": edges, "radius": radius}
        if body is not None:
            p["body"] = body
        if name is not None:
            p["name"] = name
        return self.cmd("solid.fillet", p)

    def chamfer(
        self,
        edges: list[Any],
        distance: Any,
        *,
        body: str | None = None,
        name: str | None = None,
    ) -> "PartBuilder":
        p: dict[str, Any] = {"edges": edges, "distance": distance}
        if body is not None:
            p["body"] = body
        if name is not None:
            p["name"] = name
        return self.cmd("solid.chamfer", p)

    def shell(
        self,
        faces: list[Any],
        thickness: Any,
        *,
        body: str | None = None,
        name: str | None = None,
    ) -> "PartBuilder":
        p: dict[str, Any] = {"faces": faces, "thickness": thickness}
        if body is not None:
            p["body"] = body
        if name is not None:
            p["name"] = name
        return self.cmd("solid.shell", p)

    def combine(
        self,
        target: str,
        tools: list[str],
        *,
        operation: str = "join",
        keep_tools: bool = False,
        name: str | None = None,
    ) -> "PartBuilder":
        p: dict[str, Any] = {
            "target": target,
            "tools": tools,
            "operation": operation,
            "keep_tools": keep_tools,
        }
        if name is not None:
            p["name"] = name
        return self.cmd("solid.combine", p)

    def mirror(
        self,
        plane: Any,
        *,
        features: list[str] | None = None,
        bodies: list[str] | None = None,
        combine: bool = False,
        name: str | None = None,
    ) -> "PartBuilder":
        p: dict[str, Any] = {"plane": plane, "combine": combine}
        if features is not None:
            p["features"] = features
        if bodies is not None:
            p["bodies"] = bodies
        if name is not None:
            p["name"] = name
        return self.cmd("solid.mirror", p)

    def pattern_circ(
        self,
        axis: Any,
        count: Any,
        *,
        features: list[str] | None = None,
        bodies: list[str] | None = None,
        angle: Any | None = None,
        name: str | None = None,
    ) -> "PartBuilder":
        p: dict[str, Any] = {"axis": axis, "count": count}
        if features is not None:
            p["features"] = features
        if bodies is not None:
            p["bodies"] = bodies
        if angle is not None:
            p["angle"] = angle
        if name is not None:
            p["name"] = name
        return self.cmd("solid.pattern.circular", p)

    def pattern_rect(self, **params: Any) -> "PartBuilder":
        return self.cmd("solid.pattern.rectangular", params)

    def rename(self, body: str, name: str) -> "PartBuilder":
        return self.cmd("body.rename", {"body": body, "name": name})

    def print_face(self, body: str, point: list[float]) -> "PartBuilder":
        return self.cmd("body.print_face", {"body": body, "point": point})

    def appearance(
        self,
        bodies: list[str],
        color: str,
        *,
        opacity: float = 1.0,
        pbr: dict[str, float] | None = None,
    ) -> "PartBuilder":
        p: dict[str, Any] = {"bodies": bodies, "color": color, "opacity": opacity}
        if pbr is not None:
            p["pbr"] = pbr
        return self.cmd("appearance.assign", p)

    def to_dict(self) -> dict[str, Any]:
        return {"commands": self.commands}

    def build(
        self,
        save_path: str | Path,
        *,
        export_step: str | Path | None = None,
        export_stl: str | Path | None = None,
        param_check: str = "warn",
        validation: str = "each_feature",
    ) -> dict[str, Any]:
        save_path = Path(save_path)
        save_path.parent.mkdir(parents=True, exist_ok=True)
        args = [
            "run",
            "-",
            "--save",
            str(save_path),
            "--param-check",
            param_check,
            "--validation",
            validation,
        ]
        if export_step is not None:
            Path(export_step).parent.mkdir(parents=True, exist_ok=True)
            args.extend(["--out", str(export_step)])
        if export_stl is not None:
            Path(export_stl).parent.mkdir(parents=True, exist_ok=True)
            args.extend(["--out", str(export_stl)])
        proc = run_cli(args, stdin_json=self.to_dict())
        return json.loads(proc.stdout)


def eval_design(
    path: str | Path,
    *,
    params: dict[str, str] | None = None,
) -> dict[str, Any]:
    args = ["eval", str(path)]
    if params:
        for k, v in params.items():
            args.extend(["--param", f"{k}={v}"])
    proc = run_cli(args)
    return json.loads(proc.stdout)


def inspect_holes(path: str | Path, body: str | None = None) -> dict[str, Any]:
    payload = {"body": body} if body else {}
    proc = run_cli(["exec", "--in", str(path), "inspect.holes", json.dumps(payload)])
    return json.loads(proc.stdout)


def compare_with_step(
    sc_path: str | Path,
    ref_step_path: str | Path,
    *,
    tolerance: float = 0.25,
    spacing: float = 1.0,
    measure_regions: bool = False,
) -> dict[str, Any]:
    """Compare a rebuilt .sc part against its reference STEP file using inspect.compare."""
    eval_rebuilt = eval_design(sc_path)
    if len(eval_rebuilt.get("bodies", [])) != 1:
        raise RuntimeError(f"Expected 1 body in {sc_path}, found {len(eval_rebuilt.get('bodies', []))}")
    rebuilt_body = eval_rebuilt["bodies"][0]["name"]

    script = {
        "commands": [
            {"command": "file.insert_step", "params": {"path": str(ref_step_path)}},
            {"command": "inspect.measure", "params": {}},
        ]
    }
    proc = run_cli(["run", "--in", str(sc_path), "-", "--results"], stdin_json=script)
    res = json.loads(proc.stdout)
    res_list = res["results"] if isinstance(res, dict) and "results" in res else res
    measure_res = res_list[-1]
    bodies = [b["name"] for b in measure_res.get("bodies", [])]
    ref_bodies = [b for b in bodies if b != rebuilt_body]
    if not ref_bodies:
        raise RuntimeError(f"No reference body found after inserting {ref_step_path}")
    ref_body = ref_bodies[0]

    cmp_script = {
        "commands": [
            {"command": "file.insert_step", "params": {"path": str(ref_step_path)}},
            {
                "command": "inspect.compare",
                "params": {
                    "a": rebuilt_body,
                    "b": ref_body,
                    "tolerance": tolerance,
                    "spacing": spacing,
                    "measure_regions": measure_regions,
                },
            },
        ]
    }
    proc2 = run_cli(["run", "--in", str(sc_path), "-", "--results"], stdin_json=cmp_script)
    res2 = json.loads(proc2.stdout)
    res2_list = res2["results"] if isinstance(res2, dict) and "results" in res2 else res2
    return res2_list[-1]


def take_snapshot(
    path: str | Path,
    out_png: str | Path,
    *,
    view: str = "iso",
    width: int = 640,
    height: int = 480,
) -> None:
    out_png = Path(out_png)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    run_cli([
        "snapshot",
        "--in",
        str(path),
        "--out",
        str(out_png),
        "--view",
        view,
        "--width",
        str(width),
        "--height",
        str(height),
    ])


def standard_cli_main(
    builder_fn,
    default_out: Path,
    ref_step: Path | None = None,
    param_tests: list[dict[str, str]] | None = None,
) -> None:
    """Standard CLI entrypoint for every part script."""
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--save", type=Path, default=default_out)
    ap.add_argument("--dump-json", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--snapshot", type=Path, default=None)
    args = ap.parse_args()

    pb: PartBuilder = builder_fn()
    if args.dump_json:
        print(json.dumps(pb.to_dict(), indent=2))
        return

    res = pb.build(args.save)
    bodies = res.get("bodies", [])
    b0 = bodies[0] if bodies else {}
    mn, mx = b0.get("bbox", {}).get("min", [0, 0, 0]), b0.get("bbox", {}).get("max", [0, 0, 0])
    sz = [round(mx[i] - mn[i], 2) for i in range(3)]
    print(
        f"[OK] {pb.name} -> {args.save} | bodies={len(bodies)} "
        f"size={sz} vol={b0.get('volume_mm3', 0):.1f} mm3 closed={b0.get('closed')}"
    )

    if args.verify:
        if param_tests:
            for pt in param_tests:
                ev = eval_design(args.save, params=pt)
                errs = [t for t in ev.get("timeline", []) if t.get("error")]
                if errs:
                    raise RuntimeError(f"Param rebuild failed for {pt}: {errs}")
                print(f"  [PARAM OK] {pt} -> vol={ev['total']['volume_mm3']:.1f} mm3")
        if ref_step and ref_step.exists():
            cmp = compare_with_step(args.save, ref_step)
            summary = {
                "identical": cmp.get("identical"),
                "max_mm": (cmp.get("deviation") or {}).get("max_mm"),
                "a_vol": (cmp.get("a") or {}).get("volume_mm3"),
                "b_vol": (cmp.get("b") or {}).get("volume_mm3"),
            }
            print(f"  [COMPARE] {json.dumps(summary)}")

    if args.snapshot:
        take_snapshot(args.save, args.snapshot)
