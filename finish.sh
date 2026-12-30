#!/usr/bin/env bash
# finish.sh [NAME ...]: generates, checks, builds and commits the projects. Log on the screen.
cd ~/Projects/scott-cawthon-tools; export PATH=~/.cache/scott/tools/bin:$PATH
all="$(python3 -c 'import importlib.util as u; s=u.spec_from_file_location("g","gen-nixos.py"); m=u.module_from_spec(s); s.loader.exec_module(m); print(*[g["name"]+"|"+g["title"] for g in m.ALL],sep="\n")')"
wine=" $(python3 -c 'import games_wine; print(*[g["name"] for g in games_wine.GAMES])') "
while IFS='|' read -r n t <&3; do
  [ $# -gt 0 ] && [[ " $* " != *" $n "* ]] && continue
  if [[ $wine = *" $n "* ]]; then python3 gen-wine.py "$n" >/dev/null || { echo "GENERATE $n"; continue; }; else python3 gen-android.py "$n" >/dev/null || { echo "GENERATE $n"; continue; }; fi
  cd ~/Projects/"$n" || continue
  [ -d .git ] || git init -q -b main
  shellcheck "$n" make-zip || echo "SHELLCHECK $n"
  grep -nE '@[A-Z]{3,}@|^#[{}]' "$n" package.nix flake.nix nix/module.nix make-zip README.md && echo "LEFTOVER $n"
  git add -A
  nix flake check --no-warn-dirty 2>&1 | grep -E '^error' && { echo "CHECK $n"; cd - >/dev/null; continue; }
  if ! git diff --cached --quiet; then
    amend=
    # Nothing is on GitHub yet: keep a single first commit
    if [ -z "${MESSAGE:-}" ] && [ "$(git rev-list --count HEAD 2>/dev/null)" = 1 ] && ! git remote | grep -q .; then amend=--amend; m="Setup and launcher for $t"
    elif git rev-parse -q --verify HEAD >/dev/null; then m="${MESSAGE:-Update from the common templates}"; else m="Setup and launcher for $t"; fi
    git commit -q $amend -m "$m" -m "Co-Authored-By: Claude Code <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01RW1ihUwx3zi7iQryR5zrkn" && echo "committed $n"
  fi
  cd ~/Projects/scott-cawthon-tools
done 3<<< "$all"
echo FINISHED
