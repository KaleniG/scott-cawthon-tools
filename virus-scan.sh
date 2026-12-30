#!/usr/bin/env bash
# Scans the game files once each. Results are kept by SHA-256 in virus-scan.tsv, next to this
# script, so files that were scanned before are skipped, also after an interruption.
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; out="$here/virus-scan.tsv"; w="$HOME/.cache/scott"
[ -f "$out" ] || printf 'sha256\tresult\tdate\tfile\n' > "$out"
sums="$w/scan-sums.txt"; list="$w/scan-list.txt"; log="$w/scan.log"
find "$w/src" "/mnt/shared/Scott Cowthon" -type f -regextype posix-extended -iregex '.*\.(exe|apk|dll|ipa|xap|dat)$' -print0 | sort -z | xargs -0 sha256sum > "$sums"
# one file for each content that has no result yet
awk -F'\t' 'NR==FNR{seen[$1]=1;next} {h=substr($0,1,64); if(!(h in seen)){seen[h]=1; print substr($0,67)}}' "$out" "$sums" > "$list"
echo "to scan: $(wc -l < "$list")"
[ -s "$list" ] || exit 0
: > "$log"
db="$(cat "$w/clamdb/"*.cvd "$w/clamdb/"*.cld 2>/dev/null | sha256sum | cut -c1-8)"
nice "$w/clamav/bin/clamscan" -d "$w/clamdb" --max-filesize=2000M --max-scansize=2000M --no-summary --stdout -f "$list" 2>&1 |
while IFS= read -r line; do
  echo "$line" >> "$log"
  file="${line%: *}"; result="${line##*: }"
  h="$(awk -v f="$file" 'substr($0,67)==f{print substr($0,1,64);exit}' "$sums")"
  # errors are not results: those files are tried again the next time
  case "$result" in OK|*FOUND) [ -n "$h" ] && printf '%s\t%s\t%s\t%s\n' "$h" "$result" "$(date +%F) db:$db" "$file" >> "$out" ;; *) echo "no result: $line" ;; esac
done
echo "finished: $(grep -c $'\tOK\t' "$out") clean, $(grep -c 'FOUND' "$out") found"; grep FOUND "$out"
