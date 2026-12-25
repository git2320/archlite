#!/usr/bin/env bash
# post-install.sh — ArchLite Linux post-installation configuration (offline-ready)

set -u

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

print_msg()     { echo -e "${GREEN}[INFO]${NC} $1"; }
print_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
print_error()   { echo -e "${RED}[ERROR]${NC} $1"; }

check_internet() {
    ping -c 1 -W 3 1.1.1.1 &>/dev/null \
        || ping -c 1 -W 3 8.8.8.8 &>/dev/null \
        || curl -fsSL --connect-timeout 4 -o /dev/null https://archlinux.org 2>/dev/null
}

if [[ $EUID -ne 0 ]]; then
    print_error "This script must be run as root"
    exit 1
fi

print_msg "Starting ArchLite post-installation configuration..."

# Detect ArchLite edition
EDITION="xfce"
if [[ -f /etc/archlite-edition ]]; then
    EDITION="$(tr -d '[:space:]' < /etc/archlite-edition)"
fi
case "$EDITION" in
    cinnamon) GREETER_SESSION="cinnamon" ;;
    *)        EDITION="xfce"; GREETER_SESSION="xfce" ;;
esac
print_msg "Detected edition: ${EDITION} (LightDM session: ${GREETER_SESSION})"

# Remove live user account (new user was created by add_users.sh)
if id "live" &>/dev/null; then
    print_msg "Removing live user account..."
    pkill -u live 2>/dev/null || true
    userdel -r live 2>/dev/null || true
    rm -rf /home/live 2>/dev/null || true
    groupdel live 2>/dev/null || true
fi

# Remove live-only NOPASSWD sudo and restore standard wheel rule
rm -f /etc/sudoers.d/10-live-nopasswd 2>/dev/null || true
sed -i 's/^# %wheel ALL=(ALL:ALL) ALL$/%wheel ALL=(ALL:ALL) ALL/' /etc/sudoers 2>/dev/null || true

# Remove live-only installer & desktop launchers
rm -rf /usr/share/archlite-installer 2>/dev/null || true
rm -f /usr/local/bin/archlite-installer \
      /usr/local/bin/archlite-trust-desktop \
      /usr/share/applications/archlite-installer.desktop \
      /etc/skel/Desktop/archlite-installer.desktop \
      /home/*/Desktop/archlite-installer.desktop 2>/dev/null || true

# Strip live-only auto-startx block from .bash_profile (installed system uses LightDM)
for bp in /etc/skel/.bash_profile /home/*/.bash_profile; do
    [[ -f "$bp" ]] || continue
    sed -i '/# ARCHLITE-LIVE-STARTX-BEGIN/,/# ARCHLITE-LIVE-STARTX-END/d' "$bp" 2>/dev/null || true
done

# Remove live-only autologin, pacman-init, and archiso mkinitcpio drop-in
rm -rf /etc/systemd/system/getty@tty1.service.d 2>/dev/null || true
rm -f /etc/systemd/system/default.target 2>/dev/null || true
rm -f /etc/systemd/system/multi-user.target.wants/pacman-init.service 2>/dev/null || true
rm -f /etc/systemd/system/pacman-init.service 2>/dev/null || true
rm -f /etc/systemd/system/etc-pacman.d-gnupg.mount 2>/dev/null || true
rm -f /etc/mkinitcpio.conf.d/archiso.conf 2>/dev/null || true

# Switch journald from volatile to persistent/auto
if [[ -f /etc/systemd/journald.conf.d/volatile-storage.conf ]]; then
    sed -i 's/volatile/auto/g' /etc/systemd/journald.conf.d/volatile-storage.conf
    mv /etc/systemd/journald.conf.d/volatile-storage.conf \
       /etc/systemd/journald.conf.d/auto-storage.conf
fi

# Generate unique machine-id for the installed system
rm -f /etc/machine-id
systemd-machine-id-setup 2>/dev/null || true

# Write standard linux-zen mkinitcpio preset
rm -f /etc/mkinitcpio.d/linux.preset
mkdir -p /etc/mkinitcpio.d /etc/mkinitcpio.conf.d
cat > /etc/mkinitcpio.d/linux-zen.preset <<'PRESET'
# SPDX-License-Identifier: GPL-3.0-or-later
PRESETS=('default' 'fallback')
ALL_kver='/boot/vmlinuz-linux-zen'
ALL_config='/etc/mkinitcpio.conf'

default_image="/boot/initramfs-linux-zen.img"
fallback_image="/boot/initramfs-linux-zen-fallback.img"
fallback_options="-S autodetect"
PRESET

# Add btrfs module if root is Btrfs
ROOT_FS="$(findmnt -no FSTYPE / 2>/dev/null || echo ext4)"
MODS=""
[[ "$ROOT_FS" == "btrfs" ]] && MODS="btrfs"
cat > /etc/mkinitcpio.conf.d/archlite.conf <<MKINIT
MODULES=(${MODS})
HOOKS=(base systemd autodetect microcode modconf kms keyboard sd-vconsole block filesystems fsck)
MKINIT

# Restore gparted menu visibility on installed system
sed -i '/^Hidden=true/d' /usr/share/applications/gparted.desktop 2>/dev/null || true

# Enable LightDM with edition session
mkdir -p /etc/lightdm/lightdm.conf.d
cat > /etc/lightdm/lightdm.conf.d/50-archlite.conf <<LIGHTDM
[Seat:*]
greeter-session=lightdm-gtk-greeter
user-session=${GREETER_SESSION}
LIGHTDM
systemctl enable lightdm.service 2>/dev/null || true
systemctl set-default graphical.target 2>/dev/null || true

# Enable ArchLite / Garuda-inspired services
sed -i 's/^ENABLED=.*/ENABLED=yes/' /etc/ufw/ufw.conf 2>/dev/null || true
systemctl enable ufw.service 2>/dev/null || true
systemctl enable fstrim.timer 2>/dev/null || true
systemctl enable earlyoom.service 2>/dev/null || true
systemctl enable power-profiles-daemon.service 2>/dev/null || true
if (( $(nproc 2>/dev/null || echo 1) > 2 )); then
    systemctl enable irqbalance.service 2>/dev/null || true
fi
if [[ -d /sys/class/bluetooth ]] && [[ -n "$(ls -A /sys/class/bluetooth 2>/dev/null)" ]]; then
    systemctl enable bluetooth.service 2>/dev/null || true
fi

# Pacman tweaks (Color, ILoveCandy, ParallelDownloads)
sed -i 's/^#Color/Color/' /etc/pacman.conf 2>/dev/null || true
sed -i 's/^#ParallelDownloads.*/ParallelDownloads = 5/' /etc/pacman.conf 2>/dev/null || true
grep -q '^ILoveCandy' /etc/pacman.conf 2>/dev/null || sed -i '/^Color/a ILoveCandy' /etc/pacman.conf 2>/dev/null || true

# Clean pacman local DB & populate Arch keyring (works offline)
find /var/lib/pacman/local -name 'desc' -exec sed -i '/%INSTALLED_DB%/,/^$/d' {} + 2>/dev/null || true
pacman-key --init 2>/dev/null || true
pacman-key --populate archlinux 2>/dev/null || true

# Configure Snapper + bootable grub-btrfs on Btrfs root
if [[ "$ROOT_FS" == "btrfs" ]] && command -v snapper >/dev/null 2>&1; then
    print_msg "Configuring Snapper + grub-btrfs for Btrfs root..."
    umount /.snapshots 2>/dev/null || true
    rm -rf /.snapshots 2>/dev/null || true
    if snapper --no-dbus -c root create-config / 2>/dev/null; then
        systemctl enable snapper-cleanup.timer grub-btrfsd.service 2>/dev/null || true
    else
        print_warning "Snapper config skipped (can be configured after first boot)."
    fi
fi

# Optional system update only if user opted in AND internet is available
UPDATES_ENABLED=0
if [[ -f /install_updates ]]; then
    [[ "$(tr -d '[:space:]' < /install_updates)" == "1" ]] && UPDATES_ENABLED=1
fi
if [[ "$UPDATES_ENABLED" -eq 1 ]] && check_internet; then
    print_msg "Internet available & updates requested — running pacman -Syu..."
    pacman -Sy archlinux-keyring --noconfirm 2>/dev/null || true
    pacman -Syu --noconfirm 2>/dev/null || print_warning "System update reported warnings (non-fatal)."
else
    print_msg "Skipping online package updates (offline mode or disabled)."
fi

# Clean temporary marker files placed in target root by installer
rm -f /de_selection /install_updates /bootloader_choice /selected_packages /removed_packages 2>/dev/null || true

# Rebuild initramfs for linux-zen
print_msg "Rebuilding initramfs (linux-zen)..."
mkinitcpio -p linux-zen || print_warning "mkinitcpio reported warnings."

print_msg "ArchLite post-installation completed successfully!"
