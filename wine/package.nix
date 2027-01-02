{ lib
, stdenv
#{dxvk
, fetchurl
#}
, makeWrapper
, makeDesktopItem
, copyDesktopItems
, winePackages
  # Not called "wine", or callPackage would fill in the stable 11.0.
, winePackage ? (if lib.versionAtLeast winePackages.stable.version "11.21" then winePackages.stable else winePackages.unstable)
, coreutils
, findutils
, gnugrep
, gnused
#{built
, libx11
#}
#{keeping
, libxcomposite
#}
#{cover
, libxrandr
#}
#{inno
, innoextract
#}
#{rar
, libarchive
#}
, libnotify
, p7zip
, util-linux
#{xdo
, xdotool
#}
#{watch
, xwayland
#}
#{window
, zenity
#}
#{loaded
, pkgsCross
#}
#{midi
, fluidsynth
, soundfont-generaluser-gs
#}
#{controls
, libxext
, pkgsCross
#}
#{server
, bash
, iproute2
#}
  # Where the game is kept, e.g. "$HOME/Games/@FOLDER@".
  # null: ~/.local/share/@NAME@
, gameFolder ? null
}:

let
#{dxvk
  # Only its d3d9.dll, for 32-bit programs
  dxvk = fetchurl {
    url = "https://github.com/doitsujin/dxvk/releases/download/v2.7.1/dxvk-2.7.1.tar.gz";
    hash = "@DXVKHASH@";
  };

#}
#{controls
  # A small Windows program that looks where the fields and lists of the game are
  controls = (pkgsCross.mingw-msvcrt-i686 or pkgsCross.mingw32).stdenv.mkDerivation {
    name = "@NAME@-controls";
    src = ./controls;
    buildPhase = "$CC -O2 -Wall -Wextra -static -o controls.exe controls.c";
    installPhase = "install -Dm644 -t $out controls.exe";
  };

#}
#{loaded
  # Two small Windows programs that are loaded with the game, see the folder @HELP@
  helper = (pkgsCross.mingw-msvcrt-i686 or pkgsCross.mingw32).stdenv.mkDerivation {
    name = "@NAME@-helper";
    src = ./@HELP@;
    buildPhase = ''
      $CC -O2 -Wall -Wextra -static -o start.exe start.c
      $CC -O2 -Wall -Wextra -static -shared -o @HELP@.dll @HELP@.c
    '';
    installPhase = "install -Dm644 -t $out start.exe @HELP@.dll";
  };

#}
  wrapperArgs = [
    "--set" "@VAR@_PACKAGED" "1"
    "--prefix" "PATH" ":" (lib.makeBinPath [
      winePackage coreutils findutils gnugrep gnused libnotify p7zip util-linux@EXTRAPATH@
    ])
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
    fileset = lib.fileset.unions [ ./@NAME@ ./icon.png@EXTRASRC@ ];
  };

  nativeBuildInputs = [ makeWrapper copyDesktopItems ];
#{built
  buildInputs = [ libx11@EXTRALIBS@ ];
#}
  dontConfigure = true;
#{built
  buildPhase = ''
    runHook preBuild
#{bars
    $CC -O2 -Wall -Wextra -o bars bars.c -lX11
#}
#{window
    $CC -O2 -Wall -Wextra -shared -fPIC -o frame.so frame.c -ldl
#}
#{native
    $CC -O2 -Wall -Wextra -shared -fPIC -o fit.so fit.c -ldl
#}
#{cover
    $CC -O2 -Wall -Wextra -o cover cover.c -lX11 -lXrandr@COVERLIBS@
#}
#{controls
    $CC -O2 -Wall -Wextra -o holes controls/holes.c -lX11 -lXext
#}
    runHook postBuild
  '';
#}
#{no-built
  dontBuild = true;
#}

  desktopItems = [
    (makeDesktopItem {
      name = "@NAME@";
      desktopName = @NIXTITLE@;
      comment = @NIXCOMMENT@;
      exec = "@NAME@@CHOOSE@";
      icon = "@NAME@";
      categories = [ "Game" ];
      startupWMClass = "@DESKTOPCLASS@";
#{window
      actions.full = { name = "Play in Full Screen"; exec = "@NAME@ play"; };
      actions.window = { name = "Play in a Small Window"; exec = "@NAME@ window"; };
#}
#{kliktopia
      actions.online = { name = "Play Online (Kliktopia)"; exec = "@NAME@ online"; };
#}
    })
  ];

  installPhase = ''
    runHook preInstall
    install -Dm755 @NAME@ $out/bin/@NAME@
    install -Dm644 icon.png $out/share/icons/hicolor/256x256/apps/@NAME@.png
#{dxvk
    mkdir -p $out/share/@NAME@
    tar -xzf ${dxvk} -C $out/share/@NAME@ --strip-components=2 dxvk-2.7.1/x32/d3d9.dll
#}
#{built
#{bars
    install -Dm755 bars $out/libexec/@NAME@/bars
#}
#{window
    install -Dm755 frame.so $out/libexec/@NAME@/frame.so
#}
#{native
    install -Dm755 fit.so $out/libexec/@NAME@/fit.so
#}
#{cover
    install -Dm755 cover $out/libexec/@NAME@/cover
#}
#{controls
    install -Dm755 holes $out/libexec/@NAME@/holes
#}
#}
#{font
    install -Dm644 -t $out/share/@NAME@/fonts fonts/*
#}
    runHook postInstall
  '';

  postFixup = ''
    wrapProgram $out/bin/@NAME@ ${lib.escapeShellArgs wrapperArgs}@EXTRAWRAP@
  '';

  meta = {
    description = "Setup and launcher for @METATITLE@ (@YEAR@) with Wine; the game itself is not included";
    homepage = "https://github.com/KaleniG/@NAME@";
    license = lib.licenses.mit;
    mainProgram = "@NAME@";
    platforms = [ "x86_64-linux" ];
  };
}
