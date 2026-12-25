#!/usr/bin/env bash
# build-profile.sh — Assemble a complete ArchISO profile for an ArchLite edition.
#
# Usage: ./build-profile.sh <xfce|cinnamon> [output_dir]
#
# Combines profiles/base + profiles/<edition> into a single directory ready for:
#   sudo ./build -v -w work/<edition> -o out <output_dir>

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
EDITION="${1:-}"

if [[ "$EDITION" != "xfce" && "$EDITION" != "cinnamon" ]]; then
    echo "Usage: $0 <xfce|cinnamon> [output_dir]" >&2
    exit 1
fi

OUT_DIR="${2:-${SCRIPT_DIR}/.profile-build/${EDITION}}"
BASE_DIR="${SCRIPT_DIR}/profiles/base"
ED_DIR="${SCRIPT_DIR}/profiles/${EDITION}"

if [[ ! -d "$BASE_DIR" || ! -d "$ED_DIR" ]]; then
    echo "ERROR: Missing profile directory under profiles/." >&2
    exit 1
fi

# shellcheck disable=SC1090
source "${ED_DIR}/profile.conf"

rm -rf "$OUT_DIR"
mkdir -p "$OUT_DIR"

# Copy base profile (preserving symlinks)
cp -a "${BASE_DIR}/." "$OUT_DIR/"

# Overlay edition airootfs
if [[ -d "${ED_DIR}/airootfs" ]]; then
    cp -a "${ED_DIR}/airootfs/." "$OUT_DIR/airootfs/"
fi

# Append edition packages to base packages.x86_64
if [[ -f "${ED_DIR}/packages.x86_64" ]]; then
    printf '\n' >> "$OUT_DIR/packages.x86_64"
    cat "${ED_DIR}/packages.x86_64" >> "$OUT_DIR/packages.x86_64"
fi

# Copy shared pacman.conf into profile dir
cp "${SCRIPT_DIR}/pacman.conf" "$OUT_DIR/pacman.conf"

# Replace edition placeholders in profiledef.sh and boot entries
for f in \
    "$OUT_DIR/profiledef.sh" \
    "$OUT_DIR/efiboot/loader/entries/01-archlite-x86_64-linux.conf" \
    "$OUT_DIR/syslinux/syslinux.cfg"; do
    [[ -f "$f" ]] || continue
    sed -i \
        -e "s|__EDITION__|${EDITION}|g" \
        -e "s|__EDITION_UPPER__|${EDITION_UPPER}|g" \
        -e "s|__EDITION_LABEL__|${EDITION_LABEL}|g" \
        "$f"
done

echo "Assembled ArchLite ${EDITION_LABEL} profile at: ${OUT_DIR}"
