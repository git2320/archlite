# ArchLite Linux

**ArchLite** is a lightweight, Arch Linux-based live distribution evolved from [ArchBang](https://github.com/mrgreen3/archbang), running the **`linux-zen`** kernel with **Manjaro-inspired XFCE & Cinnamon configs**, **Garuda-inspired performance & maintenance features**, and the GTK4/Libadwaita **`archlite-installer`** (based on [Linexin Installer](https://github.com/Petexy/linexin-installer)).

All **MangoWM / Noctalia / Foot** components and the legacy CLI installer (`alinstall`) have been removed.

## Editions

- **XFCE Edition** (`xfce`) — Manjaro-inspired bottom panel (36px translucent dark), Whisker Menu with curated favorites, `xfwm4` compositing/tiling, productivity keyboard shortcuts (`Super`, `Super+Return`, `Super+E`, `Super+W`, `Super+L`, `Super+Left/Right/Up/Down`), and dark translucent `xfce4-terminal` (`JetBrains Mono`)
- **Cinnamon Edition** (`cinnamon`) — Manjaro-inspired Cinnamon defaults compiled via `gsettings` schema override (`adw-gtk3-dark`, `Papirus-Dark`, 36px bottom panel, 4 workspaces, Nemo location bar, desktop effects, and `Super` shortcuts)

## Graphical Installer (`archlite-installer`)

Based on `linexin-installer` (GTK4 + Libadwaita, Python 3), renamed and adapted for **ArchLite**:

- **100% offline capable** — copies `/run/archiso/airootfs/` (or loop image) directly with `rsync -aAXv` and relocates `vmlinuz-linux-zen` from `/usr/lib/archlite/` (works even under `copytoram`)
- **Offline interactive timezone world map** (Cairo + bundled `world_land.json`)
- **Automatic & manual partitioning** (`ext4` or `btrfs` with subvolumes) + swap file / swap configuration
- **Multi-language UI** (13 bundled locales including English, Hindi, German, French, Spanish, Russian, Chinese, etc.)
- **ArchLite-native post-install** (`post-install.sh` & `bootloader.sh`): removes `live` user & live configs, configures **LightDM** for the booted edition, enables `ufw`, `fstrim.timer`, `earlyoom`, `power-profiles-daemon`, `irqbalance` (>2 cores), **Snapper + bootable `grub-btrfs`** (on Btrfs root), and installs GRUB / systemd-boot / rEFInd for `linux-zen`
- **Optional online updates** — only runs `pacman -Syu` when internet is available AND the user enables it

Launch from the desktop/menu (**Install ArchLite**) or run `archlite-installer`.

## Kernel & Garuda-Inspired Features

- **`linux-zen` kernel + `linux-zen-headers`**
- **Sysctl tuning** (`/etc/sysctl.d/99-archlite-performance.conf`): zram `vm.swappiness=100`, `vm.vfs_cache_pressure=50`, `vm.page-cluster=0`, high inotify watches (`524288`), **CAKE + TCP BBR**
- **Automatic I/O schedulers** (`/etc/udev/rules.d/60-archlite-ioschedulers.rules`): `none` (NVMe), `mq-deadline` (SSD), `bfq` (HDD)
- **ZRAM compressed swap** (`zstd`, `zram-generator`) & fast shutdown (`DefaultTimeoutStopSec=15s`)
- **Packages**: `earlyoom`, `irqbalance`, `gamemode`, `power-profiles-daemon`, `reflector`, `snapper`, `snap-pac`, `grub-btrfs`, `inotify-tools`, `accountsservice`, `starship`, `bat`, `ripgrep`, `fd`, `zoxide`, `nano-syntax-highlighting`
- **ArchLite Assistant** (`assistant` / `~/Scripts/archlite-assistant`)

## Built-in ArchLite Apps & Branding

- **Native `pacman -Syu` Updates (`[archlite]` repo)** — `archlite-center`, `archlite-hello`, and `archlite-installer` are built as real `.pkg.tar.zst` packages via `.github/workflows/build-pacman-repo.yml` and published to [`releases/tag/repo`](https://github.com/git2320/archlite/releases/tag/repo). `[archlite]` is enabled in `/etc/pacman.conf`, so `sudo pacman -Syu` updates both Arch packages and ArchLite apps with zero separate updater needed.
- **Chaotic-AUR, AUR & Wi-Fi Driver Catalog** (inside ArchLite Center + `/usr/local/bin/archlite-enable-chaotic-aur`) — 35+ curated Official, Chaotic-AUR, AUR, and Realtek/MediaTek/Qualcomm/Broadcom Wi-Fi driver packages, source filter tabs, one-click Chaotic-AUR setup, and live AUR RPC search
- **Expanded Wireless Firmware** — explicit `linux-firmware-realtek`, `linux-firmware-mediatek`, `linux-firmware-atheros`, `linux-firmware-qcom`, `linux-firmware-broadcom`, `linux-firmware-intel`, `linux-firmware-marvell`, `wpa_supplicant`, `iwd`, and `dkms`
- **Custom ArchLite Icon Suite** (`/usr/share/icons/hicolor/scalable/apps/archlite*.svg`, `LOGO=archlite` in `/etc/os-release`)
- **Custom Fastfetch Image** (`/usr/share/archlite/fastfetch-logo.png` rendered via `chafa` in `~/.config/fastfetch/config.jsonc`)

## Building ISOs on GitHub Actions

1. Go to **Actions → Build ArchLite ISO → Run workflow**
2. Choose `xfce`, `cinnamon`, or `both`
3. Optionally enable **Publish built ISO(s) to a GitHub Release**
4. Download the ISO and `.sha256` from Artifacts (or Releases)

Pushing a tag matching `v*` builds both editions and publishes a GitHub Release automatically.

## License

GPL-3.0 (see [LICENSE](LICENSE)). Based on ArchBang, archiso, and Linexin Installer.
