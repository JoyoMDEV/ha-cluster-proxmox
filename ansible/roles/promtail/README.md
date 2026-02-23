# Role: promtail

Installs [Promtail](https://grafana.com/docs/loki/latest/send-data/promtail/) inside an Alpine LXC container to ship logs to Loki. Designed to be applied after a service role has already been set up.

## What it does

- Installs `gcompat` for glibc compatibility (required for Promtail on Alpine/musl)
- Downloads and installs the Promtail binary
- Creates a `promtail` system user
- Deploys configuration from a Jinja2 template
- Deploys a custom OpenRC init script
- Enables and starts Promtail, verifies it is running

## Requirements

- Existing Alpine LXC container with at least one running service
- Loki reachable at `monitoring_ip:loki_port`

## Variables

| Variable | Default | Description |
|---|---|---|
| `promtail_vmid` | — | **Required.** Proxmox VM ID of the target container |
| `promtail_proxmox_node` | — | **Required.** Proxmox node the container runs on |
| `promtail_version` | `3.2.1` | Promtail version to install |
| `promtail_loki_url` | `http://{{ monitoring_ip }}:{{ loki_port }}` | Loki push endpoint |
| `promtail_http_port` | `9080` | Promtail HTTP server port |
| `promtail_log_paths` | (per service type) | Log paths to scrape, keyed by service type |
| `promtail_external_labels` | `cluster: proxmox-lab` | Labels added to all log streams |

## Usage

```yaml
- name: Install Promtail on webapp containers
  ansible.builtin.include_role:
    name: promtail
  vars:
    promtail_vmid: "{{ webapp_vmid }}"
    promtail_proxmox_node: "{{ webapp_proxmox_node }}"
```

## Log Paths

The `promtail_log_paths` variable maps service types to log file paths. The correct paths are selected based on the service type configured in the calling role. Default paths are defined for: `webapp`, `worker`, `rabbitmq`, `postgres`, `caddy`, `haproxy`.

## Notes

- Promtail uses `gcompat` to run on Alpine (musl libc) without recompiling
- The role cleans up all temporary files on both localhost and the Proxmox host after deployment
- Log positions are persisted at `/var/lib/promtail/positions.yaml` to avoid re-shipping logs on restart
