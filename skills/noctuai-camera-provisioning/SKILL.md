---
name: noctuai-camera-provisioning
description: Provision, validate, and tune RTSP IP camera fleets on Noctuai v2.2.0 using declarative cameras.yaml files, all 13 domain presets (plus transparent aliases), polygon exclusion zones, and sub-zone hot-work mutes.
---

# Noctuai Camera Fleet Provisioning Skill (`v2.2.0`)

Use this skill when onboarding RTSP/ONVIF cameras from Axis, Bosch, Hanwha, Dahua, Hikvision, Mobotix, or NVR dual-streams onto Noctuai.

## 1. Choosing the Right Domain Preset (`13` Canonical Presets)

Fire and flare presets are grouped into **Industrial Core** (`industrial_hall`, `high_steam`, `waste_recycling`, `outdoor_pv`) and **Critical Infrastructure** (`road_tunnel`, `wildfire_forest`, `flare_stack`), allowing at most one active fire/flare preset per stream, freely combinable with safety, perimeter, and prompt presets.

| Preset ID | Commercial Tier / Group | Target Environment & Mounting Guidance |
| :--- | :--- | :--- |
| `industrial_hall` | Industrial Core | High-bay warehouses, manufacturing, logistics (`8–25 m` roofs; mount `4.5–9.0 m` below thermal cushion or `10–16 m` crane columns angled `15–35°` down; `>= 25–35 px/m`) |
| `high_steam` | Industrial Core | Plastics extruders, paper mills, wash bays with condensing steam (temporal vapor-dissipation filtering keeps full machine zone armed) |
| `waste_recycling` | Industrial Core | Waste bunkers, sorting halls, RDF/recycling yards (`>= 4 MP` / `1080p`; handles dust & mobile machinery) |
| `outdoor_pv` | Industrial Core | Solar PV farms, timber yards, outdoor storage lots (`20–400 m`; alias: `outdoor_wildfire`) |
| `road_tunnel` | Critical Infrastructure | Highway & rail tunnels (`50–120 m` spacing, `1080p @ 3.2 FPS`; up to `48` 2-stage / `42` 3-stage streams per L4; aliases: `ev_parking`, `underground_parking`) |
| `wildfire_forest` | Critical Infrastructure | Long-range forestry watchtowers (`1–15 km`; supports `live_5fps` or `timelapse_30_60s` cadence, mast stabilization & PTZ slew blanking; aliases: `forest_horizon`, `forestry_watchtower`) |
| `flare_stack` | Critical Infrastructure | Oil & gas flare pilot flame & visible smoke (US EPA Method 22 & EU 2024/1787; `1 Hz` Core 8 telemetry & Modbus `40601..40611`) |
| `hse_ppe_compliance` | Safety & Prompt | Loading docks, crane bays, plant gates (`2.8–4.5 m` mount, `< 20–25 m`; hardhat & hi-vis vest with zero facial biometrics) |
| `hse_fall_safety` | Safety & Prompt | Pump rooms, switchgear corridors, lone-worker bays (`2.8–4.5 m` mount; posture-time latch separates kneeling from collapse) |
| `care_home` | Safety & Prompt | Hospitals, senior care & clinical rooms (incl. `1:1` overhead Fisheye; pair with `exclusionZones` over beds/sofas) |
| `perimeter_intruder` | Safety & Prompt | Substations, rail sidings, fenced yards, robotic cell cages (alias: `perimeter_intrusion`) |
| `spatial_line_dwell` | Safety & Prompt | Directional `A -> B` tripwires, wrong-way lines, zone dwell (`> X s`), and triggered MES/ERP photo inspection (alias: `photo_inspection`) |
| `custom_ai_prompt` | Safety & Prompt | Bespoke facility hazards defined in plain text (`presence` / `absence` / `count_gt`; runs 100% locally on `>= 16 GB` GPU with `--stage3 on`; alias: `custom_prompt`) |

*(Transparent backwards-compatible aliases accepted by both `nct-vision-engine` and `validate_cameras_yaml.py`: `outdoor_wildfire -> outdoor_pv`, `perimeter_intrusion -> perimeter_intruder`, `custom_prompt -> custom_ai_prompt`, `photo_inspection -> spatial_line_dwell`, `waste_landfill` / `waste_bunker` / `sorting_plant -> waste_recycling`, `forest_horizon` / `forestry_watchtower -> wildfire_forest`, `ev_parking` / `underground_parking -> road_tunnel`.)*

## 2. Declarative `cameras.yaml` Fleet Sync

Validate your YAML offline first with `python3 scripts/validate_cameras_yaml.py cameras.yaml`, then apply idempotently:

```bash
python3 scripts/validate_cameras_yaml.py cameras.yaml
nct-vision-engine camera apply cameras.yaml
```

Example `cameras.yaml`:

```yaml
pruneMissing: false
cameras:
  - name: "High-Bay Aisle 04 North"
    rtspUrl: "rtsp://10.20.4.11:554/Streaming/Channels/101"
    preset: "industrial_hall"
    externalStreamId: "a1100001-4b20-4c9a-9f10-000000000001" # Milestone Camera GUID
    roi: [0.02, 0.05, 0.98, 0.95]
    subZones:
      - id: "weld-bay-a"
        polygon: [[0.12, 0.40], [0.36, 0.40], [0.36, 0.82], [0.12, 0.82]]

  - name: "Extruder Line 02 (5 MP 4:3)"
    rtspUrl: "rtsp://10.20.4.12:554/stream1"
    preset: "high_steam"
    roi: [0.0, 0.0, 1.0, 1.0]

  - name: "Forestry Watchtower Sector North"
    rtspUrl: "rtsp://10.20.9.10:554/live"
    preset: "wildfire_forest"
    roi: [0.0, 0.08, 1.0, 0.78]

  - name: "Forklift Dock Gate B"
    rtspUrl: "rtsp://10.20.4.14:554/Streaming/Channels/102"
    preset: "custom_ai_prompt"
    overlayMode: "alarms_only"
    vlmGateEnabled: true
    customPromptRule:
      prompt: "forklift or pallet blocking green emergency exit door"
      conditionType: "presence"
      threshold: 0.72
      vlmBackend: "auto"
```

## 3. Polygon Sub-Zone Hot-Work Mute (Zero Full-Hall Blindness)

During authorized welding or cutting, mute **only** the affected sub-zone polygon so the rest of the `60–90 m` camera view stays armed:

```bash
nct-vision-engine camera update cam-01 --mute-zone weld-bay-a --mute-minutes 120
```
