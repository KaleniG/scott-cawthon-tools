# Tools for Scott Cawthon's games

These wrote the projects of all of Scott Cawthon's games in `~/Projects` in one go, in December 2026.
They are only for making and changing many of them at once; each project works without them.

- `gen-wine.py`: the Windows games, from the templates in `wine/` and the list `games_wine_list.py`
- `gen-android.py`: the Android and iPhone games, from `android/` and `games_android.py`
- `gen-nixos.py`: their list, icons and flake inputs for `/etc/nixos`
- `crops.sh`, `icons-wine.sh`: the icons in `icons/`, from the games and from screenshots
- `ipa2apk.py`: makes an Android app out of an iPhone game; also in the projects that need it
- `symbol-font.py`: the font for Phantom Core
- `dedupe.sh`: shares Wine's own files between the games' folders with hard links, which saves about
  270 MB for each game
- `virus-scan.sh`, `virus-scan.tsv`: the scan of all game files, by checksum; files that were scanned
  before are skipped

After a change to a template: run the generator (all games, or the names behind it), look at
`git diff` in the projects, and commit there.
