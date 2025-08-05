import subprocess

def check_and_install_certbot():
    try:
        subprocess.run(["certbot", "--version"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print("[+] Certbot is already installed.")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("[!] Certbot is not installed. Installing Certbot and dependencies...")
        subprocess.run(["sudo", "apt-get", "update"], check=True)
        subprocess.run([
            "sudo", "apt-get", "install", "-y",
            "certbot",
            "python3-certbot-nginx",
            "python3-venv"
        ], check=True)
        print("[+] Certbot and dependencies installed.")