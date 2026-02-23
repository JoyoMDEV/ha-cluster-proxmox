# Role: rabbitmq

Deploys and configures a RabbitMQ node inside an Alpine LXC container. When applied to all nodes in the `rabbitmq_cluster` inventory group, forms a full RabbitMQ cluster with Quorum Queues.

## What it does

- Installs RabbitMQ and Erlang via `apk`
- Sets the shared Erlang cookie (required for clustering)
- Populates `/etc/hosts` with all cluster node entries
- Deploys RabbitMQ configuration from a Jinja2 template
- Enables the `rabbitmq_management` plugin (web UI + Prometheus metrics)
- Creates admin user, removes the default `guest` user
- Creates a restricted queue user with permissions scoped to specific queues
- Declares a `customers` Quorum Queue
- Installs `rabbitmqadmin` CLI tool

## Requirements

- Existing Alpine LXC containers for all cluster nodes
- `rabbitmq_erlang_cookie` in `group_vars/vault.yml`
- All cluster nodes must be resolvable by hostname within the containers

## Variables

| Variable | Default | Description |
|---|---|---|
| `rabbitmq_vmid` | — | **Required.** Proxmox VM ID of the container |
| `proxmox_node` | — | **Required.** Proxmox node the container runs on |
| `rabbitmq_erlang_cookie` | `{{ vault_rabbitmq_erlang_cookie }}` | Shared cluster cookie (from Vault) |
| `rabbitmq_default_user` | `admin` | RabbitMQ admin username |
| `rabbitmq_default_pass` | `{{ vault_default_password }}` | RabbitMQ admin password (from Vault) |
| `rabbitmq_queue_user` | `user` | Restricted queue user |
| `rabbitmq_queue_pass` | `{{ vault_default_password }}` | Queue user password (from Vault) |
| `rabbitmq_vhost` | `/` | Default virtual host |
| `rabbitmq_plugins` | `[rabbitmq_management]` | Plugins to enable |

## Usage

```yaml
- hosts: rabbitmq_cluster
  roles:
    - role: rabbitmq
      vars:
        rabbitmq_vmid: "{{ hostvars[inventory_hostname]['proxmox_id'] }}"
        proxmox_node: "{{ hostvars[inventory_hostname]['proxmox_node'] }}"
```

## Quorum Queues

This role creates a `customers` Quorum Queue by default. Quorum Queues require a majority of nodes (2/3) to be available and provide strong durability guarantees — a single node failure does not affect message delivery.

## Notes

- `no_log: true` is set on all tasks that handle credentials
- The Erlang cookie must be identical across all nodes — generate once and store in Vault
- Prometheus metrics are exposed on port `15692` via the management plugin
