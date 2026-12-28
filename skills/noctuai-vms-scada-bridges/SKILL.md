---
name: noctuai-vms-scada-bridges
description: Configure and validate Noctuai v2.2.0 integrations with Milestone XProtect (:9090 Analytics Events & MIP REST), Bosch BVMS (OPC UA :4840 / SDK :5322 & Virtual Inputs 1..512), Genetec WebSDK, Dual-Tier SCADA MQTT v2 (TLS/mTLS :8883), and PLC Modbus TCP (:1502, Coils 00011..00522) using bridges-mapping.yaml.
---

# Noctuai VMS & Industrial SCADA Bridges Skill (`v2.2.0`)

Use this skill when preparing FAT/SAT I/O matrices, wiring control-room VMS walls, or connecting Siemens S7, Schneider Modicon, WinCC OA, Advantech `ADAM-6060`, or Moxa `ioLogik` Modbus TCP endpoints.

## 1. Architectural Invariants (Verify Before Commissioning)

1. **MQTT TLS/mTLS `:8883` Only:** Cleartext `:1883` is disabled. Subscribe SCADA historians and PLC gateways to Tier-1 `noctuai/v2/events/<camera_id>/<analytic>` (`noctuai.mqtt.event.v2`, unconditional `ACTIVE -> CLEARED` lifecycle) using `--cafile ./certs/ca.crt --cert ./certs/client.crt --key ./certs/client.key`.
2. **VMS Bounding-Box Boundary:** Milestone XProtect and Bosch BVMS receive event triggers, `<ObjectList>` coordinates, and signed `HTTPS :8443/api/v2/events/{id}/snapshot.jpg?sig=<HMAC_24H>` annotated JPEG bookmarks (`0` client MIP plugins required). Live 25 FPS `ONVIF Profile M` tile overlays are intentionally not streamed; real-time overlays render in the Noctuai Web Video Wall.
3. **Bosch BVMS Protocol Modes:** Choose `BVMS_PROTOCOL=opcua` (Linux-native OPC UA client `:4840`, requires Bosch `MBV-XOPC` / BIS OPC license; `VI 11..511` for up to 501 sequential zones + `VI 512` reserved for Fault) or `BVMS_PROTOCOL=bvms_sdk` (Windows `.NET 8` + BVMS SDK `:5322` relay, `0` `MBV-XOPC` licenses required).
4. **Non-Domain Windows VMS Workstations:** Import `./certs/ca.crt` once on standalone Smart Client / BVMS Operator Client workstations so `:8443` snapshot bookmarks render without TLS warnings:
   ```powershell
   certutil.exe -addstore -f "Root" C:\Temp\noctuai-ca.crt
   ```

## 2. Standard Modbus TCP Register & Coil Map (`:1502` PLC Server or `client_coils`)

| Register / Coil | Function | Failsafe / Behavior |
| :--- | :--- | :--- |
| Coil `00001` (`WATCHDOG_COIL`) | System Liveness Heartbeat | Toggles `1000 ms` pulse; drops to `0` failsafe on `10 s` LWT timeout (`NCT_MODBUS_STANDBY_WATCHDOG_ZERO=true` in Active-Active HA) |
| Coil `00002` (`MAINTENANCE_MUTE_COIL`) | Hot-Work / Bore-Wash Inhibit | `1` while any sub-zone or camera maintenance mute is active |
| Coil `00003` (`DEGRADED_COIL`) | Stream Loss / Optical Blindness | `1` on `STREAM_LOST`, `FRAME_FROZEN`, or `LENS_OCCLUDED` (`> 180 s` low edge entropy) |
| Coils `00011..00522` | Per-Zone Alarm Latch (up to `512` sub-zones) | `1` = `ACTIVE`, `0` = `CLEARED` (suppressed when `maintenanceMuted=true`; supports `requireCrossValidation: true` 2-camera pair coils) |
| Holding Registers `40011..40522` | Per-Zone Confidence | `0..1000` (`0.0%..100.0%`) |
| Holding Registers `40601..40611` | Flare Core 8 Telemetry Block (`flareRegisterBase`) | Non-overlapping `1 Hz` flare combustion, pilot presence, smoke opacity & rolling EPA Method 22 timers |

## 3. Longitudinal Tunnel Chainage Sub-Zones (`bridges-mapping.yaml`)

For `50–120 m` highway tunnel camera spacing, split a single camera into `near` (`0–55 m`) and `far` (`55–115 m`) polygon sub-zones mapped to distinct ventilation/deluge PLC coils (`00011..00522`) and Bosch BVMS Virtual Inputs (`11..511`, Fault Input `512`).

Validate your FAT/SAT pinout file before starting `docker-compose.bridges.yml`:

```bash
python3 scripts/validate_bridges_mapping.py bridges-mapping.yaml
docker compose -f docker-compose.yml -f docker-compose.bridges.yml --profile all-bridges up -d
```
