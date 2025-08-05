import subprocess
import os
from data.variable import C2_DOMAIN

def stop_apache():
    try:
        subprocess.run(["sudo", "systemctl", "stop", "apache2"], check=True)
        subprocess.run(["sudo", "systemctl", "disable", "apache2"], check=True)
        print("[+] Apache2 stopped and disabled.")
    except subprocess.CalledProcessError:
        print("[!] Apache2 not running or already disabled.")

def obtain_ssl_certificate():
    cert_dir = f"/etc/letsencrypt/live/{C2_DOMAIN}"
    if os.path.exists(cert_dir) and os.path.exists(f"{cert_dir}/fullchain.pem") and os.path.exists(f"{cert_dir}/privkey.pem"):
        print("[+] SSL certificate already exists.")
        return
    print("[*] Requesting new SSL cert...")
    subprocess.run(["sudo", "certbot", "--nginx", "-d", C2_DOMAIN, "-n", "--register-unsafely-without-email", "--agree-tos"], check=True)
    print("[+] SSL cert obtained.")