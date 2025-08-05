import subprocess
from data.variable import (
    MAXMIND_ACCOUNT_ID, MAXMIND_LICENSE_KEY, MAXMIND_EDITIONS
)

def check_and_install_maxmind_nginx_module():
    packages = [
        "libmaxminddb0",
        "libmaxminddb-dev",
        "mmdb-bin"
    ]
    for pkg in packages:
        try:
            subprocess.run(["dpkg", "-s", pkg], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"[+] {pkg} is already installed. Skipping.")
        except subprocess.CalledProcessError:
            print(f"[!] {pkg} not found. Installing...")
            subprocess.run(["sudo", "apt-get", "install", "-y", pkg], check=True)
            print(f"[+] {pkg} installed successfully.")

def install_geoip2_and_configure():
    subprocess.run(["sudo", "apt", "install", "-y", "geoipupdate", "libnginx-mod-http-geoip2"], check=True)
    geoip_conf = f"""AccountID  {MAXMIND_ACCOUNT_ID}
LicenseKey {MAXMIND_LICENSE_KEY}
EditionIDs {' '.join(MAXMIND_EDITIONS)}
"""
    with open("/tmp/GeoIP.conf", "w") as f:
        f.write(geoip_conf)
    subprocess.run(["sudo", "mv", "/tmp/GeoIP.conf", "/etc/GeoIP.conf"], check=True)
    subprocess.run(["sudo", "geoipupdate"], check=True)
    print("[+] GeoIP2 database updated.")