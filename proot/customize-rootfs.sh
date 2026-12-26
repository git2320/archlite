#!/usr/bin/env bash
# customize-rootfs.sh — Runs inside the ArchLite PRoot chroot during CI build.
set -euo pipefail

ARCH="${ARCH:-$(uname -m)}"
FLAVOR="${FLAVOR:-xfce}"

echo "[customize] Arch=${ARCH}, Flavor=${FLAVOR}"

# Ensure DNS works during build (replace dangling systemd-resolved symlink)
if [[ -L /etc/resolv.conf || ! -s /etc/resolv.conf ]]; then
    rm -f /etc/resolv.conf
    printf 'nameserver 1.1.1.1\nnameserver 8.8.8.8\n' > /etc/resolv.conf
fi

# Configure PRoot-safe + ultra-slim pacman.conf
if [[ -f /etc/pacman.conf ]]; then
    sed -i 's/^CheckSpace/#CheckSpace/' /etc/pacman.conf
    sed -i 's/^#Color/Color/' /etc/pacman.conf
    sed -i 's/^#ParallelDownloads.*/ParallelDownloads = 5/' /etc/pacman.conf
    grep -q '^ILoveCandy' /etc/pacman.conf || sed -i '/^Color/a ILoveCandy' /etc/pacman.conf
    grep -q '^DisableSandbox' /etc/pacman.conf || sed -i '/^\[options\]/a DisableSandbox' /etc/pacman.conf
    if ! grep -q '^NoExtract' /etc/pacman.conf; then
        sed -i '/^\[options\]/a NoExtract = usr/share/doc/* usr/share/man/* usr/share/info/* usr/share/gtk-doc/* usr/share/help/* usr/share/locale/* !usr/share/locale/en* !usr/share/locale/locale.alias' /etc/pacman.conf
    fi
fi

# Enable Arch mirrors on x86_64 bootstrap
if [[ "$ARCH" == "x86_64" && -f /etc/pacman.d/mirrorlist ]]; then
    sed -i 's/^#Server/Server/' /etc/pacman.d/mirrorlist
fi

# Initialize & populate pacman keyring
pacman-key --init
if [[ "$ARCH" == "aarch64" ]]; then
    pacman-key --populate archlinuxarm
    pacman -Sy --noconfirm archlinuxarm-keyring || true
else
    pacman-key --populate archlinux
    pacman -Sy --noconfirm archlinux-keyring || true
fi

# Remove ALL unused hardware/kernel/firmware/board packages BEFORE pacman -Syu
# (prevents Arch Linux ARM from re-downloading ~350+ MiB of linux-firmware!)
mapfile -t BLOAT_PKGS < <(pacman -Qq 2>/dev/null | grep -E '^(linux-aarch64|linux-firmware|mkinitcpio|dhcpcd|wpa_supplicant|netctl|iw|mdadm|lvm2|vim|vim-runtime|man-db|man-pages|texinfo|gpm|dialog|pciutils|usbutils|reiserfsprogs|jfsutils|xfsprogs|uboot-)' || true)
if (( ${#BLOAT_PKGS[@]} > 0 )); then
    echo "[customize] Removing ${#BLOAT_PKGS[@]} unused hardware/bloat packages..."
    pacman -Rdd --noconfirm "${BLOAT_PKGS[@]}" || true
fi

# Full upgrade
pacman -Syu --noconfirm

# Build package list
mapfile -t COMMON_PKGS < <(grep -vE '^\s*(#|$)' /tmp/packages.common)
INSTALL_PKGS=("${COMMON_PKGS[@]}")
if [[ "$FLAVOR" == "xfce" ]]; then
    mapfile -t XFCE_PKGS < <(grep -vE '^\s*(#|$)' /tmp/packages.xfce)
    INSTALL_PKGS+=("${XFCE_PKGS[@]}")
fi

echo "[customize] Installing ${#INSTALL_PKGS[@]} packages..."
pacman -S --noconfirm --needed "${INSTALL_PKGS[@]}"

# Locale generation (en_US.UTF-8 only)
if [[ -f /etc/locale.gen ]]; then
    sed -i 's/^#en_US\.UTF-8 UTF-8/en_US.UTF-8 UTF-8/' /etc/locale.gen
    locale-gen || true
fi

# Enable wheel sudo cleanly
if [[ -d /etc/sudoers.d ]]; then
    echo "%wheel ALL=(ALL:ALL) NOPASSWD: ALL" > /etc/sudoers.d/10-archlite-wheel
    chmod 440 /etc/sudoers.d/10-archlite-wheel
fi

# Remove default 'alarm' user from Arch Linux ARM
if id alarm &>/dev/null; then
    userdel -r alarm 2>/dev/null || true
fi

# Purge pre-existing firmware, kernel modules, docs, manpages, info, and non-English locales
echo "[customize] Purging firmware, docs, manpages, and unused locales..."
rm -rf /usr/lib/firmware/* /usr/lib/modules/* /boot/* \
       /usr/share/doc/* /usr/share/man/* /usr/share/info/* \
       /usr/share/gtk-doc/* /usr/share/help/* 2>/dev/null || true
if [[ -d /usr/share/locale ]]; then
    find /usr/share/locale -mindepth 1 -maxdepth 1 \
        ! -name 'en*' ! -name 'locale.alias' -exec rm -rf {} + 2>/dev/null || true
fi

# Clean pacman sync DB & caches to save extra MB (users run `pacman -Sy` when updating)
rm -rf /var/cache/pacman/pkg/* /var/lib/pacman/sync/* 2>/dev/null || true

# Print final uncompressed rootfs footprint
echo "[customize] Final rootfs size:"
du -sh /usr /lib /var 2>/dev/null || true
echo "[customize] Complete!"
