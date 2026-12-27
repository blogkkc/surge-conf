#!/usr/bin/env python3
"""
Build a Surge-compatible GeoIP Country.mmdb containing only MY + CN.

Sources (downloaded at build time, see README in this folder):
- CN IPv4: 17mon/china_ip_list (china_ip_list.txt)
- CN IPv6: gaoyifan/china-operator-ip (china6.txt)
- MY IPv4/IPv6: the APNIC, ARIN, RIPE NCC and LACNIC delegated files,
  country code MY, status allocated / assigned. Several RIRs are read
  because MY holders also receive allocations from RIRs outside their
  region. AFRINIC is deliberately omitted: its delegated file contains
  no MY records (checked 2026-12-13 for MY/US) and its server drops TLS
  connections from GitHub Actions runners.

Output: Country.mmdb in GeoLite2-Country format
  record = {country: {iso_code, geoname_id, names},
            registered_country: {...}, continent: {...}}

Only MY and CN are in the database (no US, by owner decision
2026-12-28). Any other IP returns no country, which is what this
profile wants:
  GEOIP,MY,no-resolve   (in malaysia.conf, DIRECT)
  GEOIP,CN,🏠 Domestic,no-resolve
  FINAL,🐟 Fallback

Insert order is CN, then MY: where a curated CN range overlaps an RIR
MY allocation, the RIR allocation wins.
"""
import ipaddress
import time
import urllib.error
import urllib.request
from pathlib import Path

from netaddr import IPSet
from mmdb_writer import MMDBWriter

HERE = Path(__file__).parent

CN_V4_URL = "https://raw.githubusercontent.com/17mon/china_ip_list/master/china_ip_list.txt"
CN_V6_URL = "https://raw.githubusercontent.com/gaoyifan/china-operator-ip/ip-lists/china6.txt"
RIR_URLS = [
    "https://ftp.apnic.net/apnic/stats/apnic/delegated-apnic-latest",
    "https://ftp.arin.net/pub/stats/arin/delegated-arin-extended-latest",
    "https://ftp.ripe.net/ripe/stats/delegated-ripencc-latest",
    "https://ftp.lacnic.net/pub/stats/lacnic/delegated-lacnic-latest",
    # No AFRINIC: zero MY records there, and ftp.afrinic.net drops
    # TLS from GitHub Actions runners (SSL UNEXPECTED_EOF).
]

RECORDS = {
    "CN": {
        "country": {"iso_code": "CN", "geoname_id": 1814991,
                    "names": {"en": "China", "zh-CN": "中国"}},
        "registered_country": {"iso_code": "CN", "geoname_id": 1814991,
                               "names": {"en": "China", "zh-CN": "中国"}},
        "continent": {"code": "AS", "geoname_id": 6255147,
                      "names": {"en": "Asia", "zh-CN": "亚洲"}},
    },
    "MY": {
        "country": {"iso_code": "MY", "geoname_id": 1733045,
                    "names": {"en": "Malaysia", "zh-CN": "马来西亚"}},
        "registered_country": {"iso_code": "MY", "geoname_id": 1733045,
                               "names": {"en": "Malaysia", "zh-CN": "马来西亚"}},
        "continent": {"code": "AS", "geoname_id": 6255147,
                      "names": {"en": "Asia", "zh-CN": "亚洲"}},
    },
}

# Sample IPs that must resolve as labelled after every build.
# None means "no country" (US and other countries are not in this DB).
SAMPLES = {
    "223.5.5.5": "CN",          # Alibaba DNS
    "2001:250::1": "CN",
    "1.9.0.1": "MY",
    "2001:c18::1": "MY",
    "8.8.8.8": None,            # Google DNS (US, deliberately absent)
    "1.1.1.1": None,            # Cloudflare DNS (AU, absent)
}


def fetch(url, attempts=4):
    # RIR FTP-over-HTTPS endpoints occasionally drop the TLS connection
    # mid-handshake (SSL UNEXPECTED_EOF); retry with backoff.
    last = None
    for i in range(attempts):
        req = urllib.request.Request(
            url, headers={"User-Agent": "blogkkc-surge-conf-geoip-build"})
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                return resp.read().decode("utf-8", errors="replace")
        except (urllib.error.URLError, ConnectionError, TimeoutError) as e:
            last = e
            print(f"fetch {url} failed ({e}); retry {i + 1}/{attempts}")
            time.sleep(5 * (i + 1))
    raise last


def load_cidr_text(text):
    return [line.strip() for line in text.splitlines()
            if line.strip() and not line.strip().startswith("#")]


def load_rir(text, nets):
    """Append MY networks from one RIR delegated file into nets dict."""
    for line in text.splitlines():
        parts = line.split("|")
        if len(parts) < 7 or parts[1] != "MY":
            continue
        if parts[6] not in ("allocated", "assigned"):
            continue
        if parts[2] == "ipv4":
            start = ipaddress.IPv4Address(parts[3])
            end = start + int(parts[4]) - 1
            nets["MY"].extend(
                str(net) for net in ipaddress.summarize_address_range(start, end))
        elif parts[2] == "ipv6":
            nets["MY"].append(f"{parts[3]}/{parts[4]}")


def main():
    nets = {"CN": [], "MY": []}
    nets["CN"] += load_cidr_text(fetch(CN_V4_URL))
    nets["CN"] += load_cidr_text(fetch(CN_V6_URL))
    for url in RIR_URLS:
        load_rir(fetch(url), nets)

    writer = MMDBWriter(ip_version=6, database_type="GeoLite2-Country",
                        ipv4_compatible=True, languages=["en", "zh-CN"])
    for cc in ("CN", "MY"):
        merged = IPSet(nets[cc])
        print(f"{cc}: {len(nets[cc])} source networks, "
              f"{len(list(merged.iter_cidrs()))} merged CIDRs")
        writer.insert_network(merged, RECORDS[cc])

    out = HERE / "Country.mmdb"
    writer.to_db_file(str(out))
    print(f"Wrote {out} ({out.stat().st_size} bytes)")

    # Verify the written database before anyone commits it.
    import maxminddb
    with maxminddb.open_database(str(out)) as reader:
        for ip, want in SAMPLES.items():
            got = (reader.get(ip) or {}).get("country", {}).get("iso_code")
            status = "ok" if got == want else "MISMATCH"
            print(f"  {ip} -> {got} (want {want}) {status}")
            if got != want:
                raise SystemExit(f"sample check failed: {ip} -> {got}, want {want}")
    print("All sample checks passed.")


if __name__ == "__main__":
    main()
