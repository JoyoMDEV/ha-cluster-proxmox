# Role: lb_external

Sets up the external-facing reverse proxy layer inside an existing Alpine LXC container. Installs and configures [Caddy](https://caddyserver.com/) as the TLS-terminating reverse proxy and [cloudflared](https://github.com/cloudflare/cloudflared) as the Cloudflare Tunnel connector.

## Architecture

```
Internet → Cloudflare → cloudflared (tunnel) → Caddy → internal services
```

Traffic never touches the public internet directly. Cloudflared creates an outbound-only tunnel to Cloudflare's edge, eliminating the need for open inbound ports or a public IP.

## What it does

- Installs Caddy via `apk` and configures it from a Jinja2 template
- Downloads and installs the `cloudflared` binary
- Deploys a custom OpenRC init script for cloudflared
- Enables and starts both services via OpenRC
- Cleans up all temporary files after deployment

## Requirements

- An existing Alpine LXC container (use `lxc_alpine` role first)
- Cloudflare Tunnel token in `group_vars/vault.yml`

## Variables

| Variable | Default | Description |
|---|---|---|
| `lb_external_vmid` | `111` | Proxmox VM ID of the target container |
| `lb_external_proxmox_host` | `pve1` | Proxmox node the container runs on |
| `lb_external_caddy_email` | `admin@example.com` | ACME email for TLS certificates |
| `lb_external_cloudflared_token` | `{{ vault_cloudflare_tunnel_token }}` | Cloudflare Tunnel token (from Vault) |

## Usage

```yaml
- name: Configure external load balancer
  ansible.builtin.include_role:
    name: lb_external
  vars:
    lb_external_vmid: 111
    lb_external_proxmox_host: "pve1"
```

## Templates

| Template | Destination | Description |
|---|---|---|
| `Caddyfile.j2` | `/etc/caddy/Caddyfile` | Caddy reverse proxy config |
| `cloudflared-init.j2` | `/etc/init.d/cloudflared` | OpenRC init script for cloudflared |

## Notes

- The role uses a 3-step copy pattern (localhost → Proxmox host → container via `pct push`) because Ansible cannot write directly into LXC containers
- Caddy handles TLS automatically via ACME/Let's Encrypt
- The Cloudflare Tunnel token is never written to disk on the Ansible controller — it is injected directly into the init script template
