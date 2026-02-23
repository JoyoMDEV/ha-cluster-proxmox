# Role: postgres_cluster

Deploys a 3-node highly available PostgreSQL cluster using [Patroni](https://patroni.readthedocs.io/) for HA orchestration and [etcd](https://etcd.io/) as the distributed configuration store (DCS). Each node runs in its own Alpine LXC container.

## Architecture

```
        ┌─────────────────┐
        │   etcd cluster  │  (consensus & leader election)
        │  node1/2/3:2379 │
        └────────┬────────┘
                 │ watches
        ┌────────▼────────┐
        │ Patroni cluster │
        │                 │
   ┌────▼────┐  ┌────▼────┐  ┌────▼────┐
   │postgres1│  │postgres2│  │postgres3│
   │(primary)│  │(standby)│  │(standby)│
   └─────────┘  └─────────┘  └─────────┘
        ▲
        │ routes to current primary
   HAProxy (lb_internal)
```

Patroni automatically handles primary election, failover, and standby management. If the primary goes down, Patroni elects a new primary within ~10 seconds.

## What it does

- Creates 3 Alpine LXC containers (via `lxc_alpine` role)
- Installs and configures etcd on all nodes
- Installs PostgreSQL 16 and Patroni on all nodes
- Bootstraps the cluster from the first node
- Configures streaming replication to standby nodes
- Exposes metrics endpoint for Prometheus on port `8008`

## Requirements

- Proxmox API credentials in vault
- `lxc_alpine` role available

## Variables

| Variable | Default | Description |
|---|---|---|
| `postgres_cluster_nodes` | (3 nodes) | List of node definitions (vmid, hostname, node, ip) |
| `postgres_cluster_scope` | `postgres-cluster` | Patroni cluster name |
| `postgres_cluster_storage` | `local-zfs` | Proxmox storage pool |
| `postgres_cluster_cores` | `2` | vCPUs per node |
| `postgres_cluster_memory` | `4096` | RAM per node in MB |
| `postgres_cluster_superuser_password` | `{{ vault_default_password }}` | PostgreSQL superuser password |
| `postgres_cluster_replication_password` | `{{ vault_default_password }}` | Replication user password |
| `postgres_cluster_admin_password` | `{{ vault_default_password }}` | Application admin password |

## Usage

```yaml
- hosts: localhost
  roles:
    - postgres_cluster
```

## Failover Behaviour

| Event | Result |
|---|---|
| Primary node failure | Patroni elects new primary (~10s), HAProxy re-routes automatically |
| Standby node failure | No impact on write traffic, cluster continues with 2 nodes |
| etcd node failure | Cluster continues (quorum = 2/3 nodes) |
| Network partition | Patroni uses etcd quorum to avoid split-brain |

## Notes

- Patroni exposes a REST API on port `8008` — HAProxy uses the `/primary` endpoint as a health check
- etcd cluster communication uses port `2379` (client) and `2380` (peer)
- All passwords are sourced from Ansible Vault — never stored in plaintext
