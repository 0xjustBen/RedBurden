import subprocess
import os
import uuid

from data.variable import (
    REVERSE_PROXY_IP, C2_DOMAIN, DECOY_SITE, OUTPUT_FILE, C2_BIND_PORT
)

def generate_nginx_config(profile, blocked_ips, banned_words, whitelisted_ips):
    unique_id = str(uuid.uuid4())[:8]

    uri_checks = "\n".join([
        f'    if ($request_uri ~* "^{uri}") {{ set $uri_allowed 1; }}'
        for uri in profile['uris']
    ])

    profile_uris = " ".join(profile['uris'])
    uri_locations = "\n".join([
        f"""
    location ~* ^{uri} {{
        proxy_pass https://{REVERSE_PROXY_IP}:{C2_BIND_PORT};
        proxy_set_header Host {profile['host'] or '$host'};
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header User-Agent "{profile['useragent'] or '$http_user_agent'}";
        proxy_set_header Range "";
        proxy_set_header Accept-Ranges bytes;
        client_max_body_size 50M;
        proxy_buffer_size 128k;
        proxy_buffers 4 256k;
        proxy_busy_buffers_size 256k;
        proxy_connect_timeout 90s;
        proxy_send_timeout 90s;
        proxy_read_timeout 120s;
        send_timeout 120s;
    }}
        """.strip()
        for uri in profile['uris']
    ])

    whitelist_block = "\n".join([f"    allow {ip};" for ip in sorted(whitelisted_ips)])
    blocked_block = "\n".join([f"    deny {ip};" for ip in sorted(blocked_ips)])
    access_control = f"""
    {whitelist_block}
    {blocked_block}
    """.strip()

    banned_pattern = "|".join(banned_words)
    banned_if_block = ""
    if banned_pattern:
        banned_if_block = f"""
    if ($request_uri ~* "{banned_pattern}") {{
        return 403;
    }}
    if ($http_user_agent ~* "{banned_pattern}") {{
        return 403;
    }}""".rstrip()

    profile_user_agent = profile['useragent']

    return f"""
log_format cobalt_{unique_id} '$remote_addr - $remote_user [$time_local] '
                  '"$request" $status $body_bytes_sent '
                  '"$http_referer" "$http_user_agent"';

server {{
    listen 80;
    server_name {C2_DOMAIN};

    location /.well-known/acme-challenge/ {{
        root /var/www/html;
    }}

    location / {{
        return 301 https://$host$request_uri;
    }}
}}

server {{
    listen 443 ssl;
    server_name {C2_DOMAIN};

    ssl_certificate /etc/letsencrypt/live/{C2_DOMAIN}/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/{C2_DOMAIN}/privkey.pem;
    include /etc/letsencrypt/options-ssl-nginx.conf;
    ssl_dhparam /etc/letsencrypt/ssl-dhparams.pem;

    {access_control}

    if ($osa_geoblocked = 1) {{
        return 451;
    }}

    {banned_if_block}

    set $profile_user_agent "{profile_user_agent}";
    set $profile_uris "{profile_uris}";

    if ($http_user_agent != $profile_user_agent) {{
        return 403;
    }}

    set $uri_allowed 0;
    {uri_checks}

    if ($uri_allowed = 0) {{
        return 301 {DECOY_SITE};
    }}

    access_log /var/log/nginx/cobalt_access.log cobalt_{unique_id};

    location / {{
        return 301 {DECOY_SITE};
    }}

    {uri_locations}
}}
""".strip()


def deploy_nginx_config():
    try:
        conf_path = f"/etc/nginx/sites-available/{OUTPUT_FILE}"
        enabled_path = f"/etc/nginx/sites-enabled/{OUTPUT_FILE}"

        subprocess.run(["sudo", "mv", OUTPUT_FILE, conf_path], check=True)

        if os.path.exists(enabled_path):
            subprocess.run(["sudo", "rm", enabled_path], check=True)

        subprocess.run(["sudo", "ln", "-s", conf_path, enabled_path], check=True)
        subprocess.run(["sudo", "nginx", "-t"], check=True)
        subprocess.run(["sudo", "systemctl", "reload", "nginx"], check=True)

        print("[+] Nginx reloaded.")
    except subprocess.CalledProcessError as e:
        print(f"[!] Deployment error: {e}")
        exit(1)