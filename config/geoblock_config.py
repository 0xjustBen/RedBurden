import subprocess
from data.variable import ALLOWED_COUNTRIES

import subprocess
from data.variable import ALLOWED_COUNTRIES

def write_geoblock_conf():
    # Full ISO 3166-1 alpha-2 mapping of country names to codes
    name_to_iso = {
        # Europe
        "Albania": "AL", "Andorra": "AD", "Armenia": "AM", "Austria": "AT", "Azerbaijan": "AZ",
        "Belarus": "BY", "Belgium": "BE", "Bosnia and Herzegovina": "BA", "Bulgaria": "BG",
        "Croatia": "HR", "Cyprus": "CY", "Czech Republic": "CZ", "Denmark": "DK", "Estonia": "EE",
        "Finland": "FI", "France": "FR", "Georgia": "GE", "Germany": "DE", "Greece": "GR",
        "Hungary": "HU", "Iceland": "IS", "Ireland": "IE", "Italy": "IT", "Kazakhstan": "KZ",
        "Kosovo": "XK", "Latvia": "LV", "Liechtenstein": "LI", "Lithuania": "LT", "Luxembourg": "LU",
        "Malta": "MT", "Moldova": "MD", "Monaco": "MC", "Montenegro": "ME", "Netherlands": "NL",
        "North Macedonia": "MK", "Norway": "NO", "Poland": "PL", "Portugal": "PT", "Romania": "RO",
        "Russia": "RU", "San Marino": "SM", "Serbia": "RS", "Slovakia": "SK", "Slovenia": "SI",
        "Spain": "ES", "Sweden": "SE", "Switzerland": "CH", "Turkey": "TR", "Ukraine": "UA",
        "United Kingdom": "GB", "Vatican City": "VA",
        # North America
        "Antigua and Barbuda": "AG", "Bahamas": "BS", "Barbados": "BB", "Belize": "BZ", "Canada": "CA",
        "Costa Rica": "CR", "Cuba": "CU", "Dominica": "DM", "Dominican Republic": "DO", "El Salvador": "SV",
        "Grenada": "GD", "Guatemala": "GT", "Haiti": "HT", "Honduras": "HN", "Jamaica": "JM",
        "Mexico": "MX", "Nicaragua": "NI", "Panama": "PA", "Saint Kitts and Nevis": "KN",
        "Saint Lucia": "LC", "Saint Vincent and the Grenadines": "VC", "Trinidad and Tobago": "TT",
        "United States": "US"
    }

    # ISO sets for regions
    europe_iso = {
        "AL", "AD", "AM", "AT", "AZ", "BY", "BE", "BA", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR",
        "GE", "DE", "GR", "HU", "IS", "IE", "IT", "KZ", "XK", "LV", "LI", "LT", "LU", "MT", "MD", "MC",
        "ME", "NL", "MK", "NO", "PL", "PT", "RO", "RU", "SM", "RS", "SK", "SI", "ES", "SE", "CH", "TR",
        "UA", "GB", "VA"
    }

    north_america_iso = {
        "AG", "BS", "BB", "BZ", "CA", "CR", "CU", "DM", "DO", "SV", "GD", "GT", "HT", "HN", "JM", "MX",
        "NI", "PA", "KN", "LC", "VC", "TT", "US"
    }

    allowed_iso = set()

    for entry in ALLOWED_COUNTRIES:
        if entry.lower() == "europe":
            allowed_iso.update(europe_iso)
        elif entry.lower() == "north america":
            allowed_iso.update(north_america_iso)
        else:
            iso = name_to_iso.get(entry)
            if iso:
                allowed_iso.add(iso)
            else:
                print(f"[!] Warning: No ISO code found for '{entry}'")

    geo_block_conf = f"""
geoip2 /var/lib/GeoIP/GeoLite2-Country.mmdb {{
  $geoip2_data_country_iso_code country iso_code;
}}

map $geoip2_data_country_iso_code $osa_geoblocked {{
""" + "\n".join([f"  {code} 0;" for code in sorted(allowed_iso)]) + """
  default 1;
}
""".strip()

    with open("/tmp/geoblock.conf", "w") as f:
        f.write(geo_block_conf)
    subprocess.run(["sudo", "mv", "/tmp/geoblock.conf", "/etc/nginx/conf.d/geoblock.conf"], check=True)
    print("[+] Created /etc/nginx/conf.d/geoblock.conf")