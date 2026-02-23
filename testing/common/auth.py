from dotenv import load_dotenv
import os
load_dotenv()
from proxmoxer import ProxmoxAPI
from sshtunnel import SSHTunnelForwarder

def enhanceConnection():
    global tunnel

    SSH_HOST = os.getenv("SSH_HOST", "141.19.143.144")
    SSH_USER = os.getenv("SSH_USER")
    SSH_PASSWORD = os.getenv("SSH_PASSWORD")

    LOCAL_PORT = int(os.getenv("LOCAL_PORT", "8011"))
    REMOTE_HOST = os.getenv("REMOTE_HOST", "192.168.10.1")
    REMOTE_PORT = int(os.getenv("REMOTE_PORT", "8006"))

    if SSH_PASSWORD is None:
        raise RuntimeError("Environment variable SSH_PASSWORD is not set")

    tunnel = SSHTunnelForwarder(
        (SSH_HOST, 22),
        ssh_username=SSH_USER,
        ssh_password=SSH_PASSWORD,
        local_bind_address=("0.0.0.0", LOCAL_PORT),
        remote_bind_address=(REMOTE_HOST, REMOTE_PORT),
    )
    tunnel.start()
    
    PROXMOX_HOST = os.getenv("PROXMOX_HOST", "127.0.0.1")
    PROXMOX_PORT = int(os.getenv("PROXMOX_PORT", str(LOCAL_PORT)))
    PROXMOX_USER = os.getenv("PROXMOX_USER")
    PROXMOX_TOKEN_NAME = os.getenv("PROXMOX_TOKEN_NAME")
    PROXMOX_TOKEN_VALUE = os.getenv("PROXMOX_TOKEN_VALUE")

    if PROXMOX_TOKEN_VALUE is None:
        raise RuntimeError("Environment variable PROXMOX_TOKEN_VALUE is not set")

    prox = ProxmoxAPI(
        PROXMOX_HOST,
        port=PROXMOX_PORT,
        user=PROXMOX_USER,
        token_name=PROXMOX_TOKEN_NAME,
        token_value=PROXMOX_TOKEN_VALUE,
        verify_ssl=False,
    )

    return prox


def main():
    prox = enhanceConnection()
    print("Tunnel running on port: ", tunnel.local_bind_port)
    print("Proxmox version: ", prox.version.get())


if __name__ == "__main__":
    main()