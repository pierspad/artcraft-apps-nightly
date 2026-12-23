#!/usr/bin/env python3
"""Update one or all ArtCraft nightly AUR recipes from official GitHub releases."""
import argparse
import hashlib
import json
import os
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APPS = json.loads((ROOT / "apps.json").read_text())
APPS_BY_ID = {a["id"]: a for a in APPS}

MAINTAINER = "# Maintainer: pierspad <pierpaolospadafora@proton.me>"
DEPENDS = "('glibc' 'gcc-libs' 'fontconfig' 'libx11' 'libxcursor' 'libxi' 'libxrandr' 'libxkbcommon' 'wayland' 'alsa-lib')"


def gh_get_json(url: str):
    headers = {"Accept": "application/vnd.github+json"}
    if os.environ.get("GH_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


def render_pkgbuild(app: dict, pkgver: str, url: str, sha256: str, pkgrel: int = 1) -> str:
    app_id = app["id"]
    pkgname = f"{app_id}-nightly-bin"
    return f"""{MAINTAINER}
pkgname={pkgname}
pkgver={pkgver}
pkgrel={pkgrel}
pkgdesc="{app['desc']}"
arch=('x86_64')
url="https://github.com/storytold/{app_id}"
license=('MIT' 'Apache-2.0')
depends={DEPENDS}
source=("{url}")
sha256sums=('{sha256}')

package() {{
    install -Dm755 "{app_id}" "$pkgdir/usr/bin/{app_id}-nightly"
    if [ -f "{app_id}-nightly.png" ]; then
        install -Dm644 "{app_id}-nightly.png" "$pkgdir/usr/share/icons/hicolor/512x512/apps/{app_id}-nightly.png"
    elif [ -f "{app_id}.png" ]; then
        install -Dm644 "{app_id}.png" "$pkgdir/usr/share/icons/hicolor/512x512/apps/{app_id}-nightly.png"
    fi
    for lic in LICENSE-MIT LICENSE-APACHE; do
        [ -f "$lic" ] && install -Dm644 "$lic" "$pkgdir/usr/share/licenses/$pkgname/$lic"
    done
    for file in NOTICE ATTRIBUTION.md OFL-*.txt; do
        [ -f "$file" ] && install -Dm644 "$file" "$pkgdir/usr/share/licenses/$pkgname/$file"
    done
    install -Dm644 /dev/stdin "$pkgdir/usr/share/applications/{app_id}-nightly.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name={app['name']} Nightly
Exec={app_id}-nightly %F
Icon={app_id}-nightly
Terminal=false
Categories={app['categories']}
DESKTOP
}}
"""


def update_app(app_id: str) -> bool:
    app = APPS_BY_ID[app_id]
    pkgname = f"{app_id}-nightly-bin"
    pkg_dir = ROOT / "packages" / pkgname
    pkg_dir.mkdir(parents=True, exist_ok=True)
    pkgbuild_path = pkg_dir / "PKGBUILD"

    releases = []
    for page in range(1, 11):
        batch = gh_get_json(f"https://api.github.com/repos/storytold/{app_id}/releases?per_page=100&page={page}")
        releases.extend(
            r for r in batch
            if not r["draft"] and re.fullmatch(r"v[0-9.]+-nightly\.[0-9.]+g[0-9a-f]+", r["tag_name"])
        )
        if releases or len(batch) < 100:
            break
    if not releases:
        print(f"[{app_id}] No published nightly found")
        return False

    release = max(releases, key=lambda r: r["published_at"])
    version = release["tag_name"][1:].replace("-", ".")

    if pkgbuild_path.exists():
        m = re.search(r"^pkgver=(.+)$", pkgbuild_path.read_text(), re.M)
        if m and m.group(1) == version:
            print(f"[{app_id}] Nightly unchanged ({version})")
            return False

    assets = [a for a in release["assets"] if a["name"].endswith("-linux-x86_64-nightly.tar.gz")]
    if not assets:
        print(f"[{app_id}] Missing linux-x86_64-nightly.tar.gz asset")
        return False

    url = assets[0]["browser_download_url"]
    if not url.startswith(f"https://github.com/storytold/{app_id}/releases/download/"):
        raise SystemExit(f"[{app_id}] Unexpected asset URL: {url}")

    print(f"[{app_id}] Downloading {url} for SHA-256...")
    with urllib.request.urlopen(url, timeout=180) as response:
        checksum = hashlib.file_digest(response, "sha256").hexdigest()

    pkgbuild_path.write_text(render_pkgbuild(app, version, url, checksum, pkgrel=1))
    print(f"[{app_id}] Updated to {version}")
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--app", choices=sorted(APPS_BY_ID), help="Update a single app")
    parser.add_argument("--all", action="store_true", help="Update all apps in apps.json")
    args = parser.parse_args()

    targets = [args.app] if args.app else [a["id"] for a in APPS]
    changed = False
    for app_id in targets:
        if update_app(app_id):
            changed = True
    print(f"Done. changed={changed}")


if __name__ == "__main__":
    main()
