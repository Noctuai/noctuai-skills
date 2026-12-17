#!/usr/bin/env python3
"""Validate Noctuai bridges-mapping.yaml for duplicate Bosch BVMS Virtual Inputs or Modbus TCP coils."""

from __future__ import annotations

import sys
from pathlib import Path
import yaml


def validate(path: Path) -> int:
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict) or doc.get("schema") != "noctuai.bridges.mapping.v2":
        print("ERROR: Expected 'schema: noctuai.bridges.mapping.v2'", file=sys.stderr)
        return 1
    sup = doc.get("supervision", {}) or {}
    fault_vi = int(sup.get("bvmsFaultVirtualInput", 99))
    reserved_coils = {
        int(sup.get("modbus", {}).get("watchdogCoil", 1)),
        int(sup.get("modbus", {}).get("maintenanceMuteCoil", 2)),
        int(sup.get("modbus", {}).get("degradedFaultCoil", 3)),
    }
    seen_vi: dict[int, str] = {fault_vi: "supervision.bvmsFaultVirtualInput"}
    seen_coil: dict[int, str] = {c: "supervision.modbus" for c in reserved_coils}
    errors: list[str] = []

    for idx, m in enumerate(doc.get("mappings", []) or [], start=1):
        key = f"{m.get('cameraId')}:{m.get('analytic')}:{m.get('subZone', '*')}"
        vi = m.get("bvmsVirtualInput")
        if vi is not None:
            vi_int = int(vi)
            if not (1 <= vi_int <= 256):
                errors.append(f"[{key}] bvmsVirtualInput {vi_int} outside 1..256")
            elif vi_int in seen_vi:
                errors.append(f"[{key}] duplicate bvmsVirtualInput {vi_int} (already used by {seen_vi[vi_int]})")
            else:
                seen_vi[vi_int] = key
        coil = m.get("modbusCoil")
        if coil is not None:
            c_int = int(coil)
            if not (11 <= c_int <= 138):
                errors.append(f"[{key}] modbusCoil {c_int} outside alarm range 11..138")
            elif c_int in seen_coil:
                errors.append(f"[{key}] duplicate modbusCoil {c_int} (already used by {seen_coil[c_int]})")
            else:
                seen_coil[c_int] = key

    if errors:
        for e in errors:
            print("ERROR:", e, file=sys.stderr)
        return 1
    print(f"OK: validated {len(doc.get('mappings', []))} pinout mapping(s) in {path} (0 coil/Virtual Input collisions)")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 validate_bridges_mapping.py <bridges-mapping.yaml>", file=sys.stderr)
        sys.exit(2)
    sys.exit(validate(Path(sys.argv[1])))
