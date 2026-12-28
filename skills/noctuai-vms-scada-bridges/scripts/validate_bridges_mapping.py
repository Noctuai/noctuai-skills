#!/usr/bin/env python3
"""Validate Noctuai v2.2.0 bridges-mapping.yaml for duplicate Bosch BVMS Virtual Inputs or Modbus TCP coils/registers."""

from __future__ import annotations

import sys
from pathlib import Path
import yaml

BVMS_VI_MIN = 1
BVMS_VI_MAX = 512
FLARE_REG_BLOCK_LEN = 11


def validate(path: Path) -> int:
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict) or doc.get("schema") != "noctuai.bridges.mapping.v2":
        print("ERROR: Expected 'schema: noctuai.bridges.mapping.v2'", file=sys.stderr)
        return 1

    sup = doc.get("supervision", {}) or {}
    modbus_cfg = sup.get("modbus", {}) or {}
    fault_vi = int(sup.get("bvmsFaultVirtualInput", 512))
    zone_coil_start = int(modbus_cfg.get("zoneCoilStart", 11))
    max_zone_coils = int(modbus_cfg.get("maxZoneCoils", 512))
    zone_coil_end = zone_coil_start + max_zone_coils - 1
    flare_reg_base = int(modbus_cfg.get("flareRegisterBase", 40601))
    flare_reg_range = range(flare_reg_base, flare_reg_base + FLARE_REG_BLOCK_LEN)

    errors: list[str] = []
    if not (BVMS_VI_MIN <= fault_vi <= BVMS_VI_MAX):
        errors.append(f"[supervision] bvmsFaultVirtualInput {fault_vi} outside {BVMS_VI_MIN}..{BVMS_VI_MAX}")

    reserved_coils = {
        int(modbus_cfg.get("watchdogCoil", 1)),
        int(modbus_cfg.get("maintenanceMuteCoil", 2)),
        int(modbus_cfg.get("degradedFaultCoil", 3)),
    }
    seen_vi: dict[int, str] = {fault_vi: "supervision.bvmsFaultVirtualInput"}
    seen_coil: dict[int, str] = {c: "supervision.modbus" for c in reserved_coils}
    seen_hreg: dict[int, str] = {}

    for idx, m in enumerate(doc.get("mappings", []) or [], start=1):
        if not isinstance(m, dict):
            errors.append(f"[mapping#{idx}] entry must be a YAML mapping")
            continue
        key = f"{m.get('cameraId')}:{m.get('analytic')}:{m.get('subZone', '*')}"
        vi = m.get("bvmsVirtualInput")
        if vi is not None:
            vi_int = int(vi)
            if not (BVMS_VI_MIN <= vi_int <= BVMS_VI_MAX):
                errors.append(f"[{key}] bvmsVirtualInput {vi_int} outside {BVMS_VI_MIN}..{BVMS_VI_MAX}")
            elif vi_int in seen_vi:
                errors.append(f"[{key}] duplicate bvmsVirtualInput {vi_int} (already used by {seen_vi[vi_int]})")
            else:
                seen_vi[vi_int] = key
        coil = m.get("modbusCoil")
        if coil is not None:
            c_int = int(coil)
            if not (zone_coil_start <= c_int <= zone_coil_end):
                errors.append(f"[{key}] modbusCoil {c_int} outside alarm range {zone_coil_start}..{zone_coil_end}")
            elif c_int in seen_coil:
                errors.append(f"[{key}] duplicate modbusCoil {c_int} (already used by {seen_coil[c_int]})")
            else:
                seen_coil[c_int] = key
        hreg = m.get("holdingRegisterConfidence")
        if hreg is not None:
            h_int = int(hreg)
            min_hreg = 40000 + zone_coil_start
            max_hreg = 40000 + zone_coil_end
            if not (min_hreg <= h_int <= max_hreg):
                errors.append(f"[{key}] holdingRegisterConfidence {h_int} outside {min_hreg}..{max_hreg}")
            elif h_int in flare_reg_range:
                errors.append(
                    f"[{key}] holdingRegisterConfidence {h_int} overlaps Flare Core 8 block {flare_reg_base}..{flare_reg_base + FLARE_REG_BLOCK_LEN - 1}"
                )
            elif h_int in seen_hreg:
                errors.append(f"[{key}] duplicate holdingRegisterConfidence {h_int} (already used by {seen_hreg[h_int]})")
            else:
                seen_hreg[h_int] = key

    if errors:
        for e in errors:
            print("ERROR:", e, file=sys.stderr)
        return 1
    print(f"OK: validated {len(doc.get('mappings', []))} pinout mapping(s) in {path} (0 coil/register/Virtual Input collisions)")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 validate_bridges_mapping.py <bridges-mapping.yaml>", file=sys.stderr)
        sys.exit(2)
    sys.exit(validate(Path(sys.argv[1])))
