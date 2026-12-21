# Regression tests before merging

Every pull request needs passing CI on the revision being merged, evidence that the intended behavior works, and a check that existing behavior still works. This applies to AI-assisted and human-written changes alike.

## Merge checklist

- [ ] Run `make check` from the repository root with Python 3 and GNU Make. Read the list of skipped tests.
- [ ] For a bug fix, add a regression test that fails before the fix and passes after it. For new behavior, cover the normal path and at least one failure or cancellation path. When automation is impractical, provide repeatable manual steps with expected and observed results.
- [ ] Exercise the affected areas below. For documentation-only changes, verify the changed links, commands and examples.
- [ ] Record commands, environment, results, skips and manual checks in the PR. Include screenshots or a short recording for visible changes when practical.
- [ ] Confirm the **arch**, **debian**, **fedora** and **nix** jobs in [Regression](../.github/workflows/regression.yml) are green on the latest revision. Resolve failures and rerun after fixes. A cancelled, pending or missing job does not count as a pass.

## What runs automatically

GitHub Actions runs on every push, pull request update and merge queue group. A push containing several commits tests the resulting tip. Run `make check` locally to check an individual commit. The command scans QML with `tools/qmlcheck.py` and runs Python unittest discovery.

| Job | Checks |
| --- | --- |
| arch | Builds the repository PKGBUILD with makepkg as an unprivileged user, extracts the package, exercises the installed CLI and runs `make check` under headless Sway with Quickshell and a private D-Bus session. |
| debian | Runs portable checks on Debian stable, builds a temporary DEB from the Makefile install tree, extracts it and exercises the CLI. |
| fedora | Runs portable checks on Fedora latest, builds a temporary RPM, extracts it and exercises the CLI. |
| nix | Builds [the Nix derivation](../packaging/nix/default.nix) against a fixed nixpkgs snapshot and checks the installed CLI with a clean home directory. |

The package checks generate a Niri configuration with `--print`. The DEB and RPM are disposable packaging tests. They do not declare full runtime dependencies or certify a working graphical session. The Arch build skips dependency resolution with `--nodeps`. The Nix derivation installs shell files and a Python CLI and expects an external Quickshell installation for desktop use.

## Checks by change type

| Area | Before merging |
| --- | --- |
| Launcher, panels and controls | Exercise mouse and keyboard, focus, Escape and repeated open/close. Check the affected layouts, light and dark palettes, normal speed and disabled animations. For folders, try both views, a short hover, a completed drop, adding to an existing folder and cancelling. |
| Settings, layouts and upgrades | Test a fresh profile and an existing one. Change a setting, reload, and verify persistence, defaults and preservation of unrelated preferences. |
| Compositor, shortcuts and displays | Test the affected Niri or Hyprland session. Validate generated configuration and confirm existing bindings still work. For output changes check scaling, reconnect and recovery from an invalid choice. |
| CLI, downloads and system integration | Exercise valid input, malformed input, missing dependencies and denied access. Use fixtures or disposable environments for system changes. Verify failure leaves existing files intact and no secrets appear in logs. |
| Packaging and installation | Build each affected target. Check first install, upgrade or reinstall, CLI and asset lookup, then uninstall under a temporary prefix. Verify unrelated files survive. |

## Skips and desktop testing

Portable containers skip tests requiring Quickshell, Wayland or optional libraries. Headless Sway covers many UI paths but cannot exercise Niri IPC, hardware or every compositor feature. If a skipped test covers your change, run it in a suitable environment or document an equivalent manual check before merging.

On a disposable Niri session, run `make check` for the regular integration tests. The optional live switcher test opens two windows. Opt in with the following command.

```sh
FLAMENCO_TEST_LIVE=1 python3 -m unittest discover -v -s tests -p test_live_switcher.py
```

## Reproduce the container jobs

Use Docker or substitute Podman. Run from the repository root. The entry script installs distribution packages and is intended only for disposable containers.

```sh
docker run --rm -v "$PWD:/src:ro" -w /src archlinux:latest bash tools/ci/check.sh arch
docker run --rm -v "$PWD:/src:ro" -w /src debian:stable bash tools/ci/check.sh debian
docker run --rm -v "$PWD:/src:ro" -w /src fedora:latest bash tools/ci/check.sh fedora
docker run --rm -v "$PWD:/src:ro" -w /src debian:stable bash tools/ci/check.sh nix
```

Maintainers can enforce the checklist's CI requirement by marking the four job checks as required in the protected branch ruleset after the first workflow run.
