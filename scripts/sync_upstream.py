#!/usr/bin/env python3
"""Sync vendored upstream rule sets (Sukka + Loyalsoldier) into rules/remote/.
Downloads to temp files first; only replaces a file after sanity checks pass,
so a broken upstream never clobbers the last good copy."""
import pathlib, sys, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
REMOTE = ROOT / "rules" / "remote"
SUKKA = "https://raw.githubusercontent.com/SukkaLab/ruleset.skk.moe/master/List/"
SOURCES = {
    "ai.conf": SUKKA + "non_ip/ai.conf",
    "stream.conf": SUKKA + "non_ip/stream.conf",
    "reject.conf": SUKKA + "non_ip/reject.conf",
    "reject-drop.conf": SUKKA + "non_ip/reject-drop.conf",
    "reject-no-drop.conf": SUKKA + "non_ip/reject-no-drop.conf",
    "domainset-reject.conf": SUKKA + "domainset/reject.conf",
    "reject-ip.conf": SUKKA + "ip/reject.conf",
    "stream-ip.conf": SUKKA + "ip/stream.conf",
    "china-ip.conf": SUKKA + "ip/china_ip.conf",
    "domainset-direct.conf": "https://raw.githubusercontent.com/Loyalsoldier/surge-rules/release/direct.txt",
    "apple-cdn.conf": SUKKA + "domainset/apple_cdn.conf",
    "apple-services.conf": SUKKA + "non_ip/apple_services.conf",
    "apple-services-ip.conf": SUKKA + "ip/apple_services.conf",
}

def main() -> int:
    staged = {}
    for name, url in SOURCES.items():
        data = urllib.request.urlopen(url, timeout=60).read()
        old = REMOTE / name
        # Sanity: non-trivial size, not shrunk below half of current, decodes as UTF-8
        if len(data) < 200 or (old.exists() and len(data) < old.stat().st_size // 2):
            print(f"ABORT {name}: suspicious size {len(data)}", file=sys.stderr); return 1
        data.decode("utf-8")
        if url.startswith(SUKKA) and b"Sukka" not in data[:2000]:
            print(f"ABORT {name}: missing Sukka header", file=sys.stderr); return 1
        staged[name] = data
        print(f"{name}: {len(data)} bytes")
    changed = []
    for name, data in staged.items():
        old = REMOTE / name
        if not old.exists() or old.read_bytes() != data:
            old.write_bytes(data); changed.append(name)
    print("changed:", ", ".join(changed) if changed else "none")
    return 0

if __name__ == "__main__":
    sys.exit(main())
