# Role: otel_nodejs

Adds [OpenTelemetry](https://opentelemetry.io/) distributed tracing and log instrumentation to an existing Node.js application inside an Alpine LXC container. Traces are exported to Tempo via OTLP HTTP.

## What it does

- Deploys a `tracing.js` bootstrap file from a Jinja2 template
- Installs all required OpenTelemetry npm packages
- Auto-instruments HTTP, Express, amqplib (RabbitMQ), PostgreSQL, Winston, and Pino

## Requirements

- Existing Node.js application in the target container
- Monitoring stack deployed with Tempo reachable

## Variables

| Variable | Default | Description |
|---|---|---|
| `otel_vmid` | — | **Required.** Proxmox VM ID of the target container |
| `otel_proxmox_node` | — | **Required.** Proxmox node the container runs on |
| `otel_app_dir` | — | **Required.** Path to the Node.js app directory (e.g. `/app`) |
| `otel_service_name` | `{{ inventory_hostname }}` | Service name shown in Tempo |
| `otel_service_version` | `1.0.0` | Service version |
| `otel_exporter_otlp_endpoint` | `http://{{ monitoring_ip }}:4318` | OTLP HTTP endpoint |
| `otel_traces_sampler_arg` | `1.0` | Sampling rate (1.0 = 100%) |
| `otel_resource_attributes` | (see defaults) | Resource attributes added to all spans |

## Usage

```yaml
- name: Add OpenTelemetry to webapp
  ansible.builtin.include_role:
    name: otel_nodejs
  vars:
    otel_vmid: "{{ webapp_vmid }}"
    otel_proxmox_node: "pve1"
    otel_app_dir: "/app"
    otel_service_name: "nuxt-webapp"
```

## Enabling Tracing

After the role runs, update the application start command to load the tracing bootstrap:

```bash
node --require ./tracing.js .output/server/index.mjs
```

Or via environment variable:

```bash
export NODE_OPTIONS="--require /app/tracing.js"
```

## Auto-Instrumented Libraries

| Library | What's traced |
|---|---|
| `http` / `express` | All incoming and outgoing HTTP requests |
| `amqplib` | RabbitMQ publish and consume operations |
| `pg` | PostgreSQL queries |
| `winston` / `pino` | Log correlation with trace IDs |

## Notes

- Trace context is propagated through RabbitMQ message headers, enabling end-to-end traces across the webapp → queue → worker chain
- The sampling rate can be reduced for high-traffic production environments (e.g. `0.1` = 10%)
