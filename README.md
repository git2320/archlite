# ArchLite Linux

**ArchLite** is a lightweight, Arch Linux-based live distribution evolved from [ArchBang](https://github.com/mrgreen3/archbang).
All **MangoWM / Noctalia / Foot** components have been removed and replaced with two clean, selectable X11 desktop profiles:

- **XFCE Edition** (`xfce`) — classic, ultra-lightweight, responsive desktop
- **Cinnamon Edition** (`cinnamon`) — modern, polished, intuitive desktop

ISOs are built cleanly on **GitHub Actions** (no local build required).

## Features

- **Multi-Profile Architecture**: shared `profiles/base` overlaid with `profiles/xfce` or `profiles/cinnamon`
- **LightDM + GTK Greeter**: configured automatically on installed systems with dark theme (`adw-gtk3-dark`, `Papirus-Dark`, `JetBrains Mono`)
- **PipeWire Audio**: `pipewire`, `pipewire-pulse`, `pipewire-alsa`, `wireplumber`, `pavucontrol`
- **Ready-to-Use Tools**: Firefox, NetworkManager + applet, Blueman, GParted, btop/htop, fastfetch, UFW, zram-generator
- **Enhanced Installer (`alinstall`)**: renamed & upgraded from ArchBang's `abinstall`

## ArchLite Installer (`alinstall`)

Launch **Install ArchLite** from the desktop/application menu, or run:

```bash
sudo alinstall --log
```

Flags: `-l/--log`, `-v/--version`, `-h/--help`.

What's new in `alinstall` v2.0.0:
- Auto-detects the booted edition (`XFCE` or `Cinnamon`) and configures LightDM accordingly
- Pre-flight hardware & network status dashboard (CPU, RAM, UEFI/BIOS, TRIM/SSD, online/offline)
- **Filesystem choice** in Auto-Partition mode: `ext4` or `btrfs` (`@`, `@home`, `@var_log` subvolumes with `compress=zstd`)
- **Swap choice**: `zram` (recommended via `zram-generator`), `swapfile`, `swap partition`, or `none`
- **System Tweaks step**: UFW firewall, weekly SSD `fstrim.timer`, Bluetooth, pacman (`Color`, `ILoveCandy`, `ParallelDownloads`), and optional `[multilib]` repo
- **X11 keyboard configuration** via `/etc/X11/xorg.conf.d/00-keyboard.conf`
- Optional user full name and optional LightDM autologin
- Final installation summary screen before reboot

## Building ISOs on GitHub Actions

1. Go to the **Actions** tab on GitHub
2. Select **Build ArchLite ISO**
3. Click **Run workflow**
4. Choose `xfce`, `cinnamon`, or `both`
5. Optionally enable **Publish built ISO(s) to a GitHub Release**
6. Download the ISO and `.sha256` checksum from the workflow artifacts (or Releases)

Tagging a release (e.g. `v1.0.0`) automatically builds both editions and publishes a GitHub Release.

## Repository Structure

```text
archlite/
├── .github/workflows/build-iso.yml   # GitHub Actions ISO builder
├── build                             # ArchISO build script (relocates kernel to /usr/lib/archlite)
├── build-profile.sh                  # Assembles base + edition profile
├── pacman.conf                       # Shared pacman config
└── profiles/
    ├── base/                         # Shared packages, hooks, bootloader, skel, alinstall
    ├── xfce/                         # XFCE edition overlay
    └── cinnamon/                     # Cinnamon edition overlay
```

## Local Profile Assembly (optional)

On an Arch Linux host with `archiso` installed:

```bash
./build-profile.sh xfce .profile-build/xfce
sudo ./build -v -w work/xfce -o out .profile-build/xfce
```

Replace `xfce` with `cinnamon` for the Cinnamon edition.

## License

GPL-3.0 (see [LICENSE](LICENSE)). Based on ArchBang / archiso.
