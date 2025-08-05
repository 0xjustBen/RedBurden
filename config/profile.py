import re
import ipaddress

def extract_profile(profile_path):
    with open(profile_path, "r") as f:
        content = f.read()
    uris = re.findall(r'set uri "([^"]+)"', content)
    user_agent = re.search(r'set useragent "([^"]+)"', content)
    host_header = re.search(r'set host_header "([^"]+)"', content)
    return {
        "uris": uris,
        "useragent": user_agent.group(1) if user_agent else None,
        "host": host_header.group(1) if host_header else None,
    }

def load_blocked_ips(txt_file):
    valid_ips = []
    with open(txt_file, "r") as f:
        for line in f:
            ip = line.strip()
            if ip and not ip.startswith("#"):
                try:
                    ipaddress.ip_address(ip)
                    valid_ips.append(ip)
                except ValueError:
                    print(f"[!] Skipping invalid IP: {ip}")
    return valid_ips


def load_banned_words(txt_file):
    words = []
    with open(txt_file, "r") as f:
        for line in f:
            w = line.strip()
            if w and not w.startswith("#"):
                words.append(re.escape(w))
    return words

def load_whitelisted_ips(path):
    try:
        with open(path, "r") as f:
            return {line.strip() for line in f if line.strip()}
    except FileNotFoundError:
        return set()