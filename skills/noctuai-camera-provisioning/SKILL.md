---
name: noctuai-camera-provisioning
description: Provision, validate, and tune RTSP IP camera fleets on Noctuai using declarative cameras.yaml files, REST API v2 (/api/v2/cameras), 11 domain presets, polygon exclusion zones, and sub-zone hot-work mutes.
---

# Noctuai Camera Fleet Provisioning Skill

Use this skill when onboarding RTSP/ONVIF cameras from Axis, Bosch, Hanwha, Dahua, Hikvision, Mobotix, or NVR dual-streams onto Noctuai.

## 1. Choosing the Right Domain Preset (`11` Built-In Presets)

| Preset ID | Target Environment | Recommended Mounting & Notes |
| :--- | :--- | :--- |
| `industrial_hall` | High-bay warehouses, manufacturing, logistics (`8–25 m` roofs) | Mount `4.5–9.0 m` below roof thermal cushion (or `10–16 m` crane columns tilted `15–35°` down; `>= 25–35 px/m`) |
| `high_steam` | Plastics extruders, paper mills, wash bays with condensing steam | Keeps full machine zone armed using temporal vapor-dissipation filtering |
| `road_tunnel` | Highway & rail tunnels (`50–120 m` spacing, `1080p @ 3.2 FPS`) | `45–50` streams per RTX A4500 / L4; immune to wet-asphalt glare & amber strobes |
| `outdoor_wildfire` | Recycling yards, timber depots, solar PV farms, forest perimeters | Fixed or PTZ preset tours; separates rising smoke from low clouds |
| `flare_stack` | Oil & gas flare pilot flame & visible smoke (US EPA Method 22) | Continuous pilot presence + smoke duration telemetry over MQTT v2 |
| `hse_ppe_compliance` | Loading docks, crane bays, plant gates (`2.8–4.5 m` mount) | Hardhat & hi-vis vest verification with zero facial biometrics (GDPR / EU AI Act) |
| `hse_fall_safety` | Pump rooms, switchgear corridors, lone-worker bays (`2.8–4.5 m`) | Posture-time latch separates technician kneeling from actual collapse |
| `care_home` | Hospitals, senior care & clinical rooms (incl. `1:1` overhead Fisheye) | Pair with polygon `exclusionZones` over beds/sofas for zero sleep false alarms |
| `perimeter_intrusion` | Substations, rail sidings, fenced yards, robotic cell cages | Supports polygon zones, directional `A -> B` tripwires & dwell time (`> X s`) |
| `custom_prompt` | Bespoke facility hazards defined in plain text | Runs 100% locally on the shared GPU vision-language worker (`0` cloud calls) |
| `photo_inspection` | Triggered MES/ERP quality & electrical cabinet OCR/QR checks | Synchronous `POST /api/v2/inspect-image` (`<= 8 MiB` JPEG/PNG) |

## 2. Declarative `cameras.yaml` Fleet Sync

Validate your YAML first with `python3 scripts/validate_cameras_yaml.py cameras.yaml`, then apply idempotently:

```bash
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

  - name: "Forklift Dock Gate B"
    rtspUrl: "rtsp://10.20.4.14:554/Streaming/Channels/102"
    preset: "hse_ppe_compliance"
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
