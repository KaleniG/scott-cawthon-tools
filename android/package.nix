{ lib
, stdenv
, fetchurl
, makeWrapper
, makeDesktopItem
, copyDesktopItems
, qemu_kvm
, libarchive
, cpio
, coreutils
, e2fsprogs
, gnugrep
, libnotify
, util-linux
, zenity
  # Where the game and its progress are kept, e.g. "$HOME/Games/@FOLDER@".
  # null: ~/.local/share/@NAME@
, gameFolder ? null
}:

let
  # A free Android for PCs. Version 7.1, the newest one there is for 32-bit
  # processors: the game has no 64-bit code.
  android = fetchurl {
    url = "https://downloads.sourceforge.net/project/android-x86/Release%207.1/android-x86-7.1-r5-k419.iso";
    name = "android-x86-7.1-r5-k419.iso";
    hash = "sha256-zBGDpWYUa1c69LbMSmbIcOngrssYuqAYNFYBNFC2Htg=";
  };

  wrapperArgs = [
    "--set" "@VAR@_PACKAGED" "1"
    "--prefix" "PATH" ":" (lib.makeBinPath [ qemu_kvm coreutils e2fsprogs gnugrep libnotify util-linux zenity ])
  ] ++ lib.optionals (gameFolder != null) [
    # Double quotes, so that $HOME in it works.
    "--run" ''export @VAR@_DIR="''${@VAR@_DIR:-${gameFolder}}"''
  ];
in
stdenv.mkDerivation {
  pname = "@NAME@";
  version = "1.0.0";

  src = lib.fileset.toSource {
    root = ./.;
    fileset = lib.fileset.unions [ ./@NAME@ ./icon.png ./android ];
  };

  nativeBuildInputs = [ makeWrapper copyDesktopItems libarchive cpio ];
  hardeningDisable = [ "all" ]; # controls.c has no C library to go with it
  dontConfigure = true;

  desktopItems = [
    (makeDesktopItem {
      name = "@NAME@";
      desktopName = @NIXTITLE@;
      comment = @NIXCOMMENT@;
      exec = "@NAME@ choose";
      icon = "@NAME@";
      categories = [ "Game" ];
      startupWMClass = "qemu";
      actions.full = { name = "Play in Full Screen"; exec = "@NAME@ play"; };
      actions.window = { name = "Play in a Small Window"; exec = "@NAME@ window"; };
    })
  ];

  buildPhase = ''
    runHook preBuild
    mkdir system
    bsdtar -xf ${android} -C system kernel initrd.img
    chmod u+w system/*
    mv system/initrd.img system/initrd-android.img
    CC=$CC TIME=1 bash android/build.sh system
    runHook postBuild
  '';

  installPhase = ''
    runHook preInstall
    install -Dm755 @NAME@ $out/bin/@NAME@
    install -Dm644 icon.png $out/share/icons/hicolor/256x256/apps/@NAME@.png
    system=$out/share/@NAME@
    install -Dm644 -t $system system/kernel system/initrd.img
    install -Dm755 -t $system system/gamepad system/window.so
    ln -s ${android} $system/android.iso
    runHook postInstall
  '';

  postFixup = ''
    wrapProgram $out/bin/@NAME@ --set @VAR@_SYSTEM $out/share/@NAME@ ${lib.escapeShellArgs wrapperArgs}
  '';

  meta = {
    description = "Plays the @KIND@ game @METATITLE@ on a PC, with keyboard, mouse or gamepad; the game itself is not included";
    homepage = "https://github.com/KaleniG/@NAME@";
    license = lib.licenses.mit;
    mainProgram = "@NAME@";
    platforms = [ "x86_64-linux" ];
  };
}
