# Role: webapp

Deploys the [Nuxt3](https://nuxt.com/) SSR frontend application into an Alpine LXC container. Packages the local build output and pushes it into the container, then manages it as an OpenRC service.

## What it does

- Installs Node.js via `apk`
- Creates a tarball of `.output/` and `node_modules/` from the local `webapp/` directory
- Pushes the tarball into the container and extracts it
- Deploys `tracing.js` for OpenTelemetry instrumentation (if enabled)
- Deploys a `run-webapp.sh` wrapper script with environment variables
- Deploys an OpenRC init script to manage the process
- Enables and starts the webapp service

## Requirements

- The webapp must already be built locally: `npm run build` in `webapp/`
- Existing Alpine LXC container

## Variables

| Variable | Default | Description |
|---|---|---|
| `webapp_vmid` | — | **Required.** Proxmox VM ID of the target container |
| `webapp_port` | `3000` | Port the Nuxt server listens on |
| `webapp_rabbitmq_host` | `192.168.110.21` | Internal LB address for RabbitMQ |
| `webapp_rabbitmq_user` | `{{ rabbitmq_queue_user }}` | RabbitMQ username |
| `webapp_rabbitmq_pass` | `{{ vault_default_password }}` | RabbitMQ password (from Vault) |
| `webapp_heap_size_mb` | `4096` | Node.js max heap size |
| `webapp_otel_enabled` | `true` | Enable OpenTelemetry tracing |
| `webapp_otel_endpoint` | `http://{{ monitoring_ip }}:4318` | OTLP endpoint |
| `webapp_otel_sample_rate` | `1.0` | Trace sampling rate |

## Usage

```yaml
- hosts: webapp
  roles:
    - webapp
```

## Build Before Deploy

```bash
# Build the Nuxt3 app locally first
cd webapp
npm install
npm run build

# Then run the playbook
ansible-playbook ansible/setup-webapp.yml
```

## Notes

- The role packages `.output/` (Nuxt SSR server) and `node_modules/` together into a tarball for efficient transfer
- Environment variables (RabbitMQ connection, OTEL config) are injected via the `run-webapp.sh` wrapper, keeping the app code config-free
- All temporary files (tarballs, templates) are cleaned up from both localhost and the Proxmox host after deployment
