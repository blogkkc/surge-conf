# surge-conf

Surge overseas / return-to-China configuration with self-hosted rule sets,
published via GitHub Pages: <https://blogkkc.github.io/surge-conf/>

## Import

- **Managed profile (auto-updates every 6 hours):**
  `https://blogkkc.github.io/surge-conf/surge.conf`
- **Direct profile (no managed header, edit nodes locally):**
  `https://raw.githubusercontent.com/blogkkc/surge-conf/main/profile.conf`

No nodes are included. Every group defaults to `DIRECT`; add your own nodes
locally in Surge and point the groups at them.

## Policy groups

| Group | Default | Purpose |
| --- | --- | --- |
| 🇨🇳 China | DIRECT | Return-to-China line |
| 🎯 Overseas | DIRECT | Overseas line |
| 🏠 Domestic | DIRECT, 🇨🇳 China | Domestic domains (Loyalsoldier direct + China IPs) |
| 🎬 Streaming | DIRECT, 🎯 Overseas | Overseas streaming |
| 🤖 AI | DIRECT, 🎯 Overseas | AI services |
| 🐟 Fallback | DIRECT, 🎯 Overseas | Everything else (`FINAL`) |

Custom inline rule sets in `profile.conf`: CustomChina (5: Ximalaya
`ximalaya.com`/`xmcdn.com`, Douyin `amemv.com`, `douyinvod.com`,
`aweme.snssdk.com`), CustomDirect (2: `lan`, `home.arpa`),
CustomOverseas (3: `login.microsoftonline.com`,
`outlook.office365.com` for US school-email login, plus a placeholder).

## Rule sets

13 `.conf` rule sets in total. Vendored third-party lists live in
`rules/remote/` (Sukka / Loyalsoldier); hand-maintained custom sets
live in `rules/custom/` (`ai.conf`, `stream.conf`, `malaysia.conf`)
and are **not** touched by the upstream sync. Both are compiled by CI
into `dist/*.conf` and served from Pages. See `NOTICE.md` for sources
and licenses.

| File | Entries | Source | Policy |
| --- | ---: | --- | --- |
| `reject-drop.conf` | 31 | Sukka | REJECT-DROP |
| `domainset-reject.conf` | 152,571 | Sukka | REJECT (DOMAIN-SET) |
| `reject.conf` | 377 | Sukka | REJECT |
| `reject-no-drop.conf` | 51 | Sukka | REJECT-NO-DROP |
| `ai.conf` | 3 | Custom (Muse only) | 🤖 AI |
| `stream.conf` | 13 | Custom (YouTube only) | 🎬 Streaming |
| `apple-cdn.conf` | 159 | Sukka | DIRECT (DOMAIN-SET) |
| `apple-services.conf` | 25 | Sukka | 🎯 Overseas |
| `apple-services-ip.conf` | 10 | Sukka | 🎯 Overseas |
| `domainset-direct.conf` | 108,094 | Loyalsoldier | 🏠 Domestic (DOMAIN-SET) |
| `reject-ip.conf` | 780 | Sukka | REJECT-DROP |
| `china-ip.conf` | 3,865 | Sukka | 🏠 Domestic |
| `malaysia.conf` | 19 | Custom (Malaysia + WhatsApp, GEOIP,MY) | DIRECT |

Upstream lists are mirrored copies, synced automatically once a day
(18:00 UTC) by `.github/workflows/sync.yml`: it pulls Sukka + Loyalsoldier,
builds and validates, and only commits if everything passes. Entry counts
above drift as upstream changes.

## GeoIP database

Self-built MY + CN database (no US), `geoip/Country.mmdb`
(~222 KB, GeoLite2-Country format), published at
`https://blogkkc.github.io/surge-conf/geoip/Country.mmdb` and wired in
`profile.conf` via `geoip-maxmind-url`. Malaysia IPs go direct
(`GEOIP,MY` in `malaysia.conf`), China IPs follow 🏠 Domestic
(`GEOIP,CN`, covering IPv6 and gaps `china-ip.conf` misses), and every
other country returns no result and falls through to 🐟 Fallback.
Rebuilt every Sunday 00:00 UTC by `.github/workflows/geoip.yml`;
see `geoip/README.md` for sources.

## Repository layout

```
profile.conf            the profile (full rule URLs, importable directly)
rules/remote/*          vendored third-party rule sets (Sukka / Loyalsoldier)
rules/custom/*          hand-maintained sets (ai / stream / malaysia, not synced)
geoip/                  self-built MY+CN GeoIP database + build script
scripts/build.py        compiles rules -> dist/*.conf + dist/surge.conf + index
scripts/sync_upstream.py daily Sukka + Loyalsoldier mirror (custom sets excluded)
scripts/validate.py     validates the generated profile
.github/workflows/      build+validate+publish on push; daily upstream sync;
                        weekly GeoIP rebuild (Sundays 00:00 UTC)
dist/                   build output (committed; CI regenerates it)
```

## Updating

Edit `profile.conf`, `rules/custom/*` (hand-maintained) or
`rules/remote/*` (mirrored — prefer waiting for the daily sync), push
`main`, and CI rebuilds and
republishes Pages. Surge re-downloads rule sets on their own update interval
(default 24h); update the configuration in the app to apply immediately.

Local build / validation:

```bash
SITE_URL=https://blogkkc.github.io/surge-conf python3 scripts/build.py
python3 scripts/validate.py dist/surge.conf
```

## Security

This repo is public: never commit node passwords, subscription URLs, or
credentials. Keep nodes in Surge locally or in private storage.
