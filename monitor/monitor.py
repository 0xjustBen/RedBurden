import geoip2.database
import geoip2.errors
import os, re, time, datetime
from data.variable import ALLOWED_COUNTRIES

# ISO codes for region support
EUROPE_ISO = {
    "AL", "AD", "AM", "AT", "AZ", "BY", "BE", "BA", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR",
    "GE", "DE", "GR", "HU", "IS", "IE", "IT", "KZ", "XK", "LV", "LI", "LT", "LU", "MT", "MD", "MC",
    "ME", "NL", "MK", "NO", "PL", "PT", "RO", "RU", "SM", "RS", "SK", "SI", "ES", "SE", "CH", "TR",
    "UA", "GB", "VA"
}

NORTH_AMERICA_ISO = {
    "AG", "BS", "BB", "BZ", "CA", "CR", "CU", "DM", "DO", "SV", "GD", "GT", "HT", "HN", "JM", "MX",
    "NI", "PA", "KN", "LC", "VC", "TT", "US"
}

def resolve_allowed_iso_countries():
    name_to_iso = {
        "Poland": "PL", "Switzerland": "CH", "United States": "US", "United Kingdom": "GB",
        "France": "FR", "Germany": "DE", "Italy": "IT", "Spain": "ES", "Canada": "CA", "Mexico": "MX",
        "Austria": "AT", "Belgium": "BE", "Netherlands": "NL", "Sweden": "SE", "Norway": "NO", "Finland": "FI",
        "Denmark": "DK", "Ireland": "IE", "Portugal": "PT", "Czech Republic": "CZ", "Hungary": "HU"
        # Extend as needed
    }

    allowed_iso = set()
    for entry in ALLOWED_COUNTRIES:
        entry_lower = entry.strip().lower()
        if entry_lower == "europe":
            allowed_iso.update(EUROPE_ISO)
        elif entry_lower == "north america":
            allowed_iso.update(NORTH_AMERICA_ISO)
        else:
            iso = name_to_iso.get(entry)
            if iso:
                allowed_iso.add(iso)
            else:
                print(f"[!] Warning: Unknown country '{entry}'")

    return allowed_iso

def log_to_file(msg: str):
    log_file = "log/access_log.txt"
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {msg}\n"
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    with open(log_file, "a") as f:
        f.write(line)

def track_and_geolocate_ip(access_log, profile):
    db_path = "/var/lib/GeoIP/GeoLite2-City.mmdb"
    if not os.path.exists(db_path):
        print(f"[!] MaxMind DB not found at {db_path}")
        return

    allowed_uris = set(profile.get("uris", []))
    expected_ua = profile.get("useragent")
    allowed_iso_countries = resolve_allowed_iso_countries()

    try:
        reader = geoip2.database.Reader(db_path)
    except Exception as e:
        print(f"[!] Failed to open MaxMind DB: {e}")
        return

    with open(access_log, "r") as f:
        f.seek(0, os.SEEK_END)

        while True:
            line = f.readline()
            if not line:
                time.sleep(1)
                continue

            log_pattern = r'(\S+) - - \[.*?\] "(\S+) (\S+) \S+" \d+ \d+ ".*?" "(.*?)"'
            match = re.match(log_pattern, line)
            if not match:
                continue

            ip = match.group(1)
            method = match.group(2)
            uri = match.group(3)
            user_agent = match.group(4)

            try:
                response = reader.city(ip)
                country = response.country.name or "Unknown"
                iso_code = response.country.iso_code or "ZZ"
                city = response.city.name or "Unknown"
            except geoip2.errors.AddressNotFoundError:
                country = "Unknown"
                iso_code = "ZZ"
                city = "Unknown"
            except Exception as e:
                err_msg = f"[!] Error resolving IP {ip}: {e}"
                print(err_msg)
                log_to_file(err_msg)
                continue

            ua_match = "MATCH" if (expected_ua and expected_ua.lower() in user_agent.lower()) else "NO MATCH"
            uri_match = "ALLOWED" if uri in allowed_uris else "NOT ALLOWED"

            result_msg = (
                f"[+] IP: {ip} - {country} ({iso_code}), {city} | "
                f"User-Agent: {ua_match} | URI: {uri_match} ({uri})"
            )
            print(result_msg)
            log_to_file(result_msg)

            if iso_code not in allowed_iso_countries:
                warn_msg = f"[!] IP {ip} from {country} is outside allowed regions."
                print(warn_msg)
                log_to_file(warn_msg)

    reader.close()