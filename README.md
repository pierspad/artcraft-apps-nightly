# artcraft-apps-nightly

Automated AUR recipes (`*-nightly-bin`) for all 17 official [ArtCraft](https://github.com/storytold) apps.

Every package is **coinstallable** alongside its stable counterpart:
- Binary installed as `/usr/bin/<app>-nightly`
- Desktop entry installed as `/usr/share/applications/<app>-nightly.desktop`
- Icon installed as `/usr/share/icons/hicolor/512x512/apps/<app>-nightly.png`
- No `provides` / `conflicts` with stable packages

## Included apps

PhotoCraft, VectorCraft, FilmCraft, LightCraft, PdfCraft, EffectCraft, AniCraft, DesignCraft, FigCraft, TextureCraft, MaterialCraft, SoundCraft, WordCraft, DeckCraft, CADCraft, GridCraft, Craft Anything.

See [`apps.json`](apps.json) for the full list and [`scripts/update.py`](scripts/update.py) for the updater.

## Automation

[`.github/workflows/update.yml`](.github/workflows/update.yml) runs daily (08:30 `Europe/Rome`) or on demand (`workflow_dispatch`, optionally scoped to a single `app` id):
1. Checks each official GitHub release for the latest `vX.Y.Z-nightly...` tarball.
2. Generates `packages/<app>-nightly-bin/PKGBUILD` and validates `.SRCINFO` + package build inside `archlinux:base-devel`.
3. Commits updated recipes back to `main` and pushes to `ssh://aur@aur.archlinux.org/<app>-nightly-bin.git`.
