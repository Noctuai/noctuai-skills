#!/usr/bin/env python3
"""Validate a Noctuai v2.2.0 declarative cameras.yaml file before applying via CLI or Ansible."""

from __future__ import annotations

import sys
from pathlib import Path
import yaml

CANONICAL_PRESETS = {
    "industrial_hall",
    "high_steam",
    "waste_recycling",
    "outdoor_pv",
    "road_tunnel",
    "wildfire_forest",
    "flare_stack",
    "perimeter_intruder",
    "hse_ppe_compliance",
    "hse_fall_safety",
    "care_home",
    "spatial_line_dwell",
    "custom_ai_prompt",
}

PRESET_ALIASES = {
    "custom_prompt": "custom_ai_prompt",
    "ev_parking": "road_tunnel",
    "forest_horizon": "wildfire_forest",
    "forestry_watchtower": "wildfire_forest",
    "outdoor_wildfire": "outdoor_pv",
    "perimeter_intrusion": "perimeter_intruder",
    "photo_inspection": "spatial_line_dwell",
    "sorting_plant": "waste_recycling",
    "underground_parking": "road_tunnel",
    "waste_bunker": "waste_recycling",
    "waste_landfill": "waste_recycling",
}

VALID_PRESETS = CANONICAL_PRESETS | set(PRESET_ALIASES.keys())
VALID_PROMPT_CONDITIONS = {"presence", "absence", "count_gt"}


def _validate_polygon(poly: object, label: str, errors: list[str]) -> None:
    if not (isinstance(poly, list) and 3 <= len(poly) <= 14):
        errors.append(f"{label} must have 3..14 [x, y] vertices")
        return
    for pt_idx, pt in enumerate(poly):
        if not (isinstance(pt, list) and len(pt) == 2):
            errors.append(f"{label}[{pt_idx}] must be a [x, y] pair")
            continue
        try:
            x, y = float(pt[0]), float(pt[1])
        except (TypeError, ValueError):
            errors.append(f"{label}[{pt_idx}] coordinates must be numeric")
            continue
        if not (0.0 <= x <= 1.0 and 0.0 <= y <= 1.0):
            errors.append(f"{label}[{pt_idx}] coordinates [{x}, {y}] outside normalized 0.0..1.0")


def validate(path: Path) -> int:
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict) or not isinstance(doc.get("cameras"), list):
        print("ERROR: Top-level YAML must contain a 'cameras' list.", file=sys.stderr)
        return 1
    errors: list[str] = []
    warnings: list[str] = []
    for idx, cam in enumerate(doc["cameras"], start=1):
        if not isinstance(cam, dict):
            errors.append(f"[camera#{idx}] entry must be a YAML mapping")
            continue
        name = str(cam.get("name", f"camera#{idx}"))
        rtsp = str(cam.get("rtspUrl", ""))
        preset = str(cam.get("preset", ""))
        if not (rtsp.startswith("rtsp://") or rtsp.startswith("rtsps://")):
            errors.append(f"[{name}] rtspUrl must start with rtsp:// or rtsps://")
        if preset not in VALID_PRESETS:
            errors.append(
                f"[{name}] unknown preset '{preset}' (canonical v2.2.0 presets: {sorted(CANONICAL_PRESETS)})"
            )
        elif preset in PRESET_ALIASES:
            warnings.append(
                f"[{name}] preset alias '{preset}' resolves to canonical '{PRESET_ALIASES[preset]}'"
            )
        roi = cam.get("roi")
        if roi is not None:
            if not (isinstance(roi, list) and len(roi) == 4):
                errors.append(f"[{name}] roi must be [x1, y1, x2, y2] normalized within 0.0..1.0")
            else:
                try:
                    x1, y1, x2, y2 = (float(v) for v in roi)
                    if not (0.0 <= x1 < x2 <= 1.0 and 0.0 <= y1 < y2 <= 1.0):
                        errors.append(f"[{name}] roi [{x1}, {y1}, {x2}, {y2}] must satisfy 0.0 <= x1 < x2 <= 1.0 and 0.0 <= y1 < y2 <= 1.0")
                except (TypeError, ValueError):
                    errors.append(f"[{name}] roi entries must be numeric")
        excl = cam.get("exclusionZones", []) or []
        if not isinstance(excl, list) or len(excl) > 8:
            errors.append(f"[{name}] exclusionZones must be a list of at most 8 polygons")
        else:
            for poly_idx, poly in enumerate(excl):
                _validate_polygon(poly, f"[{name}] exclusionZones[{poly_idx}]", errors)
        sub_zones = cam.get("subZones", []) or []
        if not isinstance(sub_zones, list):
            errors.append(f"[{name}] subZones must be a list of {{id, polygon}} objects")
        else:
            seen_sz: set[str] = set()
            for sz_idx, sz in enumerate(sub_zones):
                if not isinstance(sz, dict) or not str(sz.get("id", "")).strip():
                    errors.append(f"[{name}] subZones[{sz_idx}] requires a non-empty 'id'")
                    continue
                sz_id = str(sz["id"]).strip()
                if sz_id in seen_sz:
                    errors.append(f"[{name}] duplicate subZone id '{sz_id}'")
                seen_sz.add(sz_id)
                _validate_polygon(sz.get("polygon"), f"[{name}] subZones[{sz_id}].polygon", errors)
        cpr = cam.get("customPromptRule")
        if cpr is not None:
            if not isinstance(cpr, dict) or not str(cpr.get("prompt", "")).strip():
                errors.append(f"[{name}] customPromptRule requires a non-empty 'prompt'")
            else:
                cond = str(cpr.get("conditionType", "presence"))
                if cond not in VALID_PROMPT_CONDITIONS:
                    errors.append(
                        f"[{name}] customPromptRule.conditionType '{cond}' must be one of {sorted(VALID_PROMPT_CONDITIONS)}"
                    )
    for w in warnings:
        print("NOTE:", w, file=sys.stderr)
    if errors:
        for e in errors:
            print("ERROR:", e, file=sys.stderr)
        return 1
    print(f"OK: validated {len(doc['cameras'])} camera definition(s) in {path}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 validate_cameras_yaml.py <cameras.yaml>", file=sys.stderr)
        sys.exit(2)
    sys.exit(validate(Path(sys.argv[1])))
