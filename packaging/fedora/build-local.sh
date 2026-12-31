#!/usr/bin/env bash
# Build the Fedora package from this checkout into dist/ (or the folder given).
# Uses rpmbuild when it's installed, otherwise a Fedora container through podman.
set -euo pipefail
src=$(cd "$(dirname "$0")/../.." && pwd)
out=${1:-$src/dist}
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/SOURCES" "$out"
tar -C "$src" --exclude=__pycache__ --exclude=.qmlls.ini -czf "$work/SOURCES/flamenco-shell.tar.gz" \
    bin shell data examples docs README.md packaging/arch/PKGBUILD
cp "$src/packaging/fedora/flamenco-shell.spec" "$work/"
if command -v rpmbuild >/dev/null; then
    rpmbuild --define "_topdir $work" -bb "$work/flamenco-shell.spec"
else
    podman run --rm -v "$work:/work:Z" "${FEDORA_IMAGE:-registry.fedoraproject.org/fedora:latest}" sh -c \
        'dnf -q -y install rpm-build python3 && rpmbuild --define "_topdir /work" -bb /work/flamenco-shell.spec'
fi
cp "$work"/RPMS/noarch/*.rpm "$out/"
ls "$out"/*.rpm
