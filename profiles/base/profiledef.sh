#!/usr/bin/env bash
# ArchLite Linux profile — __EDITION_LABEL__ Edition

iso_name="archlite-__EDITION__"
iso_label="ARCHLITE___EDITION_UPPER___$(date +%d%m%y)"
iso_publisher="ArchLite <https://github.com/git2320/archlite>"
iso_application="ArchLite Linux Live ISO (__EDITION_LABEL__)"
iso_version="$(date +%Y.%m.%d)"
install_dir="arch"
buildmodes=("iso")
bootmodes=('bios.syslinux'
           'uefi.systemd-boot')
arch="x86_64"
pacman_conf="pacman.conf"
airootfs_image_type="squashfs"
airootfs_image_tool_options=('-comp' 'xz' '-Xbcj' 'x86' '-b' '1M' '-Xdict-size' '1M')
bootstrap_tarball_compression=('zstd' '-c' '-T0' '--auto-threads=logical' '--long' '-19')
file_permissions=(
  ["/etc/shadow"]="0:0:400"
  ["/etc/sudoers.d"]="0:0:750"
  ["/etc/sudoers.d/10-live-nopasswd"]="0:0:440"
  ["/etc/skel/.xinitrc"]="0:0:755"
  ["/etc/skel/Desktop/archlite-installer.desktop"]="0:0:755"
  ["/etc/skel/Scripts/"]="0:0:755"
  ["/usr/bin/archlite-center"]="0:0:755"
  ["/usr/local/bin/archlite-installer"]="0:0:755"
  ["/usr/local/bin/archlite-trust-desktop"]="0:0:755"
  ["/usr/local/bin/archlite-update-apps"]="0:0:755"
  ["/usr/share/archlite-installer/installer"]="0:0:755"
  ["/usr/share/archlite-installer/bootloader.sh"]="0:0:755"
  ["/usr/share/archlite-installer/post-install.sh"]="0:0:755"
  ["/usr/share/archlite-installer/remove_ucode.sh"]="0:0:755"
  ["/usr/share/applications/archlite-center.desktop"]="0:0:644"
  ["/usr/share/applications/archlite-hello.desktop"]="0:0:644"
  ["/usr/share/applications/archlite-installer.desktop"]="0:0:644"
  ["/usr/share/applications/archlite-updater.desktop"]="0:0:644"
)
