#!/usr/bin/env python3
"""Update only for a new published nightly with the supported binary asset."""
import hashlib
import json
import os
import re
import urllib.request
from pathlib import Path

root = Path(__file__).resolve().parents[1]
headers = {"Accept": "application/vnd.github+json"}
if os.environ.get("GH_TOKEN"):
    headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
releases = []
for page in range(1, 11):
    request = urllib.request.Request(f"https://api.github.com/repos/storytold/photocraft/releases?per_page=100&page={page}", headers=headers)
    batch = json.load(urllib.request.urlopen(request, timeout=60))
    releases.extend(r for r in batch if not r["draft"] and re.fullmatch(r"v[0-9.]+-nightly\.[0-9.]+g[0-9a-f]+", r["tag_name"]))
    if releases or len(batch) < 100:
        break
if not releases:
    raise SystemExit("No published nightly found")
release = max(releases, key=lambda r: r["published_at"])
version = release["tag_name"][1:].replace("-", ".")
path = root / "PKGBUILD"
text = path.read_text()
if re.search(r"^pkgver=(.+)$", text, re.M)[1] == version:
    print("Nightly unchanged")
    raise SystemExit(0)
asset = next(a for a in release["assets"] if a["name"].endswith("-linux-x86_64-nightly.tar.gz"))
url = asset["browser_download_url"]
if not url.startswith("https://github.com/storytold/photocraft/releases/download/"):
    raise SystemExit("Unexpected asset URL")
with urllib.request.urlopen(url, timeout=120) as response:
    checksum = hashlib.file_digest(response, "sha256").hexdigest()
text = re.sub(r"^pkgver=.*$", "pkgver=" + version, text, flags=re.M)
text = re.sub(r"^pkgrel=.*$", "pkgrel=1", text, flags=re.M)
text = re.sub(r'^source=.*$', 'source=("' + url + '")', text, flags=re.M)
text = re.sub(r"^sha256sums=.*$", "sha256sums=('" + checksum + "')", text, flags=re.M)
path.write_text(text)
print("Updated to " + version)
