# Noctuai Official Agent Skills & MCP Toolkit (`v2.2.0`)

Official **`Apache-2.0`** skills and operational guardrails for engineering teams, VMS/SCADA system integrators, and on-LAN AI agents managing **[Noctuai](https://noctuai.com/)** on-premise industrial video analytics servers.

Compatible out of the box with **Google Antigravity**, **Claude Code**, **Cursor**, **OpenAI Codex CLI**, **Windsurf**, and the open [`SKILL.md`](https://agentskills.io) ecosystem.

---

## Included Skills & Guardrails (`v2.2.0`)

| Skill / Rule | Scope |
| :--- | :--- |
| **[`noctuai-mcp-operator`](./skills/noctuai-mcp-operator/SKILL.md)** | Connect self-hosted on-LAN AI agents (`vLLM`, `Ollama`, `n8n`) to Noctuai’s built-in **11-tool RBAC MCP server** (`/api/v2/mcp` Streamable HTTP or CLI `stdio`), inspect Core 8 flare telemetry, dry-run custom prompts, and generate shift handover reports |
| **[`noctuai-camera-provisioning`](./skills/noctuai-camera-provisioning/SKILL.md)** | Provision RTSP camera fleets declaratively via `cameras.yaml` across all **13 domain presets** (`industrial_hall`, `high_steam`, `waste_recycling`, `outdoor_pv`, `road_tunnel`, `wildfire_forest`, `flare_stack`, `perimeter_intruder`, `hse_ppe_compliance`, `hse_fall_safety`, `care_home`, `spatial_line_dwell`, `custom_ai_prompt` + aliases), validate polygons (`validate_cameras_yaml.py`), and scope `--mute-zone` hot-work permits |
| **[`noctuai-vms-scada-bridges`](./skills/noctuai-vms-scada-bridges/SKILL.md)** | Wire **Milestone XProtect** (`:9090` XML / MIP REST), **Bosch BVMS** (`OPC UA :4840` / SDK `:5322`, Virtual Inputs `1..512`, Fault `512`), **Genetec**, **Dual-Tier MQTT v2** (`:8883` mTLS), and **Modbus TCP (`:1502`, Coils `00011..00522` + Flare `40601..40611`)** with `validate_bridges_mapping.py` |
| **[`noctuai-airgap-deploy`](./skills/noctuai-airgap-deploy/SKILL.md)** | Verify detached **Ed25519 (`k2026-prod-01`)** + `SHA-256` signatures before unpacking, enforce Dual-NIC isolation, run persistent **`--shadow` 30-day Shadow-Mode** + `--readonly-license` air-gap installs, and hot-reload offline keys in `< 5 s` |
| **[`rules/AGENTS.md`](./rules/AGENTS.md)** | OT / NIS2 data-sovereignty guardrails (zero cloud snapshot egress, `read_only` key defaults, and `FireSmoke` life-safety alert protection) |

---

## Quick Installation

### 1. Universal `npx skills` CLI (Developer Workstations Only — Never OT Hosts)

```bash
npx skills add Noctuai/noctuai-skills#v2.2.0
```

### 2. Claude Code Plugin Marketplace

```text
/plugin marketplace add Noctuai/noctuai-skills
/plugin install noctuai-skills@noctuai-official
```

### 3. Manual / Air-Gapped Workstation Install (Zero Internet)

Clone or copy into your workspace or user configuration directory:

```bash
# Workspace-scoped (Antigravity / Codex / Cursor)
mkdir -p .agents/skills && cp -r noctuai-skills/skills/* .agents/skills/
cp noctuai-skills/rules/AGENTS.md ./AGENTS.noctuai.md

# Global Antigravity plugin
cp -r noctuai-skills ~/.gemini/config/plugins/noctuai-skills
```

---

## Documentation & Free 30-Day On-Premise Trial

- **Official AI Agent Skills Guide (CH 07):** [noctuai.com/docs/agent-skills-and-toolkits](https://noctuai.com/docs/agent-skills-and-toolkits/) ([PL](https://noctuai.com/pl/docs/agent-skills-and-toolkits/))
- **Built-In MCP Server Guide (CH 05):** [noctuai.com/docs/mcp-server-integration](https://noctuai.com/docs/mcp-server-integration/)
- **Unified REST API v2 & CLI (CH 04):** [noctuai.com/docs/rest-api-v2-and-cli](https://noctuai.com/docs/rest-api-v2-and-cli/)
- **VMS, SCADA & Modbus Bridges (CH 03):** [noctuai.com/docs/vms-scada-and-notifications](https://noctuai.com/docs/vms-scada-and-notifications/)
- **Start a 30-Day Free On-Premise Trial (No Card):** [noctuai.com/pricing](https://noctuai.com/pricing/)

## License

Apache License 2.0 — see [`LICENSE`](./LICENSE).
