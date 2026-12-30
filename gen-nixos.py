#!/usr/bin/env python3
# Writes /etc/nixos/home/kalenig/scott-cawthon/games.nix, the icons, and prints the flake inputs.
import os, sys, subprocess, json
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import games_wine
from games_android import games, iphone
A = lambda apk, name, title, year, folder, *a, **k: dict(name=name, title=title, year=year, folder=folder)
ALL = sorted([dict(name=g["name"], title=g["title"], year=g["year"], folder=g["folder"]) for g in games_wine.GAMES] + games(A, "") + iphone(A, ""), key=lambda g: g["name"])
STEAM = {"the-desolate-hope", "five-nights-at-freddys-pizzeria-simulator", "ultimate-custom-night"}
if __name__ == "__main__":
    out = "/etc/nixos/home/kalenig/scott-cawthon"; os.makedirs(out, exist_ok=True)
    lines = []
    for g in ALL:
        c = subprocess.run(["magick", f"{here}/icons/{g['name']}.png", "-background", "black", "-flatten", "-resize", "1x1!", "-modulate", "60", "-format", "%[hex:u.p{0,0}]", "info:"], capture_output=True, text=True).stdout[:6].lower()
        off = " enable = false;" if g["name"] in STEAM else ""
        lines.append(f'  "{g["name"]}" = {{ folder = "{g["folder"]}"; tile = "#{c}";{off} }};  # {g["title"]} ({g["year"]})')
        subprocess.run(["cp", f"{here}/icons/{g['name']}.png", f"/etc/nixos/assets/app-icons/{g['name']}.png"], check=True)
    open(out + "/games.nix", "w").write("# Scott Cawthon's games. The names are those of the flake inputs, the programs and the icons.\n# folder: in ~/Games; tile: the color behind the icon; enable = false: Steam has the same game, and\n# two entries with one name would be in the app menu.\n{\n" + "\n".join(lines) + "\n}\n")
    for g in ALL: print(f'    {g["name"]} = {{ url = "git+file:///home/kalenig/Projects/{g["name"]}"; inputs.nixpkgs.follows = "nixpkgs"; }};')
