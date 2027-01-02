PREFIX ?= $(HOME)/.local
SHARE  := $(PREFIX)/share/flamenco-shell
BIN    := $(PREFIX)/bin

.PHONY: install uninstall dev run

# Copy the shell to $(PREFIX)/share/flamenco-shell and the CLI to $(PREFIX)/bin.
install:
	install -d $(SHARE) $(BIN)
	cp -r shell $(SHARE)/
	install -Dm644 data/niri/config.kdl $(SHARE)/niri/config.kdl
	install -Dm644 data/hypr/hyprland.conf $(SHARE)/hypr/hyprland.conf
	install -Dm644 data/hypr/hyprland.lua $(SHARE)/hypr/hyprland.lua
	install -m 755 bin/flamenco-launcher $(SHARE)/flamenco
	install -m 644 bin/flamenco $(SHARE)/flamenco_cli.py
	python3 -m compileall -q -f --invalidation-mode checked-hash $(SHARE)/flamenco_cli.py
	install -d $(PREFIX)/share/sounds
	cp -r data/sounds/flamenco $(PREFIX)/share/sounds/
	ln -sf ../share/flamenco-shell/flamenco $(BIN)/flamenco
	install -Dm644 data/flamenco-settings.desktop $(PREFIX)/share/applications/flamenco-settings.desktop
	install -Dm644 data/flamenco-settings.svg $(PREFIX)/share/icons/hicolor/scalable/apps/flamenco-settings.svg
	cp -r data/icons/Flamenco-Material $(PREFIX)/share/icons/
	@echo "Installed. Add the output of 'flamenco niri-config' to ~/.config/niri/config.kdl"

# Symlink instead of copying, so edits in this checkout are live (Quickshell hot-reloads).
dev:
	install -d $(BIN)
	ln -sf $(CURDIR)/bin/flamenco $(BIN)/flamenco
	install -Dm644 data/flamenco-settings.desktop $(PREFIX)/share/applications/flamenco-settings.desktop
	install -Dm644 data/flamenco-settings.svg $(PREFIX)/share/icons/hicolor/scalable/apps/flamenco-settings.svg
	cp -r data/icons/Flamenco-Material $(PREFIX)/share/icons/
	@echo "Linked $(BIN)/flamenco -> $(CURDIR)/bin/flamenco"

uninstall:
	rm -f $(BIN)/flamenco $(PREFIX)/share/applications/flamenco-settings.desktop $(PREFIX)/share/icons/hicolor/scalable/apps/flamenco-settings.svg
	rm -rf $(SHARE) $(PREFIX)/share/sounds/flamenco $(PREFIX)/share/icons/Flamenco-Material

run:
	./bin/flamenco run --fg

.PHONY: check
check:
	python3 tools/qmlcheck.py
	python3 -m unittest discover -v -s tests
