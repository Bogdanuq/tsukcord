# Native installers

The installer window ships as a real installer on each OS, built by
[`cargo-packager`](https://github.com/crabnebula-dev/cargo-packager) from the
`[package.metadata.packager]` table in `crates/phoecord-installer-gui/Cargo.toml` (the `.rpm`:
[`cargo-generate-rpm`](https://github.com/cat-in-136/cargo-generate-rpm) from
`[package.metadata.generate-rpm]` in the same file):

| OS | Files | Notes |
|:---|:---|:---|
| Windows | `Tsukcord_<version>_x64-setup.exe` (NSIS, PhoeCord-derived template `assets/installer/nsis/installer.nsi`) | Per-user install, no administrator prompt; Start menu entry and uninstaller; the loader in `loader\version.dll`; stops the proxy before copying; removing Tsukcord runs `tsukcord uninstall` first |
| macOS | `Tsukcord_<version>_<arch>.dmg` with `Tsukcord.app` | Drag into Applications; the DMG shows the GPL first; the app bundle still carries the upstream ICNS |
| Linux | `Tsukcord_<version>_amd64.deb`, `Tsukcord_<version>_x86_64.rpm` | Both binaries in `/usr/bin`, a menu entry for the window; built on Ubuntu 22.04 (glibc 2.35) |

Artifact names no longer describe or use the PhoeCord updater. Tsukcord's updater is fail-closed and unavailable until Tsukcord has its own release signing key.

The Windows portable zip is `tsukcord-<tag>-windows-x86_64.zip` and contains `tsukcord.exe`, `tsukcord-installer.exe`, the loader, and licenses.

Both binaries go in: the window (`tsukcord-installer`) and the proxy (`tsukcord`), side by side,
because the window looks for `tsukcord` next to itself.

## Build locally

```bash
cargo install cargo-packager --locked --version 0.11.8
cd crates/phoecord-installer-gui
cargo packager --release -f app -f dmg      # macOS (or, from the repository root, the next line)
#   bash scripts/package/build-dmg.sh        # macOS: the same, and still builds the .dmg when Finder styling fails
cargo packager --release -f nsis            # Windows (downloads NSIS on first run)
cargo packager --release -f deb             # Linux; then, from the repository root:
#   cargo install cargo-generate-rpm --locked --version 0.21.1
#   cargo generate-rpm -p crates/phoecord-installer-gui -o target/packages/
cd ../.. && bash scripts/package/name-files.sh
```

**The .dmg and Finder.** cargo-packager makes the .dmg window pretty (background picture, icon
positions) by driving Finder with `osascript`. That needs a logged-in desktop session and the
Automation permission, so it fails in a background job, over ssh or in an agent's shell, and it
leaves a half-made `rw.*.dmg` and a mounted volume behind. `scripts/package/build-dmg.sh` cleans up
after that failure and builds again with `CI=true`, which makes create-dmg skip the Finder step: the
.dmg is complete and opens, its window just has no background picture. CI sets `CI=true` itself, so
the released .dmg is built this way. Then run `bash scripts/package/sign-macos.sh` (ad-hoc
signature) like CI does.

Results land in `target/packages/`. `name-files.sh` renames the `.exe`, `.deb`, `.dmg` and `.rpm` to `Tsukcord_…`; the binaries are named `tsukcord-installer` and `tsukcord`. The NSIS template is a marked copy of cargo-packager's (every change says `PhoeCord:`): compare it with the upstream file when bumping cargo-packager. The
Russian strings of cargo-packager's own NSIS pages come from
`crates/phoecord-installer-gui/assets/installer/nsis/Russian.nsh` (UTF-8 with BOM, same keys as
cargo-packager's `English.nsh`; check them when bumping cargo-packager). CI builds the same on every PR that touches the installer and
on `v*` tags (`.github/workflows/package.yml`) and keeps them as workflow artifacts.

## Artwork

`python scripts/package/make_art.py` still renders upstream PhoeCord installer artwork from
`assets/icon/icon.svg`; Tsukcord's window and package icons are separate files under
`crates/phoecord-installer-gui/assets/icon/`. The macOS bundle still uses the upstream `.icns`.

## Updates

Automatic update checks and downloads are disabled in Tsukcord builds: no release signing key or
Tsukcord release feed is configured. Do not publish an artifact until the owner supplies a key
and Tsukcord release repository.

## Not signed

Releases are not code-signed. Windows SmartScreen and macOS Gatekeeper warn on first start: on
macOS, right-click `Tsukcord.app` → Open. Check downloads against `SHA256SUMS`.
