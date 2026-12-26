#!/usr/bin/env bash
# build-rootfs.sh — Build an ArchLite PRoot rootfs tarball (.tar.xz + .sha256)
#
# Intended to run on GitHub Actions (native ubuntu-24.04-arm for aarch64,
# ubuntu-latest for x86_64). Requires root.
#
# Usage: sudo ./proot/build-rootfs.sh <aarch64|x86_64> <cli|xfce> <output_dir>

set -euo pipefail

ARCH="${1:-}"
FLAVOR="${2:-xfce}"
OUT_DIR="${3:-out-proot}"

if [[ "$ARCH" != "aarch64" && "$ARCH" != "x86_64" ]]; then
    echo "Usage: $0 <aarch64|x86_64> <cli|xfce> <output_dir>" >&2
    exit 1
fi
if [[ "$FLAVOR" != "cli" && "$FLAVOR" != "xfce" ]]; then
    echo "Usage: $0 <aarch64|x86_64> <cli|xfce> <output_dir>" >&2
    exit 1
fi
if [[ "$(id -u)" -ne 0 ]]; then
    echo "ERROR: Must run as root." >&2
    exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
WORK_DIR="$(mktemp -d)"
trap 'umount -l -R "${WORK_DIR}/archlite-rootfs/dev" "${WORK_DIR}/archlite-rootfs/sys" "${WORK_DIR}/archlite-rootfs/proc" 2>/dev/null || true; rm -rf "$WORK_DIR"' EXIT

ROOTFS="${WORK_DIR}/archlite-rootfs"
mkdir -p "$ROOTFS" "$OUT_DIR"

echo "==> Building ArchLite PRoot (${ARCH}, flavor: ${FLAVOR})"

# 1. Fetch official Arch / Arch Linux ARM bootstrap tarball
if [[ "$ARCH" == "aarch64" ]]; then
    TAR_URL="http://os.archlinuxarm.org/os/ArchLinuxARM-aarch64-latest.tar.gz"
    TAR_FILE="${WORK_DIR}/bootstrap.tar.gz"
    echo "==> Downloading Arch Linux ARM aarch64 rootfs..."
    curl -fSL --retry 3 -o "$TAR_FILE" "$TAR_URL"
    echo "==> Extracting Arch Linux ARM rootfs..."
    tar -xpf "$TAR_FILE" -C "$ROOTFS"
    # Remove kernel/firmware files that aren't needed in PRoot
    rm -rf "${ROOTFS}/boot/"* "${ROOTFS}/usr/lib/modules/"* "${ROOTFS}/usr/lib/firmware/"* 2>/dev/null || true
else
    TAR_URL="https://geo.mirror.pkgbuild.com/iso/latest/archlinux-bootstrap-x86_64.tar.zst"
    TAR_FILE="${WORK_DIR}/bootstrap.tar.zst"
    echo "==> Downloading Arch Linux x86_64 bootstrap..."
    curl -fSL --retry 3 -o "$TAR_FILE" "$TAR_URL"
    echo "==> Extracting Arch Linux bootstrap..."
    tar --zstd -xpf "$TAR_FILE" --strip-components=1 -C "$ROOTFS"
fi

# 2. Apply ArchLite overlay & scripts before chroot
echo "==> Applying ArchLite PRoot overlay..."
rm -f "${ROOTFS}/etc/resolv.conf" "${ROOTFS}/etc/os-release"
cp -a --no-preserve=ownership "${SCRIPT_DIR}/rootfs-overlay/." "${ROOTFS}/"
chown 0:0 "${ROOTFS}" "${ROOTFS}/etc" "${ROOTFS}/usr" 2>/dev/null || true
ln -sf /etc/os-release "${ROOTFS}/usr/lib/os-release" 2>/dev/null || true
install -d -m 755 "${ROOTFS}/usr/local/bin"
install -m 755 "${SCRIPT_DIR}/scripts/"* "${ROOTFS}/usr/local/bin/"

# Copy archlite-update-apps from main base profile
if [[ -f "${REPO_ROOT}/profiles/base/airootfs/usr/local/bin/archlite-update-apps" ]]; then
    install -m 755 "${REPO_ROOT}/profiles/base/airootfs/usr/local/bin/archlite-update-apps" \
        "${ROOTFS}/usr/local/bin/archlite-update-apps"
fi

# For XFCE flavor, bundle ArchLite Center & Hello from base profile
if [[ "$FLAVOR" == "xfce" ]]; then
    if [[ -f "${REPO_ROOT}/profiles/base/airootfs/etc/skel/.config/fastfetch/config.jsonc" ]]; then
        install -d -m 755 "${ROOTFS}/etc/skel/.config/fastfetch"
        install -m 644 "${REPO_ROOT}/profiles/base/airootfs/etc/skel/.config/fastfetch/config.jsonc" \
            "${ROOTFS}/etc/skel/.config/fastfetch/config.jsonc"
    fi
    echo "==> Bundling ArchLite Center & Hello widgets..."
    install -d -m 755 "${ROOTFS}/usr/bin" "${ROOTFS}/usr/share/applications" "${ROOTFS}/usr/share/icons"
    if [[ -f "${REPO_ROOT}/profiles/base/airootfs/usr/bin/archlite-center" ]]; then
        install -m 755 "${REPO_ROOT}/profiles/base/airootfs/usr/bin/archlite-center" "${ROOTFS}/usr/bin/archlite-center"
        cp -a --no-preserve=ownership "${REPO_ROOT}/profiles/base/airootfs/usr/share/archlite/widgets" "${ROOTFS}/usr/share/archlite/"
        cp -a "${REPO_ROOT}/profiles/base/airootfs/usr/share/icons/archlite-center.svg" "${ROOTFS}/usr/share/icons/"
        cp -a "${REPO_ROOT}/profiles/base/airootfs/usr/share/icons/archlite-hello.svg" "${ROOTFS}/usr/share/icons/"
        cp -a "${REPO_ROOT}/profiles/base/airootfs/usr/share/icons/computer-archlite.svg" "${ROOTFS}/usr/share/icons/"
        install -m 644 "${REPO_ROOT}/profiles/base/airootfs/usr/share/applications/archlite-center.desktop" "${ROOTFS}/usr/share/applications/"
        install -m 644 "${REPO_ROOT}/profiles/base/airootfs/usr/share/applications/archlite-hello.desktop" "${ROOTFS}/usr/share/applications/"
    fi
fi

# Metadata files for Android apps / archlite-app-info
VERSION="$(date +%Y.%m.%d)"
echo "$FLAVOR" > "${ROOTFS}/etc/archlite-flavor"
echo "$VERSION" > "${ROOTFS}/etc/archlite-version"

# Copy package lists & customizer script into rootfs /tmp
cp "${SCRIPT_DIR}/packages.common" "${ROOTFS}/tmp/packages.common"
cp "${SCRIPT_DIR}/packages.xfce" "${ROOTFS}/tmp/packages.xfce"
install -m 755 "${SCRIPT_DIR}/customize-rootfs.sh" "${ROOTFS}/tmp/customize-rootfs.sh"

# 3. Bind-mount virtual filesystems & customize inside chroot
mount -t proc /proc "${ROOTFS}/proc"
mount -t sysfs /sys "${ROOTFS}/sys"
mount --rbind /dev "${ROOTFS}/dev"
mount --make-rslave "${ROOTFS}/dev"

echo "==> Running customize-rootfs.sh inside chroot..."
chroot "$ROOTFS" /usr/bin/env \
    ARCH="$ARCH" \
    FLAVOR="$FLAVOR" \
    PATH="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin" \
    /tmp/customize-rootfs.sh

# Clean up temporary script & unmount virtual filesystems safely
rm -f "${ROOTFS}/tmp/customize-rootfs.sh" "${ROOTFS}/tmp/packages.common" "${ROOTFS}/tmp/packages.xfce"
pkill -f "gpg-agent.*archlite-rootfs" 2>/dev/null || true
umount -l -R "${ROOTFS}/dev" "${ROOTFS}/sys" "${ROOTFS}/proc" 2>/dev/null || true
sleep 1

# Copy skel dotfiles to /root cleanly
cp -a --no-preserve=ownership "${ROOTFS}/etc/skel/." "${ROOTFS}/root/"

# Clean caches and logs (never rm -rf /dev — virtual fs are excluded during tar)
echo "==> Cleaning caches and logs..."
rm -rf "${ROOTFS}/var/cache/pacman/pkg/"* \
       "${ROOTFS}/var/log/"* \
       "${ROOTFS}/tmp/"* \
       "${ROOTFS}/var/tmp/"* 2>/dev/null || true
chmod 1777 "${ROOTFS}/tmp"
: > "${ROOTFS}/etc/machine-id"

# 4. Pack rootfs tarball with a clean top-level folder ("archlite-rootfs/") for TARBALL_STRIP_OPT=1
OUT_NAME="archlite-proot-${FLAVOR}-${ARCH}.tar.xz"
echo "==> Packing ${OUT_DIR}/${OUT_NAME}..."
tar --numeric-owner --xattrs --xattrs-include='*' \
    --exclude='archlite-rootfs/dev/*' \
    --exclude='archlite-rootfs/proc/*' \
    --exclude='archlite-rootfs/sys/*' \
    --exclude='archlite-rootfs/run/*' \
    --exclude='archlite-rootfs/tmp/*' \
    -C "$WORK_DIR" -c archlite-rootfs | xz -T0 -9e > "${OUT_DIR}/${OUT_NAME}"

(cd "$OUT_DIR" && sha256sum "$OUT_NAME" > "${OUT_NAME}.sha256")
ls -lh "${OUT_DIR}/${OUT_NAME}" "${OUT_DIR}/${OUT_NAME}.sha256"
echo "==> Done: ${OUT_DIR}/${OUT_NAME}"
