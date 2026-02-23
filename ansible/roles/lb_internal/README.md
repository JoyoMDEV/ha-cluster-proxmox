# Role: lb_internal

Sets up an internal TCP/HTTP load balancer using [HAProxy](https://www.haproxy.org/) inside an Alpine LXC container. Routes traffic from the frontend webapp instances to the PostgreSQL Patroni cluster based on health checks.

## Architecture

```
webapp-1/2 → lb-int-1 (HAProxy) → postgres primary (Patroni health check)
                                 → postgres standby (read-only, optional)
```

HAProxy uses Patroni's REST API (`/primary` endpoint on port 8008) as a health check to automatically route writes to the current primary and detect failovers within seconds.

## What it does

- Installs HAProxy via `apk`
- Deploys HAProxy configuration from a Jinja2 template
- Enables and starts HAProxy via OpenRC

## Requirements

- An existing Alpine LXC container (use `lxc_alpine` role first)

## Variables

| Variable | Default | Description |
|---|---|---|
| `lb_internal_vmid` | `121` | Proxmox VM ID of the target container |
| `lb_internal_proxmox_host` | `pve3` | Proxmox node the container runs on |

## Usage

```yaml
- name: Configure internal load balancer
  ansible.builtin.include_role:
    name: lb_internal
  vars:
    lb_internal_vmid: 121
    lb_internal_proxmox_host: "pve3"
```

## Templates

| Template | Destination | Description |
|---|---|---|
| `haproxy.cfg.j2` | `/etc/haproxy/haproxy.cfg` | HAProxy configuration with Patroni health checks |

## Notes

- HAProxy stats are exposed on port `8404` and scraped by Prometheus
- The Patroni health check endpoint (`/primary`) returns HTTP 200 only on the current primary node, enabling zero-configuration automatic failover routing
