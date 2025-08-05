import os 
import subprocess
from data.variable import ( 
    FRONT_DOMAIN, 
    WHITELISTED_IP_FILE 
)
def generate_ip_whitelist():
    import socket
    import os

    resolved_ips = set()

    # If FRONT_DOMAIN is a list of hostnames, iterate directly; else, treat as single string
    domains = FRONT_DOMAIN if isinstance(FRONT_DOMAIN, (list, tuple)) else [FRONT_DOMAIN]

    for fqdn in domains:
        try:
            ip_list = socket.gethostbyname_ex(fqdn)[2]
            print(f"[+] {fqdn} resolved to: {ip_list}")
            resolved_ips.update(ip_list)
        except Exception as e:
            print(f"[!] Failed to resolve {fqdn}: {e}")

    if not resolved_ips:
        print("[!] No IPs resolved. Skipping whitelist update.")
        return []

    os.makedirs(os.path.dirname(WHITELISTED_IP_FILE), exist_ok=True)

    with open(WHITELISTED_IP_FILE, "w") as f:
        for ip in sorted(resolved_ips):
            f.write(f"{ip}\n")

    print(f"[+] Updated whitelist at {WHITELISTED_IP_FILE}")

    return list(resolved_ips) 

def setup_cronjob():
    cron_path = "/etc/cron.d/whitelist_refresh"
    job = f"*/30 * * * * root /usr/bin/python3 /path/to/whitelisted_config.py\n"

    if not os.path.exists(cron_path):
        with open("/tmp/whitelist_cron", "w") as f:
            f.write(job)
        subprocess.run(["sudo", "mv", "/tmp/whitelist_cron", cron_path], check=True)
        print("[+] Cronjob for whitelist added.")