# Role: pve_exporter

Installs [prometheus-pve-exporter](https://github.com/prometheus-pve/prometheus-pve-exporter) inside the monitoring container to expose Proxmox VE cluster metrics to Prometheus.

## What it does

- Installs Python 3 and pip inside the monitoring container
- Installs `prometheus-pve-exporter` via pip
- Creates a dedicated `pve_exporter` system user
- Deploys the PVE API credentials config from a Jinja2 template (mode `600`)
- Deploys a custom OpenRC init script
- Enables and starts the exporter

## Requirements

- Monitoring container must already be running (deploy `monitoring` role first)
- Proxmox API credentials in vault

## Variables

| Variable | Default | Description |
|---|---|---|
| `pve_exporter_version` | `3.4.5` | Version to install |
| `pve_exporter_port` | `9221` | Port to expose metrics on |
| `pve_exporter_targets` | (3 nodes) | List of Proxmox hosts to scrape |
| `pve_exporter_user` | `{{ proxmox_api_user }}` | Proxmox API user |
| `pve_exporter_token_name` | `{{ proxmox_api_token_id }}` | API token name |
| `pve_exporter_token_value` | `{{ proxmox_api_token_secret }}` | API token secret (from Vault) |

## Usage

```yaml
- hosts: localhost
  roles:
    - pve_exporter
```

## Exposed Metrics

- Node CPU, memory, and storage utilization
- VM and LXC container status (running/stopped)
- Storage pool usage
- Network interface statistics

These metrics power the **Proxmox Cluster Overview** dashboard in Grafana.

## Notes

- The credentials file (`/etc/pve_exporter/pve.yml`) is deployed with `chmod 600` and owned by the `pve_exporter` user
- Reuses the existing Ansible API token — no separate Proxmox user required
- Prometheus scrapes the exporter via the multi-target pattern: `http://mon-1:9221/pve?target=pve1`
