# Noctuai On-Premise & OT Security Guardrails

Follow these operational safety rules whenever configuring or querying a Noctuai appliance:

1. **Zero Cloud Camera Egress in OT / NIS2 Networks:** Never call `noctuai_get_camera_snapshot` from a cloud-hosted LLM client against production cameras in regulated industrial or critical-infrastructure sites. Use self-hosted on-LAN LLM runtimes (vLLM / Ollama / local n8n) whenever inspecting live frames, or restrict cloud-assisted sessions strictly to non-visual metadata tools (`noctuai_get_system_status`, `noctuai_list_cameras`, `noctuai_query_events`).
2. **Least-Privilege API Keys (`nct_ak_*`):** Default to `read_only` keys for diagnostics, SIEM polling, and shift reporting. Request an `admin` key only when mutating camera configurations, notification policies, or incident triage states.
3. **Life-Safety Alert Guardrail:** Never configure permanent silence on `FireSmoke` or `FireSmokeTunnel` streams. For authorized welding or bore washing, always apply bounded polygon sub-zone mutes (`--mute-zone <zone> --mute-minutes <30..480>`) rather than disabling the entire camera.
4. **Dual-NIC & TLS Hygiene:** Keep `--bind-ip` scoped to the management/SCADA interface (never `0.0.0.0` across an untrusted Camera VLAN), verify detached Ed25519 signatures (`k2026-prod-01`) before unpacking updates, and keep cleartext `:8088` and `:1883` disabled.
