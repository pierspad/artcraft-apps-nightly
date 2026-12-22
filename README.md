# photocraft-nightly-bin

AUR recipe for the upstream x86_64 nightly binary. Conflicts with stable PhotoCraft.
Daily check at 08:30 Europe/Rome, including daylight saving time. GitHub may delay runs.
Only changed recipes are pushed to AUR. Manual runs are also supported.

## Setup

Generate a dedicated SSH key outside the repository:

```sh
ssh-keygen -t ed25519 -N '' -C 'photocraft nightly CI' -f ~/.ssh/aur_photocraft_nightly_ci
```

Add the `.pub` file contents to your AUR account SSH public keys, preserving existing keys.
Create GitHub repository secret `AUR_SSH_PRIVATE_KEY` with the complete private file
`~/.ssh/aur_photocraft_nightly_ci`, including BEGIN/END lines. Never commit it.
Set repository variable `AUR_KNOWN_HOSTS` to the aur.archlinux.org known_hosts entry,
verified independently against Arch's published SSH host fingerprints.
The account must own or co-maintain the AUR package after initial submission.

## Verification

Run `python3 scripts/update.py`, `makepkg --printsrcinfo > .SRCINFO`, and
`makepkg --nodeps`. Packaging success does not certify application runtime behavior.
The workflow checks and builds before publishing. Release URLs and SHA-256 checksums
pin the upstream archive. No binary archives are committed here.
