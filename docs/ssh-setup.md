# Proxmox HA Cluster - SSH Setup Guide

## Prerequisites
- SSH access to the Jump Host
- Root password for the Proxmox hosts (for initial key deployment)

## 1. Configure SSH

Create or extend `~/.ssh/config`:

```bash
nano ~/.ssh/config
```

Add the following (replace placeholders with your actual values):

```ssh-config
Host pve-jump
    HostName <JUMP_HOST_IP>
    User <YOUR_USER>

Host pve1
    HostName 192.168.10.1
    User root
    ProxyJump pve-jump

Host pve2
    HostName 192.168.10.2
    User root
    ProxyJump pve-jump

Host pve3
    HostName 192.168.10.3
    User root
    ProxyJump pve-jump
```

Save: `Ctrl+O`, `Enter`, `Ctrl+X`

## 2. Copy SSH Keys to Hosts

```bash
# To the Jump Host
ssh-copy-id <YOUR_USER>@<JUMP_HOST_IP>

# To the Proxmox hosts (you will be prompted for the root password)
ssh-copy-id -o ProxyJump=<YOUR_USER>@<JUMP_HOST_IP> root@192.168.10.1
ssh-copy-id -o ProxyJump=<YOUR_USER>@<JUMP_HOST_IP> root@192.168.10.2
ssh-copy-id -o ProxyJump=<YOUR_USER>@<JUMP_HOST_IP> root@192.168.10.3
```

## 3. Test the Connection

```bash
# Test Jump Host
ssh pve-jump

# Test Proxmox Hosts
ssh pve1 "hostname"
ssh pve2 "hostname"
ssh pve3 "hostname"
```

If everything works without a password prompt, you are ready. ✅

## 4. Update ansible.cfg

Edit `ansible/ansible.cfg` and replace the placeholder values:

```ini
[ssh_connection]
ssh_args = -o ProxyCommand="ssh -W %h:%p <YOUR_USER>@<JUMP_HOST_IP>"
```

## 5. Run Ansible

```bash
cd proxmox-ha-cluster
ansible-playbook -i ansible/inventory/inventory.ini ansible/playbooks/setup_cluster.yml
```

## Proxmox Web UI Access (Optional)

```bash
# Build SSH tunnel
ssh -L 8012:192.168.10.1:8006 <YOUR_USER>@<JUMP_HOST_IP> -N &

# Open browser
chromium http://localhost:8012
```

---

## Troubleshooting

**Problem:** "Permission denied" on SSH
- **Solution:** Make sure your SSH key is on the jump host: `ssh-copy-id <YOUR_USER>@<JUMP_HOST_IP>`

**Problem:** Ansible cannot find hosts
- **Solution:** Check your SSH config: `cat ~/.ssh/config`

**Problem:** "Connection timeout"
- **Solution:** Make sure you are connected to the correct network (VPN if remote)
