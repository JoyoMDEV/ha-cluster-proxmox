# Role: node_exporter

Installs [Prometheus Node Exporter](https://github.com/prometheus/node_exporter) on Proxmox VE hosts (Debian-based) to expose host-level metrics to Prometheus.

## What it does

- Creates a dedicated `node_exporter` system user (no login, no home)
- Downloads the specified Node Exporter binary from GitHub
- Installs it as a systemd service
- Creates a `textfile_collector` directory for custom metrics
- Skips download if already installed (idempotent)

## Requirements

- Target hosts must be Debian-based (the Proxmox VE nodes themselves)
- `systemd` available on target

## Variables

| Variable | Default | Description |
|---|---|---|
| `node_exporter_version` | `1.8.2` | Version to install |
| `node_exporter_port` | `9100` | Port to listen on |
| `node_exporter_user` | `node_exporter` | System user to run as |
| `node_exporter_collectors` | (see defaults) | List of enabled collectors |

## Usage

```yaml
- hosts: proxmox_cluster
  roles:
    - node_exporter
```

## Exposed Metrics

Key metrics available after installation:

- CPU usage per core (`node_cpu_seconds_total`)
- Memory usage (`node_memory_*`)
- Disk I/O (`node_disk_*`)
- Network traffic (`node_network_*`)
- Filesystem usage (`node_filesystem_*`)
- System load (`node_load1/5/15`)

## Notes

- This role targets the **Proxmox hosts themselves** (Debian), not the Alpine LXC containers
- For LXC containers, use the `promtail` role for logs and the application's own metrics endpoint
- The `textfile_collector` directory (`/var/lib/node_exporter/textfile_collector`) can be used to expose custom metrics via `.prom` files
