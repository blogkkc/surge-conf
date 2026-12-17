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

Custom inline rule sets in `profile.conf`: CustomChina (Ximalaya, Douyin:
`amemv.com`, `douyinvod.com`, `aweme.snssdk.com`), CustomDirect, CustomOverseas.

## Rule sets

Vendored third-party lists live in `rules/remote/`, are compiled by CI into
`dist/*.list`, and are served from Pages. See `NOTICE.md` for sources and
licenses.

| File | Entries | Source | Policy |
| --- | ---: | --- | --- |
| `reject-drop.list` | 32 | Sukka | REJECT-DROP |
| `reject-domainset.list` | 151,584 | Sukka | REJECT (DOMAIN-SET) |
| `reject.list` | 378 | Sukka | REJECT |
| `reject-no-drop.list` | 52 | Sukka | REJECT-NO-DROP |
| `ai.list` | 61 | Sukka | 🤖 AI |
| `stream.list` | 339 | Sukka | 🎬 Streaming |
| `apple-cdn.list` | 159 | Sukka | DIRECT (DOMAIN-SET) |
| `apple-services.list` | 25 | Sukka | 🎯 Overseas |
| `ip-apple-services.list` | 10 | Sukka | 🎯 Overseas |
| `direct-domainset.list` | 108,652 | Loyalsoldier | 🏠 Domestic (DOMAIN-SET) |
| `ip-reject.list` | 781 | Sukka | REJECT-DROP |
| `ip-stream.list` | 20 | Sukka | 🎬 Streaming |
| `ip-china.list` | 3,854 | Sukka | 🏠 Domestic |

Upstream lists are mirrored copies, synced automatically once a day
(18:00 UTC) by `.github/workflows/sync.yml`: it pulls Sukka + Loyalsoldier,
builds and validates, and only commits if everything passes. Entry counts
above drift as upstream changes.

## Repository layout

```
profile.conf            the profile (full rule URLs, importable directly)
rules/remote/*          vendored third-party rule sets (Sukka / Loyalsoldier)
scripts/build.py        compiles rules -> dist/*.list + dist/surge.conf + index
scripts/validate.py     validates the generated profile
.github/workflows/      on push to main: build + validate + publish to Pages
dist/                   build output (committed; CI regenerates it)
```

## Updating

Edit `profile.conf` or `rules/remote/*`, push `main`, and CI rebuilds and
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
