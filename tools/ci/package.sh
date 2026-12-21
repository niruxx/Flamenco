#!/usr/bin/env bash
# Build and unpack locally. Never install into the runner's system prefix.
set -euo pipefail
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir "$work/unpacked" "$work/home"
case "${1:-}" in
    arch)
        # makepkg needs a writable checkout and refuses to run as root.
        mkdir -p "$work/src/packaging/arch"
        cp -r bin shell data examples README.md docs "$work/src/"
        cp packaging/arch/{PKGBUILD,flamenco-shell.install} "$work/src/packaging/arch/"
        (
            cd "$work/src/packaging/arch"
            makepkg --nodeps --clean
            pacman -Qp ./*.pkg.tar.zst
            bsdtar -xf ./*.pkg.tar.zst -C "$work/unpacked"
        )
        ;;
    debian)
        make install PREFIX="$work/stage/usr"
        mkdir "$work/stage/DEBIAN"
        cat > "$work/stage/DEBIAN/control" <<'DEB'
Package: flamenco-shell-ci
Version: 0.1
Architecture: all
Maintainer: Flamenco CI <ci@example.invalid>
Description: Temporary Flamenco install layout test
DEB
        dpkg-deb --root-owner-group --build "$work/stage" "$work/test.deb"
        dpkg-deb -x "$work/test.deb" "$work/unpacked"
        ;;
    fedora)
        export FLAMENCO_SOURCE="$PWD"
        cat > "$work/test.spec" <<'RPM'
Name: flamenco-shell-ci
Version: 0.1
Release: 1
Summary: Temporary Flamenco install layout test
License: LicenseRef-Flamenco
BuildArch: noarch
%description
Flamenco CI install check
%install
make -C "$FLAMENCO_SOURCE" install PREFIX="%{buildroot}/usr"
%files
/usr/bin/flamenco
/usr/share/*
RPM
        rpmbuild --define "_topdir $work" -bb "$work/test.spec"
        (cd "$work/unpacked" && rpm2cpio "$work"/RPMS/noarch/*.rpm | cpio -idm)
        ;;
    *) echo "usage: $0 arch|debian|fedora" >&2; exit 2 ;;
esac

prefix="$work/unpacked/usr"
cmp shell/shell.qml "$prefix/share/flamenco-shell/shell/shell.qml"
cmp data/niri/config.kdl "$prefix/share/flamenco-shell/niri/config.kdl"
test -s "$prefix/share/applications/flamenco-settings.desktop"
(cd "$work/home" && env -i HOME="$work/home" PATH=/usr/bin:/bin \
    "$prefix/bin/flamenco" niri-config --print > generated.kdl)
grep -F 'spawn-at-startup "flamenco" "run"' "$work/home/generated.kdl"
