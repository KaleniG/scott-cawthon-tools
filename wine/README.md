<p align="center"><img src="icon.png" width="128" alt=""></p>

<h1 align="center">@TITLE@</h1>

@ABOUT@ This runs the Windows version on Linux with Wine@INTROEXTRA@.

- [What you need](#what-you-need)
- [NixOS](#nixos) · [Debian, Ubuntu, Mint](#debian-ubuntu-mint) · [Fedora](#fedora) ·
  [Arch](#arch) · [Other Linux](#other-linux) · [Windows](#windows) · [macOS](#macos)
- [Playing](#playing)
- [How it works](#how-it-works)
- [If something doesn't work](#if-something-doesnt-work)
- [Licenses](#licenses)

## What you need

The game itself, `@ARCHIVE@`. It is not in the git repository; the zip version of this project has
it, unpacked, in the folder `Game`.
#{oldname

It also needs `server.exe`, which is not in `@ARCHIVE@`. It is the same file in all other online games by Scott Cawthon, for example *Moon Minions* or *Flannville 2*; put it next to `@ARCHIVE@`. The zip version has it already.
#}

| File | SHA-256 |
| --- | --- |
@FILETABLE@

Also about @DISK@ of disk space.
#{dxvk
The graphics card needs a driver with Vulkan 1.3; everything from about the last ten years has one.
#}

## NixOS

To just try it, without installing anything on your system (needs flakes turned on):

```sh
nix run github:KaleniG/@NAME@ -- install ~/Downloads/"@ARCHIVE@"
nix run github:KaleniG/@NAME@
```

To install it, add the flake and turn it on:

```nix
# flake.nix
inputs.@NAME@ = {
  url = "github:KaleniG/@NAME@";
  inputs.nixpkgs.follows = "nixpkgs";
};
```

```nix
# NixOS configuration
imports = [ inputs.@NAME@.nixosModules.default ];
programs.@NAME@.enable = true;
hardware.graphics.enable32Bit = true;  # the game is a 32-bit program
```

or, with Home Manager:

```nix
imports = [ inputs.@NAME@.homeManagerModules.default ];
programs.@NAME@.enable = true;
```

Rebuild, then install the game itself once:

```sh
@NAME@ install ~/Downloads/"@ARCHIVE@"
```

After that, *@TITLE@* is in your app menu.

From the zip, without GitHub: `url = "path:/where/you/unpacked/it";`, or `nix run path:. -- install`
and then `nix run path:.` in the unpacked folder.

Options, with their defaults:

```nix
programs.@NAME@ = {
  gameFolder = null;  # where the game goes; e.g. "$HOME/Games/@FOLDER@"
                      # null: ~/.local/share/@NAME@
  package = …;        # the launcher itself
};
```

There is also `overlays.default`, which adds `pkgs.@NAME@`.

## Debian, Ubuntu, Mint

```sh
sudo dpkg --add-architecture i386 && sudo apt update
sudo apt install wine wine32:i386 @DEBPKGS@
```

Then, in the folder with this README:

```sh
./@NAME@ install    # with the file or a folder behind it, if it is somewhere else
./@NAME@ menu       # adds it to your app menu
./@NAME@            # starts it
```

## Fedora

```sh
sudo dnf install wine @FEDPKGS@
```

Then the same three commands as for [Debian](#debian-ubuntu-mint).

## Arch

```sh
sudo pacman -S wine @ARCHPKGS@
```

Then the same three commands as for [Debian](#debian-ubuntu-mint).

## Other Linux

Install Wine 10 or newer with support for 32-bit programs, and @OTHERPKGS@. Then use the same three
commands as for [Debian](#debian-ubuntu-mint).

## Windows

The script isn't for it. @WINDOWS@ Not tested here.

## macOS

[CrossOver](https://www.codeweavers.com/crossover) may run it, with the same steps as on Windows.
Not tested here.

## Playing

@CONTROLS@
#{window

**Full screen or a small window:** the game asks when it starts. To skip the question, right-click the game in the app menu, or run `@NAME@ play` or `@NAME@ window`. @WINDOWTEXT@ The window needs a desktop with Wayland.
#}

All commands:

```
#{window
@NAME@                  start the game; asks whether to use full screen or a window
@NAME@ play             start it in full screen
@NAME@ window [SIZE]    start it in a window, @SMALL@ if you don't say how large
#}
#{no-window
#{no-server
@NAME@                  start the game
#}
#}
#{server
@NAME@                  play alone, with a server of its own
#}
#{kliktopia
@NAME@ online           play over the internet, on the server of kliktopia.org
#}
@NAME@ install [FILE]   set everything up
@NAME@ menu             add the game to the app menu (not needed on NixOS)
@NAME@ status           show what is installed where
```

Everything, also your progress, is in `~/.local/share/@NAME@`; to keep it somewhere else, set
`@VAR@_DIR` to that folder, or `gameFolder` on [NixOS](#nixos). To remove everything, delete that
folder and, if you used `menu`, also `~/.local/share/applications/@NAME@.desktop` and
`~/.local/share/icons/hicolor/256x256/apps/@NAME@.png`.

## How it works

#{no-memory
#{no-loaded
The game gets a Wine folder of its own. It is not changed in any way.
#}
#{loaded
The game gets a Wine folder of its own, and its file is not changed.
#}
#}
#{memory
#{no-fades
The game gets a Wine folder of its own. Only one bit in the installed copy is changed, see the next paragraph.
#}
#{fades
The game gets a Wine folder of its own. Only a few bytes in the installed copy are changed, see the next two paragraphs.
#}

**Memory.** Windows gives old programs 2 GB of memory. With Wine, that isn't enough for all the pictures and sounds of this game, and it would crash in the middle of playing. One bit at the start of a program says that it can handle 4 GB. The script sets it before the game starts.
#{fades

**Crashing at the start.** The engine has a mistake: when something has faded in, its picture can still ask for an object that the game has already deleted. With saved progress, that happens in the first second, and often the game closed right away. The script repairs this, too, before the game starts.
#}
#}
#{setup

**The setup** of the game has to run, because the game is packed in it. `install` opens it and says
what to click.
#}
#{nsis

**The installer.** The file is an installer that somebody put around the game. `install` only takes the game itself out of it; nothing else in there is used or started.
#}
#{inno

@INNOTEXT@
#}
#{dxvk

**DXVK.** With Wine's own Direct3D 9, the lower half of the picture stays black in games made with
this engine. [DXVK](https://github.com/doitsujin/dxvk) draws it right. The Nix package brings it;
elsewhere, `install` downloads it.
#}
#{small

**Full screen.** The game switches the screen to a small resolution. With Wine's setting
`EmulateModeset`, Wine enlarges the picture instead, and the real screen stays as it is.
#}
#{oldname

**The server.** The game was made to be played over the internet, at `@OLDNAME@`, and nobody is there any more. But all online games by Scott Cawthon used the same server program, and it works for this one, too. So the script starts both in a network of their own (`unshare`), in which your PC has that name. The game first asks its server for the number of the current version, in a file `ver.imi`, and only goes on if that is its own, @VERSION@; the script writes that file. Nothing leaves your PC, and there are no other players. Some systems don't allow such networks for everybody, for example Ubuntu since 24.04; there, the game starts without a server and stays at its first page.
#}
#{server
#{no-oldname

**The server.** The game was made to be played over the internet, and its server is long gone. But the program of the server came with the game. So the script starts both in a network of their own (`unshare`), in which your PC has the addresses where the game looks for the server. Nothing leaves your PC, and there are no other players. Some systems don't allow such networks for everybody, for example Ubuntu since 24.04; there, the game starts without a server.
#}
#}
#{plain-screen

#{server
**A screen of its own.** So that the window of that server stays out of sight, the game runs in an X server of its own (`Xwayland`, in full screen). This needs a desktop with Wayland; elsewhere, you see that window behind the game.
#}
#{no-server
**A screen of its own.** On the desktop, GNOME often misses that this game draws anything, and the picture stays black. So the game runs in an X server of its own (`Xwayland`, in full screen). This needs a desktop with Wayland; elsewhere, the game starts without it.
#}
#}
#{kliktopia

**Kliktopia.** The people of [kliktopia.org](https://kliktopia.org) changed a copy of the game so that it connects to their server, and that is what `online` starts. It really connects to the internet: others can see the name you choose and what you write.
#}
#{controls

#{server
**Fields and lists.** The name, the chat and the lists are ordinary fields of Windows, and Wine draws the picture of the game above them: you would not see them. `controls/controls.c`, a small Windows program, looks where they are, and `controls/holes.c` cuts holes into the picture there. That only works in an X server with the shape of the picture. So on a desktop with Wayland, the game gets one of its own (`Xwayland`) also in full screen, just as large as the picture, and the desktop enlarges all of it. `fit.c` sees to it that it keeps its shape. For a larger window, `frame.c` tells `Xwayland` to have it enlarged, too.
#}
#{no-server
**The texts.** What somebody says is in an ordinary text field of Windows, which Wine doesn't enlarge. And Wine draws the picture of the game above it: you would not see it. `controls/controls.c`, a small Windows program, looks where it is, and `controls/holes.c` cuts holes into the picture there. That only works in an X server with the shape of the picture. So on a desktop with Wayland, the game gets one of its own (`Xwayland`) also in full screen, just as large as the picture, and the desktop enlarges all of it. `fit.c` sees to it that it keeps its shape. For a larger window, `frame.c` tells `Xwayland` to have it enlarged, too.
#}
#}
#{native
#{no-controls

**Fading.** While the game fades from one screen to the next, it draws in another way, which Wine doesn't enlarge; that appeared small in the upper left corner. So on a desktop with Wayland, the game gets an X server of its own (`Xwayland`) also in full screen. It is exactly as large as the game's picture, so Wine has nothing to enlarge, and the desktop enlarges all of it. `fit.c` sees to it that the picture keeps its shape.
#}
#}
#{one-thread

**Leaving the game.** Wine draws in a thread of its own and waited for it forever when the game was left, so the game kept running, without a window. With Wine's setting `csmt` turned off, it ends.
#}
#{bars

**The black bars.** White pieces of the game's window can stay beside the picture. `bars.c`, a small program, paints them black a few times while the game starts.
#}
#{window

**The small window.** The game itself only knows full screen. For the window, it gets an X server of its own (`Xwayland`), which is that window: the game fills its screen as always, and that is just the window. `frame.c` gives the window the name and icon of the game, and keeps its size.
#{small-window
The X server is always as large as the picture of the game. For a larger window, `frame.c` tells `Xwayland` to have all of it enlarged.
#}
#{own-full
Full screen works the same way on a desktop with Wayland, because GNOME sometimes misses that this game draws anything, and the picture would stay black.
#}
#}
#{cover

**While it starts,** the game shows a small window and white areas before its picture. `cover.c`, a small program, keeps the screen black until the picture is there.
#{offered

**No black bars in the window.** The game chooses the smallest screen mode that its picture of @PICTUREW@x@PICTUREH@ fits in, and Wine has none of exactly that size. `cover.c` adds one to the X server of the window, so that the picture fills it.
#}
#}
#{left

**A screen of its own.** Wine draws the enlarged picture of this game at the left edge of the screen, but the mouse acts as if it was in the middle. So the script starts the game in an X server of its own (`Xwayland`, in full screen), where it can move the window to the middle. This needs a desktop with Wayland; elsewhere, the game starts without it.
#}
#{drive

**Saving.** The game keeps what it has to remember, also your progress, at the top of the drive it is started from. With Wine, that would be the one with all of your PC, where it must not write, and it would forget everything. So the script makes the folder of the game a drive of its own, `G:`.
#}
#{midi

**The music.** It is MIDI: only notes, no sound. Windows has a synthesizer that plays them, Wine doesn't. So the script starts [FluidSynth](https://www.fluidsynth.org) together with the game. The instruments come from a sound font: with Nix, that is [GeneralUser GS](https://schristiancollins.com/generaluser.php), elsewhere the one of your system, so the music may sound a bit different there.
#}
#{small-window

**A screen of its own.** The game only has a small window of @MODEW@x@MODEH@. So the script starts it in an X server of its own (`Xwayland`), which is just as high and is shown in full screen. This needs a desktop with Wayland; elsewhere, the game opens in its small window.
#}
#{gather

**Small things that move.** The engine of this game copies every place of its picture that has changed to the screen, one by one. With Wine, each of these copies takes as long as a whole picture. With thirty insects on the ground, everything would be in slow motion, except while you walk: then the engine copies the whole picture at once. `draw/start.c` starts the game with `draw/draw.c` loaded into it, which makes one copy out of all those of a picture. This only changes the game in memory.
#}
#{follow

#{dinosaur
**The mouse.** The game holds the mouse in the middle of the screen and moves the dinosaur by as much as the mouse moves away from there. So the dinosaur is never where the mouse is, and with a mouse that only knows places, as in a virtual machine, it doesn't move at all. `mouse/start.c` starts the game with `mouse/mouse.c` loaded into it, which changes that in memory, and lets Escape close the game.
#}
#{menu
**The menu.** The game has a menu above its picture, and together they would be larger than its full screen. `mouse/start.c` starts the game with `mouse/mouse.c` loaded into it, which takes the menu and the frame away from the window. This only changes the game in memory. The keys of the menu still work.
#}
#{no-menu
#{no-dinosaur
**The mouse.** The engine of this game can draw a mouse pointer of its own. Then it holds the real mouse in the middle of the screen and moves the pointer by as much as the mouse moves away from there. With a mouse that only knows places, as in a virtual machine, it doesn't move at all. `mouse/start.c` starts the game with `mouse/mouse.c` loaded into it, which puts the pointer where the mouse is. This only changes the game in memory.
#}
#}
#}
#{fullwin

**Full screen.** The game makes its window as large as the desktop, but GNOME's bar would stay above
it. The script tells the desktop that the window is meant to be full screen.
#}
#{font

@FONTTEXT@
#}
@HOWEXTRA@
Tested in December 2026 with Wine 11.21 on NixOS with GNOME. The other systems are not tested.

## If something doesn't work

@TROUBLE@- **"the game is already open", but it isn't:** something of Wine is still running;
  `WINEPREFIX=~/.local/share/@NAME@/wine wineserver -k` ends it.
- **To see what Wine says:** start it from a terminal with `WINEDEBUG=` in front; the messages are then
  in `wine.log` in the game's folder.

## Licenses

- The script, the Nix files and this text: [MIT](LICENSE).
- The game and its pictures, including the one in `icon.png`: © @OWNER@. This project has nothing to do
  with them. Please don't upload the game here or ask for it in the issues.
#{dxvk
- DXVK: [zlib license](https://github.com/doitsujin/dxvk/blob/master/LICENSE), by its authors.
#}
#{midi
- GeneralUser GS, which only the Nix package uses: © S. Christian Collins, under
  [its own free license](https://github.com/mrbumpy409/GeneralUser-GS/blob/main/documentation/LICENSE.txt).
#}
#{font
- The font in `fonts`: made from Liberation Sans Bold, © Red Hat, under the
  [SIL Open Font License](fonts/LICENSE).
#}

`./make-zip "@ARCHIVE@"` packs this project together with the game into a zip in `dist/`, or in the
folder you name behind it, for your own computers (needs `zip` and @UNPACKER@).
