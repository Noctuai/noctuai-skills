---
name: noctuai-airgap-deploy
description: Verify Ed25519 and SHA-256 supply-chain signatures, deploy Noctuai v2.2.0 online or air-gapped on Ubuntu LTS / RHEL 9 with NVIDIA GPUs, enforce Dual-NIC isolation, run persistent 30-day Visual Web UI Shadow-Mode (--shadow), and hot-reload offline license keys.
---

# Noctuai Air-Gap & On-Premise Deployment Skill (`v2.2.0`)

Follow this checklist whenever staging a 30-day self-serve trial or commissioning a 24/7 production Noctuai server.

## 1. Host Pre-Flight Checklist

- **OS & Kernel:** `x86_64` Ubuntu `22.04 / 24.04 LTS` or RHEL / Rocky Linux `9` (`python3`, `openssl`, `zstd` installed)
- **Container & GPU Runtime:** Docker Engine `24.0+` with Compose v2, `nvidia-container-toolkit`, NVIDIA Driver `550.x+`
- **GPU Sizing Reference (`1× NVIDIA L4 24 GB` or `RTX A4500 20 GB`):**
  - Default 2-Stage mode (`--stage3 off`, `0 C / 0 H` active stack): **`32`** industrial `1080p @ 5.0 FPS` streams or **`48`** tunnel `1080p @ 3.2 FPS` streams
  - Opt-in 3-Stage mode (`--stage3 on`, requires `>= 16 GB` GPU): **`28`** industrial or **`42`** tunnel `1080p` streams
  - High-resolution scaling: **`0.72×`** for `5 MP (4:3)` (`23`/`20` plant on L4), **`0.55×`** for `4K UHD (8.3 MP)` (`17`/`15` plant on L4), and **`0.72×`** for 2 stacked modules on the same camera

## 2. Pre-Unpack Cryptographic Verification (`k2026-prod-01`)

Never extract `.tar.gz` or `.tar.zst` archives before verifying the detached Ed25519 signature against public key `dbac50d666eee1672425429569a3592def48ad06421708ec7221a15cddb11af2`:

```bash
openssl pkeyutl -verify -pubin -inkey noctuai-k2026-prod-01.pub.pem \
  -rawin -in SHA256SUMS.txt -sigfile SHA256SUMS.txt.sig
sha256sum -c SHA256SUMS.txt --ignore-missing
```

## 3. Dual-NIC Safe Bootstrap (Online vs. Air-Gap)

Store the offline license key in `self-serve/license.key` (never pass secret tokens on CLI `argv` where they appear in `ps aux`) and bind strictly to the OT management NIC IP (`--bind-ip`; defaults to `127.0.0.1` so Camera VLAN NIC 1 is never exposed). Both installers enable `0400` file-backed secrets by default and default to `--stage3 off` (`load-airgap-images.sh` skips loading the opt-in Stage-3 archive when `--stage3 off`, keeping the OT host Docker image store at `0 CRITICAL / 0 HIGH`):

```bash
# Option A: Online self-serve installer (~476 MB)
sudo ./install-online.sh --license-file self-serve/license.key --bind-ip <OT_MGMT_NIC_IP> --san <OT_MGMT_NIC_IP>

# Option B: Zero-internet Air-Gap USB bundle (11.15 GiB / 11.97 GB zstd; verifies Ed25519 images.sha256.sig before docker load)
sudo ./offline-images/load-airgap-images.sh --license-file self-serve/license.key --bind-ip <OT_MGMT_NIC_IP> --san <OT_MGMT_NIC_IP>

# Hardened NIS2 / immutable air-gap flags (full parity across both scripts):
#   --shadow             Persist docker-compose.shadow.yml in .env COMPOSE_FILE across host reboots
#   --readonly-license   Mount ./self-serve:/data/self-serve:ro (immutable SSH/GitOps-only appliances)
#   --stage3 off|on|auto Default 'off' (0 C / 0 H); pass 'on' to enable Stage-3 VLM + Photo OCR + Prompt AI
#   --tunnel --gpus 2 --ha --sso --bridges=bvms,modbus --dry-run --print-firewall-rules
```

## 4. Persistent 30-Day Visual Web UI Shadow-Mode & SAT Summary PDF

During a 30-day live plant or tunnel burn-in, pass `--shadow` at install time (persists `docker-compose.shadow.yml` inside `.env` `COMPOSE_FILE` so host reboots never re-arm external VMS `:9090`, SCADA, or Modbus outputs) while retaining live annotated bbox JPEGs on `https://<OT_MGMT_NIC_IP>:8443`:

```bash
sudo ./install-online.sh --license-file self-serve/license.key --bind-ip <OT_MGMT_NIC_IP> --shadow

# Export the 30-Day Shadow-Mode Trial / SAT Summary PDF for procurement sign-off:
curl --cacert ./certs/ca.crt -H "X-API-Key: $NCT_API_KEY" \
  "https://127.0.0.1:8443/api/v2/reports/shadow-summary.pdf" -o noctuai-30d-shadow-summary.pdf
```

## 5. `< 5 s` Zero-Downtime Production License Hot-Reload

Upgrade from `nct_trial_...` to `nct_live_...` without restarting containers or dropping RTSP frames by pasting the token into **Web UI -> License** (`https://<HOST>:8443`) or posting to `POST /api/v2/license` (or replacing `./self-serve/license.key` via SSH when `--readonly-license` is active).
