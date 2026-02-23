# Role: lxc_alpine

Creates an Alpine Linux LXC container on a Proxmox VE node via the Proxmox API. Used as the base role for all other service roles in this project.

## What it does

- Creates an unprivileged Alpine LXC container via `community.general.proxmox`
- Configures network interface, storage, CPU and memory
- Sets hostname, nameserver and search domain
- Enables autostart on boot

## Requirements

- `community.general` collection (`ansible-galaxy collection install community.general`)
- Proxmox API credentials in `group_vars/vault.yml`
- Alpine LXC template available in Proxmox storage

## Variables

| Variable | Default | Description |
|---|---|---|
| `lxc_alpine_vmid` | — | **Required.** Proxmox VM ID |
| `lxc_alpine_hostname` | — | **Required.** Container hostname |
| `lxc_alpine_node` | — | **Required.** Proxmox node to create on (e.g. `pve1`) |
| `lxc_alpine_ip` | — | **Required.** IP address (without CIDR, /24 is assumed) |
| `lxc_alpine_gateway` | `{{ default_gateway }}` | Network gateway |
| `lxc_alpine_template` | `local:vztmpl/alpine-3.20-...` | LXC template in Proxmox storage |
| `lxc_alpine_storage` | `local-zfs` | Storage pool for rootfs |
| `lxc_alpine_cores` | `1` | vCPU count |
| `lxc_alpine_memory` | `512` | RAM in MB |
| `lxc_alpine_swap` | `256` | Swap in MB |
| `lxc_alpine_password` | `{{ vault_default_password }}` | Root password (from Vault) |
| `lxc_alpine_unprivileged` | `true` | Run as unprivileged container |
| `lxc_alpine_onboot` | `true` | Start automatically on host boot |

## Usage

This role is typically called from other roles via `include_role`, not directly from a playbook:

```yaml
- name: Create LXC container
  ansible.builtin.include_role:
    name: lxc_alpine
  vars:
    lxc_alpine_vmid: 111
    lxc_alpine_hostname: "lb-ext-1"
    lxc_alpine_node: "pve1"
    lxc_alpine_ip: "192.168.110.11"
    lxc_alpine_cores: 1
    lxc_alpine_memory: 256
```

## Notes

- The template name must match exactly what's available in your Proxmox storage. Check via: `pveam list local`
- The storage pool name must exist on the target node. Adjust `lxc_alpine_storage` to match your setup (e.g. `local-lvm`, `ceph-pool`)
