import os 
import subprocess

from data.variable import (
    MALLEABLE_PROFILE,
    BLOCKLIST_FILE,
    BANNED_WORDS_FILE,
    OUTPUT_FILE,
)
from config.whitelisted_config import (
    generate_ip_whitelist,  # import your function here
    setup_cronjob
)
from install.certbot import (
    check_and_install_certbot 
)
from install.nginx import (
    check_and_install_nginx
)
from install.maxmind import (
    check_and_install_maxmind_nginx_module, install_geoip2_and_configure
)
from config.geoblock_config import (
    write_geoblock_conf    
)
from config.nginx_config import (
    deploy_nginx_config, generate_nginx_config 
)
from config.profile import (
    extract_profile, load_blocked_ips, load_banned_words
)
from config.ssl import (
    obtain_ssl_certificate, stop_apache
)
from monitor.monitor import track_and_geolocate_ip

def ensure_venv():
    import sys, os, subprocess

    venv_path = os.path.join(os.path.dirname(__file__), "venv")
    python_bin = os.path.join(venv_path, "bin", "python")

    in_venv = (
        hasattr(sys, "real_prefix") or
        (hasattr(sys, "base_prefix") and sys.base_prefix != sys.prefix)
    )

    if not in_venv:
        if not os.path.exists(python_bin):
            print("[!] Virtual environment not found. Creating it now...")
            subprocess.run([sys.executable, "-m", "venv", venv_path], check=True)
            pip_bin = os.path.join(venv_path, "bin", "pip")
            print("[*] Upgrading pip...")
            subprocess.run([pip_bin, "install", "--upgrade", "pip"], check=True)
            print("[*] Installing requirements from requirements.txt...")
            result = subprocess.run([pip_bin, "install", "-r", "requirements.txt"], capture_output=True, text=True)
            print(result.stdout)
            print(result.stderr)
            if result.returncode != 0:
                print("[!] Pip install failed. Exiting.")
                sys.exit(1)
            print("[+] Virtual environment created and dependencies installed.")

        print(f"[*] Re-launching script inside virtual environment: {python_bin}")
        os.execv(python_bin, [python_bin] + sys.argv)

# Run the venv check and re-exec if needed BEFORE importing anything else
ensure_venv()

def setup_venv():
    venv_path = "venv"
    python_bin = os.path.join(venv_path, "bin", "python")
    pip_bin = os.path.join(venv_path, "bin", "pip")

    if not os.path.isdir(venv_path):
        print("[*] Creating virtual environment...")
        subprocess.run(["sudo", "apt-get", "install", "-y", "python3-venv"], check=True)
        subprocess.run(["python3", "-m", "venv", venv_path], check=True)
        print("[+] Virtual environment created.")

    print("[*] Installing requirements...")
    subprocess.run([pip_bin, "install", "--upgrade", "pip"], check=True)
    subprocess.run([pip_bin, "install", "-r", "requirements.txt"], check=True)
    print("[+] Requirements installed.")

def main():
    ensure_venv()
    setup_venv()
    check_and_install_maxmind_nginx_module()
    check_and_install_certbot()
    check_and_install_nginx()
    install_geoip2_and_configure()
    write_geoblock_conf()
    stop_apache()
    obtain_ssl_certificate()

    print("[*] Extracting profile...")
    profile = extract_profile(MALLEABLE_PROFILE)
    print("[*] Loading blocked IPs...")
    blocked_ips = load_blocked_ips(BLOCKLIST_FILE)
    print("[*] Loading banned words...")
    banned_words = load_banned_words(BANNED_WORDS_FILE)

    print("[*] Generating IP whitelist...")
    whitelisted_ips = generate_ip_whitelist()

    print(f"[*] Generating config with {len(blocked_ips)} blocked IPs, {len(banned_words)} banned words, and {len(whitelisted_ips)} whitelisted IPs...")
    config = generate_nginx_config(profile, blocked_ips, banned_words, whitelisted_ips)

    with open(OUTPUT_FILE, "w") as f:
        f.write(config)

    deploy_nginx_config()
    setup_cronjob()

    print("[*] Monitoring access log for IPs...")
    track_and_geolocate_ip("/var/log/nginx/cobalt_access.log", profile)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"[!] Fatal error: {e}")