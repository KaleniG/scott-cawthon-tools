#!/usr/bin/env bash
# Shares Wine's own files between the folders of these games (hard links): saves about 270 MB each
cd ~/Games; dirs=()
while read -r f; do [ -d "$f/wine/drive_c/windows" ] && dirs+=("$f/wine/drive_c/windows"); done < <(python3 -c "
import sys,os; sys.path.insert(0,os.path.expanduser('~/Projects/scott-cawthon-tools')); import games_wine; print(*[g['folder'] for g in games_wine.GAMES],sep='\n')")
[ ${#dirs[@]} -gt 1 ] && hardlink -t -o -p -q -i '\.(dll|exe|drv|sys|ocx|cpl|msstyles|tlb|nls|acm|ax|com|fon|ttf|vxd|ds|efi)$' "${dirs[@]}"
