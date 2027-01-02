# Build with packaging/fedora/build-local.sh, which makes the source archive.
Name:           flamenco-shell
Epoch:          3
Version:        1.1.2027
Release:        2%{?dist}
Summary:        Quickshell desktop shell for Umbriel, niri and Hyprland
License:        LicenseRef-Flamenco AND Apache-2.0 AND OFL-1.1
URL:            https://github.com/niruxx/Flamenco
Source0:        %{name}.tar.gz
BuildArch:      noarch
BuildRequires:  python3

# Fedora's own 0.2.1 snapshot crashes loading settings.json; COPR errornointernet/quickshell has 0.3
Requires:       quickshell >= 0.3
Requires:       qt6-qtmultimedia
Requires:       qt6-qtdeclarative
Requires:       python3
Requires:       python3-pillow
Requires:       python3-gobject
Requires:       procps-ng
Requires:       clamav
Requires:       bubblewrap
Requires:       xsettingsd
Requires:       xrandr
Requires:       xrdb

Recommends:     NetworkManager
Recommends:     bluez
Recommends:     upower
Recommends:     brightnessctl
Recommends:     grim
Recommends:     slurp
Recommends:     jq
Recommends:     libnotify
Recommends:     wl-clipboard
Recommends:     cliphist
Recommends:     matugen
Recommends:     qt5ct
Recommends:     qt6ct
Recommends:     plasma-breeze
Recommends:     xdg-desktop-portal-gtk
Suggests:       niri
Suggests:       sway
Suggests:       labwc
Suggests:       wlr-randr
Suggests:       xdg-desktop-portal-gnome
Suggests:       xdg-desktop-portal-wlr
Suggests:       cava
Suggests:       gammastep
Suggests:       wf-recorder
Suggests:       tesseract
Suggests:       ddcutil
Suggests:       fprintd
Suggests:       greetd
Suggests:       clamav-freshclam

%description
A bar, launcher, control center, notifications, lock screen and Settings app for
Wayland compositors, with Qt and GTK app theming.

%prep
%autosetup -c

%install
# the same files as the Arch package
startdir="$PWD/packaging/arch"
pkgdir="%{buildroot}"
. packaging/arch/PKGBUILD
package

%files
%license %{_datadir}/licenses/flamenco-shell/
%doc %{_datadir}/doc/flamenco-shell/
%{_bindir}/flamenco
%{_datadir}/flamenco-shell/
%{_datadir}/sounds/flamenco/
%{_datadir}/fonts/flamenco-shell/
%{_datadir}/applications/flamenco-settings.desktop
%{_datadir}/icons/Flamenco-Material/
%{_datadir}/icons/hicolor/scalable/apps/flamenco-settings.svg
