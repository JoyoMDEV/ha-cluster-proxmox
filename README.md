# Proxmox HA Cluster – Infrastructure as Code

> **Hochschulprojekt** – entstanden im Modul *Hochverfügbarkeit von verteilten Systemen* im Studiengang Informatik Bachelor (IB) an der **Technischen Hochschule Mannheim**, WS 2025/26.
>
> Aufgabenstellung: Drei physische Rechner, eine hochverfügbare Architektur – von der Hypervisor-Ebene bis zur Applikationsschicht. Dieses Repository ist eine bereinigte Version des ursprünglichen Projekts und wurde für die Veröffentlichung als Portfolio-Projekt aufbereitet.
>
> **Contributors:** [@JoyoMDEV](https://github.com/JoyoMDEV) · [@Wiro28](https://github.com/Wiro28) · [@Ri-N](https://github.com/Ri-N)

---

A fully automated, production-grade Proxmox VE high-availability cluster deployed entirely via Ansible, running a real web application stack with proper HA, observability, and load balancing.

## Architecture Overview

```
Internet
    │
    ▼
Cloudflare Tunnel
    │
    ▼
lb-ext-1  (Caddy + Cloudflared)       ← pve1
    │
    ├──► webapp-1  (Nuxt3 SSR)        ← pve1
    └──► webapp-2  (Nuxt3 SSR)        ← pve2
                │
                ▼
         lb-int-1  (HAProxy)          ← pve3
                │
         ┌──────┴───────┐
         ▼              ▼
  RabbitMQ Cluster   PostgreSQL Cluster
  (rmq-1/2/3)        (Patroni + etcd)
         │              ▲
         ▼              │
  consumer-1/2  ────────┘
  (Node.js workers)
```

### Infrastructure

| Layer | Technology | Nodes | HA Strategy |
|---|---|---|---|
| Hypervisor | Proxmox VE 8 | 3× bare metal | Corosync quorum |
| Storage | Ceph RBD | 3× OSD (1.8 TB each) | Replicated ×3 |
| Reverse Proxy | Caddy | 2× LXC | Cloudflare Tunnel |
| Internal LB | HAProxy | 1× LXC | Patroni health checks |
| Frontend | Nuxt3 SSR | 2× LXC | Round-robin |
| Message Broker | RabbitMQ | 3× LXC | Quorum Queues |
| Database | PostgreSQL 16 | 3× VM | Patroni + etcd |
| Workers | Node.js | 2× LXC | Queue-based scaling |
| Monitoring | Prometheus + Grafana | 1× LXC | — |

### Network Layout

| Network | Subnet | Purpose |
|---|---|---|
| Management | `192.168.10.0/24` | Proxmox cluster, SSH, Ansible |
| Services | `192.168.110.0/24` | VMs, LXC containers |

---

## Tech Stack

**Infrastructure & Automation**
- [Proxmox VE](https://www.proxmox.com/) – Hypervisor (KVM + LXC)
- [Ceph](https://ceph.io/) – Distributed block storage
- [Ansible](https://www.ansible.com/) – Full infrastructure automation
- [Corosync](https://corosync.github.io/corosync/) – Cluster membership & quorum

**Application Layer**
- [Caddy](https://caddyserver.com/) – TLS-terminating reverse proxy
- [HAProxy](https://www.haproxy.org/) – Internal TCP load balancer
- [RabbitMQ](https://www.rabbitmq.com/) – Message broker (Quorum Queues)
- [PostgreSQL 16](https://www.postgresql.org/) + [Patroni](https://patroni.readthedocs.io/) – HA database cluster

**Observability**
- [Prometheus](https://prometheus.io/) – Metrics collection
- [Grafana](https://grafana.com/) – Dashboards
- [Loki](https://grafana.com/oss/loki/) – Log aggregation
- [Tempo](https://grafana.com/oss/tempo/) – Distributed tracing
- [Promtail](https://grafana.com/docs/loki/latest/send-data/promtail/) – Log shipping
- [OpenTelemetry](https://opentelemetry.io/) – Instrumentation (Node.js)

**Testing**
- [Locust](https://locust.io/) – Load testing with chaos engineering

---

## Repository Structure

```
proxmox-ha-cluster/
├── ansible/
│   ├── ansible.cfg                  # Ansible configuration
│   ├── inventory/
│   │   ├── inventory.ini            # Host definitions
│   │   └── group_vars/
│   │       ├── all.yml              # Global variables
│   │       └── vault.yml            # Encrypted secrets (not committed)
│   ├── roles/
│   │   ├── lxc_alpine/              # Create Alpine LXC containers
│   │   ├── lb_external/             # Caddy + Cloudflared setup
│   │   ├── lb_internal/             # HAProxy setup
│   │   ├── rabbitmq/                # RabbitMQ cluster setup
│   │   ├── postgres_cluster/        # PostgreSQL + Patroni + etcd
│   │   ├── webapp/                  # Nuxt3 SSR deployment
│   │   ├── worker/                  # Node.js consumer deployment
│   │   ├── monitoring/              # Prometheus, Grafana, Loki, Tempo
│   │   ├── promtail/                # Log shipping to Loki
│   │   ├── pve_exporter/            # Proxmox metrics exporter
│   │   ├── node_exporter/           # Host metrics exporter
│   │   └── otel_nodejs/             # OpenTelemetry instrumentation
│   └── playbooks/
│       ├── create-lb-ext.yml
│       ├── create-lb-int.yml
│       ├── create-rabbit-mq.yml
│       ├── postgres-cluster.yml
│       ├── setup-webapp.yml
│       ├── worker-cluster.yml
│       ├── deploy-monitoring-full.yml
│       └── deploy-observability.yml
├── webapp/                          # Nuxt3 SSR application
├── testing/                         # Locust load tests
├── docs/
│   └── setup/
│       └── ssh-setup.md
├── Makefile                         # Common operations shorthand
└── docker-compose.yml               # Local dev environment
```

---

## Getting Started

### Prerequisites

- Ansible ≥ 2.15
- Three Proxmox VE 8 nodes (bare metal or nested virt)
- SSH access to nodes (direct or via jump host)
- Python 3.11+ with `ansible`, `proxmoxer`

### 1. Clone & Install Dependencies

```bash
git clone https://github.com/YOUR_USERNAME/proxmox-ha-cluster.git
cd proxmox-ha-cluster

pip install ansible proxmoxer
ansible-galaxy collection install community.general
```

### 2. Configure SSH Access

See [docs/setup/ssh-setup.md](docs/setup/ssh-setup.md) for detailed SSH and jump host configuration.

### 3. Configure Secrets

```bash
# Copy the vault template
cp ansible/inventory/group_vars/vault.yml.example ansible/inventory/group_vars/vault.yml

# Fill in your values, then encrypt
ansible-vault encrypt ansible/inventory/group_vars/vault.yml
```

Required secrets (see `vault.yml.example` for all fields):
- Proxmox API token
- Default root password for containers
- RabbitMQ Erlang cookie
- Cloudflare Tunnel token

### 4. Adapt the Inventory

Edit `ansible/inventory/inventory.ini` with your node IPs.

### 5. Deploy

```bash
# Test connectivity
make ping

# Dry run
make check

# Deploy full stack
make setup
```

Individual components can be deployed separately:

```bash
# Infrastructure layer
ansible-playbook ansible/postgres-cluster.yml
ansible-playbook ansible/create-rabbit-mq.yml
ansible-playbook ansible/create-lb-int.yml
ansible-playbook ansible/create-lb-ext.yml

# Application layer
ansible-playbook ansible/setup-webapp.yml
ansible-playbook ansible/worker-cluster.yml

# Observability
ansible-playbook ansible/deploy-monitoring-full.yml
ansible-playbook ansible/deploy-observability.yml
```

---

## HA Failover Behaviour

| Failure Scenario | Affected Services | Recovery |
|---|---|---|
| `pve1` goes down | lb-ext-1, webapp-1, consumer-1, rabbitmq-1, db-1 | Proxmox HA restarts containers on pve2/pve3; Patroni promotes db-2 (~10s) |
| `pve2` goes down | webapp-2, consumer-2, rabbitmq-2, db-2, mon-1 | HA restarts on pve1/pve3 |
| `pve3` goes down | lb-int-1, rabbitmq-3, db-3 | HA restarts on pve1/pve2 |
| PostgreSQL primary down | Write traffic | Patroni automatic failover ~10s |
| RabbitMQ node down | None (quorum 2/3) | Automatic |

---

## Observability Stack

Access URLs (after deployment):

| Service | URL | Purpose |
|---|---|---|
| Grafana | `http://192.168.110.100:3000` | Dashboards |
| Prometheus | `http://192.168.110.100:9090` | Metrics |
| Loki | `http://192.168.110.100:3100` | Logs |
| Tempo | `http://192.168.110.100:3200` | Traces |

Pre-built dashboards:
- **Proxmox Cluster Overview** – Node CPU, RAM, LXC container status via PVE Exporter
- **Application Logs** – Log volume, level distribution, full-text search via Loki
- **Distributed Traces** – Request rate, p95 latency, error rate, service map via Tempo
- **Trace Correlation** – Jump from a trace ID directly to correlated logs

All Node.js services (webapp, workers) are instrumented with OpenTelemetry and propagate trace context through RabbitMQ message headers.

---

## Load Testing

The `testing/` directory contains a [Locust](https://locust.io/) test suite with multiple profiles and integrated chaos engineering.

```bash
cd testing
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.sample .env  # configure your target URL and Proxmox credentials

locust
```

Available profiles (set via `PROFILE` env var or Locust Web UI):

| Profile | Users | Purpose |
|---|---|---|
| `smoke` | 5–10 | Basic sanity check |
| `baseline` | 25 | Establish performance baseline |
| `steady` | 100 | SLO validation |
| `stress` | 100–300 (stepped) | Find capacity limit |
| `spike` | 50 → 200 | Spike resilience |
| `soak` | 100 for 2h | Memory leak / drift detection |

Chaos engineering is built in: at a configurable point during the test, a random container (worker, webapp, database, or queue node) is stopped via the Proxmox API to verify HA recovery under load.

---

## Local Development

For local development without a Proxmox cluster:

```bash
# Start PostgreSQL + RabbitMQ via Docker Compose
npm run start:be

# Start Nuxt3 dev server
npm run start:fe
```

---

## Security Notes

- All secrets are managed via **Ansible Vault** – never committed in plaintext
- SSH authentication uses **key-based auth only** – no passwords in inventory
- Proxmox API uses **token-based auth** with least-privilege roles
- Internal network (`192.168.110.0/24`) is not exposed to the internet; only Cloudflare Tunnel ingress is public

---

## License

MIT
