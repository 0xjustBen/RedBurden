import subprocess

def check_and_install_nginx():
    try:
        subprocess.run(["nginx", "-v"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print("[+] Nginx is already installed.")
    except subprocess.CalledProcessError:
        print("[!] Nginx is not installed. Installing Nginx...")
        subprocess.run(["sudo", "apt-get", "update"], check=True)
        subprocess.run(["sudo", "apt-get", "install", "-y", "nginx"], check=True)
        print("[+] Nginx installed.")
