# Role: worker

Deploys Node.js RabbitMQ consumer workers into Alpine LXC containers. Workers consume messages from the `customers` Quorum Queue, process them, and write results to PostgreSQL.

## What it does

- Creates Alpine LXC containers (via `lxc_alpine` role)
- Installs Node.js and npm
- Deploys the consumer application from Jinja2 templates:
  - `consumer.js` — main message handler
  - `package.json` — npm dependencies
  - `tracing.js` — OpenTelemetry instrumentation
  - `worker.initd` — OpenRC init script
- Installs npm dependencies inside the container
- Enables and starts the worker service

## Requirements

- RabbitMQ cluster deployed and `customers` queue created
- PostgreSQL cluster deployed
- Internal load balancer deployed (workers connect via HAProxy)

## Variables

| Variable | Default | Description |
|---|---|---|
| `worker_nodes` | (2 nodes) | List of worker node definitions (vmid, hostname, node, ip) |
| `worker_storage` | `local-zfs` | Proxmox storage pool |
| `worker_cores` | `2` | vCPUs per worker |
| `worker_memory` | `2048` | RAM per worker in MB |
| `worker_haproxy_host` | `192.168.110.21` | Internal LB for DB connections |
| `worker_postgres_db` | `appdb` | Target database name |
| `worker_postgres_user` | `admin` | PostgreSQL user |
| `worker_postgres_password` | `{{ vault_default_password }}` | PostgreSQL password (from Vault) |
| `worker_rabbitmq_user` | `{{ rabbitmq_queue_user }}` | RabbitMQ consumer user |
| `worker_rabbitmq_password` | `{{ vault_default_password }}` | RabbitMQ password (from Vault) |
| `worker_otel_enabled` | `true` | Enable OpenTelemetry tracing |
| `worker_otel_endpoint` | `http://{{ monitoring_ip }}:4318` | OTLP endpoint |

## Usage

```yaml
- hosts: localhost
  roles:
    - worker
```

## Message Flow

```
RabbitMQ (customers queue)
    │
    ▼ amqplib consume
worker-1 / worker-2
    │
    ▼ pg write
HAProxy → PostgreSQL primary
```

Trace context from the webapp is propagated through RabbitMQ message headers, so each worker processing step appears as a child span in the same distributed trace.

## Notes

- Workers connect to RabbitMQ directly (not via HAProxy) since RabbitMQ handles its own clustering
- Database connections go through HAProxy for automatic failover routing to the Patroni primary
- All credentials are sourced from Ansible Vault
