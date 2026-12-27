# GEOIP Database — MY + CN

Self-built Surge GeoIP database containing only Malaysia and China.
Any other IP (including US) returns no country.

File: `Country.mmdb`, MaxMind GeoLite2-Country format, Surge-ready.
About 222 KB: CN ~8.8k merged CIDRs, MY ~1.1k (IPv4 + IPv6).

## Data sources

- CN IPv4: `17mon/china_ip_list`
- CN IPv6: `gaoyifan/china-operator-ip` (`china6.txt`)
- MY IPv4/IPv6: the APNIC, ARIN, RIPE NCC and LACNIC delegated files,
  country code `MY`, status `allocated` / `assigned`. Several RIRs
  are read because MY holders also receive allocations from RIRs
  outside their region. AFRINIC is omitted on purpose: its delegated
  file has no MY records and its server drops TLS connections from
  GitHub Actions runners.

Insert order is CN, then MY: where a curated CN range overlaps an RIR
MY allocation, the RIR allocation wins.

## Use in Surge

`profile.conf` points at this database (published to Pages by
`scripts/build.py`, which copies it to `dist/geoip/`):

```
[General]
geoip-maxmind-url = https://blogkkc.github.io/surge-conf/geoip/Country.mmdb
disable-geoip-db-auto-update = false

[Rule]
# malaysia.conf (DIRECT): GEOIP,MY,no-resolve
GEOIP,CN,🏠 Domestic,no-resolve
FINAL,🐟 Fallback,dns-failed
```

Malaysia IPs go direct, China IPs follow the Domestic group, and
everything else falls through to Fallback. `GEOIP` rules for any
other country will not match with this database.

## Build locally

```bash
pip install mmdb_writer netaddr maxminddb
python3 geoip/build_geoip.py
```

The script downloads all sources itself, writes `geoip/Country.mmdb`,
and verifies sample IPs (CN / MY IPv4 and IPv6, plus US/AU negatives)
before exiting.

## Auto-update

`.github/workflows/geoip.yml` rebuilds the database every Sunday
00:00 UTC (and on manual dispatch), committing `Country.mmdb` only
when it changed, then explicitly triggers Build & Deploy so Pages
serves the new database (a bot push alone does not trigger it).
