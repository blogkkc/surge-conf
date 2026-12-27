# NOTICE — 本仓库内嵌的第三方规则集

以下规则数据来自第三方项目，已镜像到 `rules/remote/`（构建时编译到 `dist/*.conf`）。
使用前请遵循各自许可；这是数据镜像，不暗示作者与你有任何关系。

## Sukka's Ruleset (https://github.com/SukkaW/Surge, https://ruleset.skk.moe)
- `reject.conf` / `reject-drop.conf` / `reject-no-drop.conf`
  / `domainset-reject.conf` / `reject-ip.conf` / `apple-cdn.conf`
  / `apple-services.conf` / `apple-services-ip.conf`
  许可：AGPL-3.0（`china-ip.conf` 为 CC BY-SA 2.0）
- 数据源与生成时间见各文件顶部注释（含 `$content-hash-v1$`）。
- 若你分发基于这些规则的衍生作品，需遵守 AGPL-3.0 / CC BY-SA 的条款。

## Loyalsoldier / surge-rules (https://github.com/Loyalsoldier/surge-rules)
- `domainset-direct.conf`（release 分支 direct.txt），DOMAIN-SET 格式
  许可：GPL-3.0。

## GeoIP 数据库（geoip/Country.mmdb，自建 MY + CN）
- CN IPv4 数据：17mon/china_ip_list；CN IPv6 数据：gaoyifan/china-operator-ip
- MY 数据：APNIC / ARIN / RIPE NCC / LACNIC 的 delegated 分配文件
- 由 `geoip/build_geoip.py` 合并生成 GeoLite2-Country 格式，每周重建。
  数据归各来源所有，使用请遵循其条款。

## 本仓库自建
- `rules/custom/*`（ai / stream / malaysia）：由本仓库维护。
- `profile.conf` 的结构与注释：最初基于一份公开的 Surge 海外用户配置，
  现已删除订阅组并改为自建规则集；文字与结构的归属请以原作者/该配置的来源为准。
