# Local release builds

Build on Windows x64 and Linux x64 separately. No GitHub workflow is used.
Use the CyInstaller 0.1.1 engine built from source revision
`6026757a0f239acae66dffa23233177b0d38a8c7` and its matching graphical executable.
Source: https://github.com/MrMybal/CyInstaller

1. Rebuild the Windows launcher with `app/scripts/build_windows.cmd`.
2. With the source checkout's Python, run on the matching OS:

```sh
python app/scripts/package_release.py --platform win-x64 --destination runtime/release-build/payload-win
python app/scripts/package_release.py --platform linux-x64 --destination runtime/release-build/payload-linux
```

Each command downloads a SHA-256-pinned official python-build-standalone 3.11.18
archive, creates a fresh independent Python tree, installs the platform Core wheel
and pinned application dependencies, and copies public application files. A
pre-existing output directory is refused. It never copies a venv, data or models.
The generated marker identifies the independent runtime; optional engine venv
launchers can be rebased after a portable move without changing Torch libraries.

3. Generate each native release set into a fresh platform directory:

```sh
cyinstall manifest validate .cyinstaller/cyinstaller.json
cyinstall release --manifest .cyinstaller/cyinstaller.json --changelog CHANGELOG.md --app-dir runtime/release-build/payload-win --version 0.3.0 --platform win-x64 --out runtime/releases/win-v0.3.0 --no-websetup
cyinstall release --manifest .cyinstaller/cyinstaller.json --changelog CHANGELOG.md --app-dir runtime/release-build/payload-linux --version 0.3.0 --platform linux-x64 --out runtime/releases/linux-v0.3.0 --no-websetup
python .cyinstaller/finalize.py --platform-dir runtime/releases/win-v0.3.0 --platform-dir runtime/releases/linux-v0.3.0 --destination runtime/releases/v0.3.0 --cyinstall cyinstall
```

Run the Windows command on Windows and the Linux command on Linux. Native Linux
filesystems are preferable for build staging; WSL-mounted Windows directories can
make file-by-file packaging much slower. The finalizer invokes `release-manifest`
on the assembled assets and regenerates checksums, excluding the checksum file itself.
Both targets opt into portable packaging. Publish the entire resulting set:
offline setups, portable ZIPs, payload ZIPs, engine ZIPs, cyinstaller.json,
update.json and SHA256SUMS.txt. The trust mode is GitHub-only, without signing keys.
It does not configure or invoke GitHub Actions.

4. Test extracted/moved portables, native communication, procedural generation,
installation/verification/repair and preservation of local data. Record checks
outside the public payload. Keep generated data and bytecode out of the release.
Retain CPython, installed-package and CyInstaller dependency notices.

The application repository is private. Offline downloads require an authorized
GitHub account; the installed engine does not accept or embed publisher credentials.
Online updates need anonymously readable application release assets. Changing
repository visibility is a separate publishing decision.
