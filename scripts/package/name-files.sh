#!/usr/bin/env bash
# Give the installers their Tsukcord release names. cargo-packager names the NSIS .exe and the .deb
# after the main binary (`tsukcord-installer_<version>_x64-setup.exe`,
# `tsukcord-installer_<version>_amd64.deb`) and cargo-generate-rpm writes
# `tsukcord-<version>-1.x86_64.rpm`. The updater is disabled; run after packaging; idempotent.
# Usage: bash scripts/package/name-files.sh [dir]   (default: target/packages)
set -euo pipefail
cd "${1:-target/packages}"
shopt -s nullglob
for f in tsukcord-installer_*.exe tsukcord-installer_*.dmg tsukcord-installer_*.deb; do
  mv -f -- "$f" "Tsukcord_${f#tsukcord-installer_}"
  echo "Tsukcord_${f#tsukcord-installer_}"
done
for f in tsukcord-*-*.x86_64.rpm; do
  v=${f#tsukcord-}
  v=${v%-*.x86_64.rpm}
  mv -f -- "$f" "Tsukcord_${v}_x86_64.rpm"
  echo "Tsukcord_${v}_x86_64.rpm"
done
