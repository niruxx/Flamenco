{ pkgs ? import <nixpkgs> {} }:

let
  fs = pkgs.lib.fileset;
in pkgs.stdenvNoCC.mkDerivation {
  pname = "flamenco-shell";
  version = "12.1.2027";
  src = fs.toSource {
    root = ../..;
    fileset = fs.unions [ ../../Makefile ../../bin ../../shell ../../data ];
  };
  nativeBuildInputs = [ pkgs.python3 ];
  dontBuild = true;
  installPhase = ''
    make install PREFIX="$out"
    patchShebangs --build "$out/share/flamenco-shell/flamenco"
  '';
  doInstallCheck = true;
  installCheckPhase = ''
    export HOME="$TMPDIR/home"
    mkdir -p "$HOME"
    "$out/bin/flamenco" niri-config --print > "$TMPDIR/generated.kdl"
    grep -F 'spawn-at-startup "flamenco" "run"' "$TMPDIR/generated.kdl"
  '';
}
