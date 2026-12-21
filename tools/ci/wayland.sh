#!/usr/bin/env bash
# Start inside a private dbus-run-session as an unprivileged user.
set -euo pipefail
export XDG_RUNTIME_DIR
XDG_RUNTIME_DIR=$(mktemp -d)
export WLR_BACKENDS=headless WLR_LIBINPUT_NO_DEVICES=1 WLR_RENDERER=pixman
export QT_QPA_PLATFORM=wayland QT_QUICK_BACKEND=software
command -v qs
# A plain copy avoids requesting the packaged file capabilities in a container.
cp "$(command -v sway)" "$XDG_RUNTIME_DIR/sway"
touch "$XDG_RUNTIME_DIR/config"
"$XDG_RUNTIME_DIR/sway" -c "$XDG_RUNTIME_DIR/config" >"$XDG_RUNTIME_DIR/sway.log" 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true; wait "$pid" || true; rm -rf "$XDG_RUNTIME_DIR"' EXIT
for i in {1..100}; do
    for socket in "$XDG_RUNTIME_DIR"/wayland-*; do
        if [[ -S "$socket" ]]; then
            export WAYLAND_DISPLAY=${socket##*/}
            make check
            exit 0
        fi
    done
    sleep 0.1
done
cat "$XDG_RUNTIME_DIR/sway.log" >&2
exit 1
