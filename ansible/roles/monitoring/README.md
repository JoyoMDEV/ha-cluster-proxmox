# Role: monitoring

Deploys the full observability stack into a single Alpine LXC container. Includes Prometheus, Grafana, Loki, and Tempo — all managed as OpenRC services.

## Stack

| Service | Port | Purpose |
|---|---|---|
| Prometheus | `9090` | Metrics collection & alerting |
| Grafana | `3000` | Dashboards & visualization |
| Loki | `3100` | Log aggregation |
| Tempo | `3200` | Distributed tracing |
| Tempo OTLP gRPC | `4317` | OpenTelemetry trace ingestion |
| Tempo OTLP HTTP | `4318` | OpenTelemetry trace ingestion |

## What it does

- Creates an Alpine LXC container (via `lxc_alpine` role)
- Installs and configures all four observability services
- Wires Grafana datasources (Prometheus, Loki, Tempo) automatically
- Deploys pre-built dashboards for the cluster
- Configures Prometheus scrape targets from `defaults/main.yml`
- Runs health checks to verify all services started successfully

## Included Dashboards

- **Proxmox Cluster Overview** – Node CPU, RAM, VM/LXC status via PVE Exporter
- **Application Logs** – Log volume, level breakdown, full-text search via Loki
- **Distributed Traces** – Request rate, p95 latency, error rate, service map via Tempo

## Requirements

- `lxc_alpine` role available
- Proxmox API credentials in vault (used by PVE Exporter)

## Variables

| Variable | Default | Description |
|---|---|---|
| `monitoring_vmid` | `200` | Proxmox VM ID |
| `monitoring_hostname` | `mon-1` | Container hostname |
| `monitoring_node` | `pve2` | Proxmox node to deploy on |
| `monitoring_ip` | `192.168.110.100` | Container IP |
| `monitoring_cores` | `2` | vCPUs |
| `monitoring_memory` | `4096` | RAM in MB |
| `monitoring_storage` | `local-zfs` | Proxmox storage pool |
| `grafana_admin_user` | `admin` | Grafana admin username |
| `grafana_admin_password` | `{{ vault_default_password }}` | Grafana admin password (from Vault) |
| `prometheus_retention` | `15d` | Metrics retention period |
| `loki_retention` | `168h` | Log retention (7 days) |
| `tempo_retention` | `72h` | Trace retention (3 days) |

## Usage

```yaml
- hosts: localhost
  roles:
    - monitoring
```

## Notes

- All services are managed by OpenRC and start automatically on container boot
- Grafana datasources and dashboards are provisioned automatically — no manual setup required
- Prometheus scrape targets are defined in `defaults/main.yml` under `prometheus_targets`
- To add a new scrape target, add an entry to `prometheus_targets` and re-run the playbook
