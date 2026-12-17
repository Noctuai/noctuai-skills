#!/usr/bin/env python3
"""Validate a Noctuai declarative cameras.yaml file before applying via CLI or Ansible."""

from __future__ import annotations

import sys
from pathlib import Path
import yaml

VALID_PRESETS = {
    "industrial_hall",
    "high_steam",
    "road_tunnel",
    "outdoor_wildfire",
    "flare_stack",
    "hse_ppe_compliance",
    "hse_fall_safety",
    "care_home",
    "perimeter_intrusion",
    "custom_prompt",
    "photo_inspection",
}


def validate(path: Path) -> int:
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict) or not isinstance(doc.get("cameras"), list):
        print("ERROR: Top-level YAML must contain a 'cameras' list.", file=sys.stderr)
        return 1
    errors: list[str] = []
    for idx, cam in enumerate(doc["cameras"], start=1):
        name = cam.get("name", f"camera#{idx}")
        rtsp = str(cam.get("rtspUrl", ""))
        preset = str(cam.get("preset", ""))
        if not (rtsp.startswith("rtsp://") or rtsp.startswith("rtsps://")):
            errors.append(f"[{name}] rtspUrl must start with rtsp:// or rtsps://")
        if preset not in VALID_PRESETS:
            errors.append(f"[{name}] unknown preset '{preset}' (allowed: {sorted(VALID_PRESETS)})")
        roi = cam.get("roi")
        if roi is not None:
            if not (isinstance(roi, list) and len(roi) == 4 and all(0.0 <= float(v) <= 1.0 for v in roi)):
                errors.append(f"[{name}] roi must be [x1, y1, x2, y2] normalized within 0.0..1.0")
        for poly_idx, poly in enumerate(cam.get("exclusionZones", []) or []):
            if not (isinstance(poly, list) and 3 <= len(poly) <= 14):
                errors.append(f"[{name}] exclusionZones[{poly_idx}] must have 3..14 [x, y] vertices")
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
