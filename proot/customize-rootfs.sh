#!/usr/bin/env bash
# customize-rootfs.sh — Runs inside the ArchLite PRoot chroot during CI build.
set -euo pipefail

ARCH="${ARCH:-$(uname -m)}"
FLAVOR="${FLAVOR:-xfce}"

echo "[customize] Arch=${ARCH}, Flavor=${FLAVOR}"

# Ensure DNS works during build
if [[ -L /etc/resolv.conf || ! -s /etc/resolv.conf ]]; then
    rm -f /etc/resolv.conf
    printf 'nameserver 1.1.1.1\nnameserver 8.8.8.8\n' > /etc/resolv.conf
fi

# Configure PRoot-safe pacman.conf (disable CheckSpace & Landlock sandbox!)
if [[ -f /etc/pacman.conf ]]; then
    sed -i 's/^CheckSpace/#CheckSpace/' /etc/pacman.conf
    sed -i 's/^#Color/Color/' /etc/pacman.conf
    sed -i 's/^#ParallelDownloads.*/ParallelDownloads = 5/' /etc/pacman.conf
    grep -q '^ILoveCandy' /etc/pacman.conf || sed -i '/^Color/a ILoveCandy' /etc/pacman.conf
    grep -q '^DisableSandbox' /etc/pacman.conf || sed -i '/^\[options\]/a DisableSandbox' /etc/pacman.conf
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

# Full sync & remove unused ARM kernel package if present
if [[ "$ARCH" == "aarch64" ]]; then
    pacman -Rdd --noconfirm linux-aarch64 2>/dev/null || true
fi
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

# Locale generation (en_US.UTF-8)
if [[ -f /etc/locale.gen ]]; then
    sed -i 's/^#en_US\.UTF-8 UTF-8/en_US.UTF-8 UTF-8/' /etc/locale.gen
    locale-gen || true
fi

# Enable wheel sudo cleanly
if [[ -d /etc/sudoers.d ]]; then
    echo "%wheel ALL=(ALL:ALL) NOPASSWD: ALL" > /etc/sudoers.d/10-archlite-wheel
    chmod 440 /etc/sudoers.d/10-archlite-wheel
fi

# Remove default 'alarm' user from Arch Linux ARM so rootfs is clean
if id alarm &>/dev/null; then
    userdel -r alarm 2>/dev/null || true
fi

echo "[customize] Complete!"
