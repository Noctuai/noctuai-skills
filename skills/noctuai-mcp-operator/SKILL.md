---
name: noctuai-mcp-operator
description: Connect to and operate an on-premise Noctuai v2.2.0 video analytics server via its built-in Model Context Protocol (MCP) server (/api/v2/mcp Streamable HTTP or CLI stdio bridge) across all 11 RBAC-scoped tools. Use when auditing GPU/disk/stream health, inspecting flare telemetry, generating EHS shift handover reports, dry-running plain-text prompt rules, or triaging CCTV detections.
---

# Noctuai MCP Operator Skill (`v2.2.0`)

Operate a deployed **Noctuai** on-premise appliance safely across its **11 RBAC-scoped MCP tools**, **4 resources**, and **2 operational prompts**.

## 1. Prerequisites & Connection Modes

The built-in MCP server (`POST https://<NOCTUAI_HOST>:8443/api/v2/mcp`) is **disabled by default** on fresh installations. An administrator must opt in under **Settings -> REST API & MCP** and mint a role-scoped API key (`nct_ak_...` with `read_only` or `admin` role).

> **OT / GDPR Data-Sovereignty Rule:** In industrial and critical-infrastructure networks, connect `noctuai_get_camera_snapshot` exclusively to **local on-LAN AI runtimes** (local vLLM, Ollama, or self-hosted `n8n`) so camera frames never traverse external cloud APIs.

### Mode A — Streamable HTTP (`mcp_config.json`)

```json
{
  "mcpServers": {
    "noctuai-appliance": {
      "url": "https://192.168.10.50:8443/api/v2/mcp",
      "headers": {
        "X-API-Key": "${NCT_MCP_API_KEY}"
      }
    }
  }
}
```

### Mode B — Local CLI `stdio` Bridge (Custom CA Trust)

```json
{
  "mcpServers": {
    "noctuai-appliance": {
      "command": "nct-vision-engine",
      "args": [
        "mcp-serve",
        "--gateway-url",
        "https://192.168.10.50:8443",
        "--cacert",
        "/etc/noctuai/certs/ca.crt"
      ],
      "env": {
        "NCT_MCP_API_KEY": "${NCT_MCP_API_KEY}"
      }
    }
  }
}
```

## 2. Tool Selection Playbook (`7 read_only` + `4 admin`)

| Task | MCP Tool | Required Role | Safe Operational Pattern |
| :--- | :--- | :---: | :--- |
| Check GPU VRAM, active streams, disk reserve & license seats | `noctuai_get_system_status` | `read_only` | Run first before adding streams or troubleshooting latency |
| Audit camera presets, ROIs & exclusion polygons | `noctuai_list_cameras` | `read_only` | Verify `preset`, `overlayMode`, and `exclusionZones` |
| Fetch live annotated frame (requires snapshot permission) | `noctuai_get_camera_snapshot` | `read_only` | Local on-LAN LLM only; inspect glare/occlusion |
| Read live Core 8 gas flare combustion & smoke telemetry | `noctuai_get_flare_telemetry` | `read_only` | Inspect pilot presence, rolling EPA Method 22 timers & smoke opacity |
| Search historical alarms & shift incidents | `noctuai_query_events` | `read_only` | Filter by `cameraId`, `analyticsType`, `since`, `triageStatus` |
| Run OCR, QR/Barcode & object count on a snapshot | `noctuai_inspect_image` | `read_only` | Synchronous MES/ERP/switchgear inspection (`<= 8 MiB`) |
| Dry-run a plain-text rule before arming alarms | `noctuai_test_custom_prompt` | `read_only` | Test `presence` / `absence` / `count_gt` on live RTSP frame first |
| Update preset, ROI, exclusion polygons, or prompt rule | `noctuai_configure_camera` | `admin` | Apply only after `noctuai_test_custom_prompt` passes |
| Set digest windows or timed maintenance mute | `noctuai_set_notification_policy` | `admin` | `FireSmoke` & `FireSmokeTunnel` always preserve immediate life-safety guardrail |
| Lock confirmed evidence against auto-purge | `noctuai_triage_event` | `admin` | Mark `confirmed` to protect snapshot in `RetentionGuard` |
| Verify end-to-end VMS / MQTT / webhook loop | `noctuai_test_notifications` | `admin` | Use during FAT/SAT commissioning |

## 3. Standard Workflows

1. **Tuning a New Custom Prompt Rule without False Alarms:**
   - Call `noctuai_list_cameras` to get the target `cameraId`.
   - Call `noctuai_test_custom_prompt` with `conditionType` (`presence`, `absence`, or `count_gt`) against the live frame.
   - Only after verifying confidence and bounding-box localization, call `noctuai_configure_camera` to persist `customPromptRule`.
2. **End-of-Shift EHS Handover:**
   - Read resource `noctuai://system/overview` + invoke prompt `shift_handover_report` (or query `noctuai_query_events` for the last 8/12 hours) to summarize confirmed incidents, active hot-work mutes, and SSD retention headroom.
