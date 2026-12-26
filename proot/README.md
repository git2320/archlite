# ArchLite PRoot Edition

Lightweight **ArchLite Linux** rootfs designed for **Termux (`proot-distro`)**, raw `proot`, and **standalone Android PRoot apps** — built exclusively on **GitHub Actions** for both **`aarch64`** (native `ubuntu-24.04-arm`) and **`x86_64`**.

## Flavors
- **`cli`** — minimal, ultra-fast ArchLite terminal environment (`starship`, `fastfetch` + custom ArchLite PNG via `chafa`, `eza`, `bat`, `ripgrep`, `fd`, `fzf`, `zoxide`, `btop`, `htop`, `nano`, `git`, `openssh`)
- **`xfce`** — everything in `cli` + **XFCE desktop** (compositor off for smooth Android performance), **TigerVNC**, **PulseAudio**, **ArchLite Center**, **ArchLite Hello**, and **`archlite-update-apps`**

## PRoot-Specific Optimizations
- `pacman.conf` ships with **`DisableSandbox`** and **`#CheckSpace`** so `pacman` 7.x runs reliably under PRoot on Android.
- `GSK_RENDERER=cairo`, `GDK_BACKEND=x11`, and `NO_AT_BRIDGE=1` so GTK4 apps (`archlite-center`, `archlite-hello`) render cleanly over Termux-X11 and VNC.
- Device nodes under `/dev/*` are stripped from the final tarball so **both Termux and Android Java/Kotlin/Rust extractors** unpack it cleanly.
- No kernel, bootloader, `mkinitcpio`, or hardware daemon bloat.

## Install in Termux (`proot-distro`)

```bash
pkg install proot-distro curl
curl -fsSL -o "$PREFIX/etc/proot-distro/archlite.sh" \
  https://github.com/git2320/archlite/releases/download/proot-latest/archlite.sh
proot-distro install archlite
proot-distro login archlite
```

Inside ArchLite PRoot:
```bash
fastfetch          # custom ArchLite logo via chafa
archlite-setup     # optional non-root sudo user + update
archlite-x11       # launch XFCE on Termux-X11 (DISPLAY=:0)
archlite-vnc start # launch XFCE via TigerVNC (:1, port 5901)
```

## Android App Integration (`manifest.json`)

Every release publishes **`manifest.json`** alongside the tarballs and `SHA256SUMS`:
```text
https://github.com/git2320/archlite/releases/download/proot-latest/manifest.json
```

Each entry in `builds[]` includes `filename`, `arch`, `flavor`, `size_bytes`, `sha256`, `url`, and `sha256_url` so your Android app can fetch, verify SHA-256, extract, and launch deterministically.

Inside the extracted rootfs, `/usr/local/bin/archlite-app-info` prints a JSON capability summary (`arch`, `flavor`, `has_xfce`, `has_vnc`, `has_center`, launchers).

## Building on GitHub Actions

Go to **Actions → Build ArchLite PRoot → Run workflow** (on the `proot` branch), pick `arch` (`aarch64`, `x86_64`, or `both`) and `flavor` (`xfce`, `cli`, or `both`). Tagging `proot-v*` builds all variants and publishes a release automatically.
