#!/usr/bin/env bash
set -euo pipefail
# Run inside the disposable Debian job container, which cannot nest a Nix sandbox.
export NIX_CONFIG="sandbox = false"
export NIX_PATH="nixpkgs=https://releases.nixos.org/nixpkgs/nixpkgs-27.05pre1144026.1e69be93f906/nixexprs.tar.xz"
nix-build --no-out-link packaging/nix
