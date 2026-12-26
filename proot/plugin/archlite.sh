# Termux proot-distro plug-in for ArchLite Linux (PRoot Edition)
# Install:
#   cp archlite.sh "$PREFIX/etc/proot-distro/archlite.sh"
#   proot-distro install archlite
#   proot-distro login archlite

DISTRO_NAME="ArchLite Linux"
DISTRO_COMMENT="Lightweight ArchLite PRoot (${ARCHLITE_FLAVOR:-xfce} edition) with custom Fastfetch, Starship, and optional XFCE."

# Replaced automatically by GitHub Actions build-proot.yml with real release URLs & SHA-256 sums
TARBALL_URL['aarch64']="https://github.com/git2320/archlite/releases/download/proot-latest/archlite-proot-xfce-aarch64.tar.xz"
TARBALL_SHA256['aarch64']="__SHA256_AARCH64__"

TARBALL_URL['x86_64']="https://github.com/git2320/archlite/releases/download/proot-latest/archlite-proot-xfce-x86_64.tar.xz"
TARBALL_SHA256['x86_64']="__SHA256_X86_64__"

TARBALL_STRIP_OPT=1

distro_setup() {
    run_proot_cmd pacman-key --init || true
    if [ "$(uname -m)" = "aarch64" ]; then
        run_proot_cmd pacman-key --populate archlinuxarm || true
    else
        run_proot_cmd pacman-key --populate archlinux || true
    fi
    run_proot_cmd /bin/bash -c 'echo "ArchLite PRoot ready! Run: fastfetch, archlite-setup, or archlite-x11"'
}
