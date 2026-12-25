# ArchLite Linux

**ArchLite** is a lightweight, Arch Linux-based live distribution evolved from [ArchBang](https://github.com/mrgreen3/archbang), running the **`linux-zen`** kernel with **Manjaro-inspired XFCE & Cinnamon configs** and **Garuda-inspired performance & maintenance features**.

All **MangoWM / Noctalia / Foot** components have been removed.

## Editions

- **XFCE Edition** (`xfce`) — Manjaro-inspired bottom panel (36px translucent dark), Whisker Menu with curated favorites, `xfwm4` compositing/tiling, productivity keyboard shortcuts (`Super`, `Super+Return`, `Super+E`, `Super+W`, `Super+L`, `Super+Left/Right/Up/Down`), and dark translucent `xfce4-terminal` (`JetBrains Mono`)
- **Cinnamon Edition** (`cinnamon`) — Manjaro-inspired Cinnamon defaults compiled via `gsettings` schema override (`adw-gtk3-dark`, `Papirus-Dark`, 36px bottom panel, 4 workspaces, Nemo location bar, desktop effects, and `Super` shortcuts)

## Kernel & Garuda-Inspired Features

- **`linux-zen` kernel + `linux-zen-headers`** — lower latency and better desktop/gaming responsiveness
- **Kernel & network tuning** (`/etc/sysctl.d/99-archlite-performance.conf`): zram-tuned `vm.swappiness=100`, `vm.vfs_cache_pressure=50`, `vm.page-cluster=0`, high inotify watches (`524288`), **CAKE** qdisc & **TCP BBR** congestion control (`tcp_bbr` auto-loaded)
- **Automatic I/O schedulers** (`/etc/udev/rules.d/60-archlite-ioschedulers.rules`): `none` (NVMe), `mq-deadline` (SSD), `bfq` (HDD)
- **ZRAM compressed swap** (`zstd`, `zram-generator`) pre-configured
- **Fast shutdown** (`DefaultTimeoutStopSec=15s`)
- **Responsiveness & Snapshot tools** (all official Arch `extra` repos): `earlyoom`, `irqbalance`, `gamemode`, `power-profiles-daemon`, `reflector`, `snapper`, `snap-pac`, `grub-btrfs`, `inotify-tools`, `accountsservice`
- **Modern CLI stack**: `starship` prompt, `eza`, `bat`, `ripgrep`, `fd`, `zoxide`, `fzf`, `btop`, `htop`, `fastfetch`, `nano-syntax-highlighting`
- **ArchLite Assistant** (`~/Scripts/archlite-assistant` or `assistant` alias): Garuda-inspired CLI helper for updates, mirror refresh, cache cleanup, orphan removal, keyring repair, zram/BBR/scheduler inspection, failed services, and Btrfs snapshots

## ArchLite Installer (`alinstall` v2.0.0)

Launch **Install ArchLite** from the desktop/menu, or run:

```bash
sudo alinstall --log
```

Features:
- Auto-detects edition (`XFCE` / `Cinnamon`) and configures **LightDM** automatically
- Relocates `vmlinuz-linux-zen` and configures `linux-zen.preset` / `mkinitcpio -p linux-zen`
- Pre-flight hardware & network status dashboard (CPU, RAM, UEFI/BIOS, TRIM/SSD, online/offline)
- **Auto-partitioning**: choose `ext4` or `btrfs` (`@`, `@home`, `@var_log`, `compress=zstd`) and swap (`zram`, `swapfile`, `swap partition`, or `none`)
- **System Tweaks step**: UFW firewall, SSD `fstrim.timer`, Bluetooth, `earlyoom`, `irqbalance`, `power-profiles-daemon`, **Snapper + bootable `grub-btrfs`** (on Btrfs root), pacman (`Color`, `ILoveCandy`, `ParallelDownloads`), and optional `[multilib]`
- **X11 keyboard config** (`/etc/X11/xorg.conf.d/00-keyboard.conf`), optional full name & LightDM autologin, final summary screen

## Building ISOs on GitHub Actions

1. Go to **Actions → Build ArchLite ISO → Run workflow**
2. Choose `xfce`, `cinnamon`, or `both`
3. Optionally enable **Publish built ISO(s) to a GitHub Release**
4. Download the ISO and `.sha256` from Artifacts (or Releases)

Pushing a tag matching `v*` builds both editions and publishes a GitHub Release automatically.

## License

GPL-3.0 (see [LICENSE](LICENSE)). Based on ArchBang / archiso.
