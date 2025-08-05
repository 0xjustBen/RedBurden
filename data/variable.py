# === CONFIGURATION ===
MALLEABLE_PROFILE = "data/malleable.profile"
BLOCKLIST_FILE = "data/blocked_ips.txt"
BANNED_WORDS_FILE = "data/banned_words.txt"
WHITELISTED_IP_FILE = "data/whitelisted_ips.txt"
# =====================
# === COBALT STRIKE SERVER ===
REVERSE_PROXY_IP = ""
# ============================
DECOY_SITE = "https://www.crowdstrike.com"
# === Redirector Domain ===
C2_DOMAIN = ""
# =========================
# === Bind Domain (For Varfiant) ===
C2_BIND_PORT = "443"
# ==================================
# === FRONT DOMAIN being whitelisted ===
FRONT_DOMAIN = [""]
# ======================================
OUTPUT_FILE = "c2.conf"
#ALLOWED_COUNTRIES = ["Poland", "Switzerland", "United States", "United Kingdom"] 
ALLOWED_COUNTRIES = ["Europe", "North America"]
#ALLOWED_COUNTRIES = ["Poland", "United States", "Europe"]
# === MaxMind GeoIP License Info ===
MAXMIND_ACCOUNT_ID = ""
MAXMIND_LICENSE_KEY = ""
MAXMIND_EDITIONS = ["GeoLite2-Country", "GeoLite2-City"]
# ======================