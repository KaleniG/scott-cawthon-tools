#!/usr/bin/env bash
# zips.sh [NAME ...]: packs the projects with their games into /mnt/shared
cd ~/Projects/scott-cawthon-tools; export PATH=~/.cache/scott/tools/bin:~/.cache/scott/lar/bin:$PATH; S="/mnt/shared/Scott Cowthon"
while IFS=$'\t' read -r n a b <&3; do
  [ $# -gt 0 ] && [[ " $* " != *" $n "* ]] && continue
  if [ -n "$b" ]; then (cd ~/Projects/"$n" && ./make-zip "$HOME/.cache/scott/ios/apk/$a" "$S/$b" /mnt/shared)
  elif [[ "$a" == /* ]]; then (cd ~/Projects/"$n" && ./make-zip "$a" /mnt/shared)
  else (cd ~/Projects/"$n" && ./make-zip "$S/$a" /mnt/shared); fi || echo "FAILED $n"
done 3< <(python3 - <<'P'
import importlib.util as u, sys; sys.path.insert(0,'.')
import games_wine
s=u.spec_from_file_location("a","gen-android.py"); m=u.module_from_spec(s); s.loader.exec_module(m)
import os
# With the server program of another game: the folder that has both
for g in games_wine.GAMES: print(g["name"],os.path.expanduser("~/.cache/scott/src/")+g["dir"] if "oldname" in g else g["archive"],"",sep="\t")
for g in m.GAMES: print(g["name"],g["apk"],g["ipa"] or "",sep="\t")
P
)
echo FINISHED
