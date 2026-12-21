#!/usr/bin/env bash
# Container entry point. Run only in an isolated CI image.
set -euo pipefail
case "${1:-}" in
    arch)
        pacman -Syu --noconfirm --needed base-devel python python-gobject python-pillow \
            quickshell niri sway dbus libnotify qt6-multimedia qt6-multimedia-ffmpeg \
            xorg-xwayland ttf-dejavu
        useradd -m builder
        runuser -u builder -- bash tools/ci/package.sh arch
        exec runuser -u builder -- dbus-run-session -- bash tools/ci/wayland.sh
        ;;
    debian)
        apt-get update -qq
        apt-get install -y python3 make dpkg-dev
        ;;
    fedora)
        dnf -y install python3 make rpm-build cpio
        ;;
    nix)
        apt-get update -qq
        apt-get install -y nix-bin ca-certificates
        exec bash tools/ci/nix.sh
        ;;
    *) echo "usage: $0 arch|debian|fedora|nix" >&2; exit 2 ;;
esac
make check
bash tools/ci/package.sh "$1"
