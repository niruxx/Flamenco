# Fix this

Work left after making Flamenco 2.0 the only layout (30 December 2026).

## System

- [ ] **Rebuild Quickshell for Qt 6.12.1.** The installed package was built against Qt 6.12.0. Quickshell warns on every start that this is likely to cause crashes. Do this first, then rerun the tests below.

## Check by hand

- [ ] **Notification panel:** click the bell in a real Wayland session. The panel should open at the bell and fit its contents. Its placement code changed, and it can't be tested offscreen.

## Failing tests

The first two also time out on `a113eb8`, before the layout change. The cause isn't known yet.

- [ ] `tests.test_launcher`: `test_right_click_menu` times out after 10 seconds.
- [ ] `tests.test_notification_icons`: `test_named_icons` times out after 12 seconds.
- [ ] `tests.test_translations`: `test_spanish_is_complete` and `test_placeholders_survive` fail because "XDG portal file chooser backend." is missing from `shell/assets/i18n/es.json`.

Rerun them with:

```sh
python3 -m unittest tests.test_launcher tests.test_notification_icons tests.test_translations
```

Run this in a system terminal. The VS Code Flatpak can't see Quickshell, so tests that need it are skipped there.

## Before release

- [ ] **Rebuild the Arch package.** `packaging/arch/pkg` still contains the old layouts.
- [ ] **Add a changelog entry** in `shell/assets/changelog.json`: Flamenco 2.0 is the only layout, the notch layout moves to it on upgrade, and saved custom layouts are removed.
