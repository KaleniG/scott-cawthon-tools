import re,os
R=lambda p:open(p).read()
def W(p,s): open(p,'w').write(s)
def sub(s,a,b,n=1):
    assert a in s, a[:60]; return s.replace(a,b) if n==0 else s.replace(a,b,n)
s=R('block-tank-wars')
s=sub(s,'# Plays "Block Tank Wars", an Android game, on a PC:','# Plays "@TITLE@" (@YEAR@), an Android game by Scott Cawthon, on a PC:')
s=sub(s,'KaleniG/block-tank-wars','KaleniG/@NAME@')
s=sub(s,'apk_name="block-tank-wars-3-5.apk"\napk_sha256="7412f64b0500de33a3dcc5025d58e64696f97a8ca1816b28c8a03798727daa42"','apk_name=@QAPK@\napk_sha256="@APKSHA@"\ntitle=@QTITLE@\n# What the game is called inside Android\npackage="@PACKAGE@"')
s=sub(s,'size="${BLOCKTANKWARS_SIZE:-1280x720}"','size="${BLOCKTANKWARS_SIZE:-@SIZE@}"')
s=sub(s,"""# Like a phone. More would be too much work for the processor, which draws everything here;
# a wider picture doesn't have enough room for the game's menus.""","# Like a phone. More would be too much work for the processor, which draws everything here.")
s=sub(s,'BLOCKTANKWARS_QUICKSTART:-1','BLOCKTANKWARS_QUICKSTART:-0')
s=sub(s,'960x540','@WINDOW@',0)
# the menu can't be recognized for every game: wait for the picture of the running game to appear
i=s.index("# The green button in the game's menu"); j=s.index('prepare() {\n')
s=s[:i]+'''# Whether the game itself is on the screen: run.sh says so on the serial line
menu_is_open() { grep -aq "game is open" game.log 2>/dev/null; }

'''+s[j:]
s=sub(s,'rm -f ready ready.used ready.for ready.new screen.ppm','rm -f ready ready.used ready.for ready.new game.log')
s=sub(s,'-serial null -display none \\\n    -global','-serial file:game.log -display none \\\n    -global')
s=sub(s,'rm -f ready.new screen.ppm','rm -f ready.new game.log')
s=sub(s,'''    tell "screendump screen.ppm" || exit 1
    sleep 0.5
    if menu_is_open screen.ppm "${size%x*}" "${size#*x}"; then sleep 1.5; break; fi''','''    kill -0 "$pid" 2>/dev/null || exit 1
    sleep 0.5
    if menu_is_open; then break; fi''')
s=sub(s,'''  # Sometimes Android takes forever. If the menu still isn't there the second time, the
  # game probably shows something else first; that is fine as well.''','''  # Sometimes Android takes forever; then try it once more''')
s=sub(s,'if [ "$i" = 120 ] && [ "$1" = first ]; then exit 3; fi','if [ "$i" = 120 ]; then [ "$1" = first ] && exit 3; exit 1; fi')
s=sub(s,'BTW=$mode"','BTW=$mode BTWGAME=$package"')
s=sub(s,'--app-name="Block Tank Wars" --icon=block-tank-wars --hint=byte:transient:1 "Block Tank Wars"','--app-name="$title" --icon="@NAME@" --hint=byte:transient:1 "$title"')
s=sub(s,'--app-name="Block Tank Wars" --icon=block-tank-wars "Block Tank Wars"','--app-name="$title" --icon="@NAME@" "$title"')
s=sub(s,'-name "Block Tank Wars"','-name "$title"')
s=sub(s,'--title="Block Tank Wars"','--title="$title"')
s=sub(s,'Name=Block Tank Wars\nComment=Tank battles in a world of blocks','Name=$title\nComment=@COMMENT@')
s=sub(s,'export BTW_WINDOW=','export BTW_TITLE="$title" BTW_WINDOW=')
s=s.replace('BLOCKTANKWARS','@VAR@').replace('block-tank-wars-3-5.apk','@APK@').replace('block-tank-wars','@NAME@')
assert 'lock Tank' not in s, re.findall('.*lock Tank.*',s)
W('launcher',s); os.remove('block-tank-wars')
s=R('android/window.c'); s=sub(s,'object == window ? "Block Tank Wars" : title','object == window && getenv("BTW_TITLE") ? getenv("BTW_TITLE") : title'); W('android/window.c',s)
s=R('android/run.sh'); s=sub(s,'game=com.CubeTanks.CubeTanks','game=$(sed "s/.*BTWGAME=\\([^ ]*\\).*/\\1/" /proc/cmdline)')
s=sub(s,'''  /btw/controls ${size%x*} ${size#*x} &
  controls=$!
  am start -n $game/com.unity3d.player.UnityPlayerNativeActivity
  sleep 5''','''  /btw/controls ${size%x*} ${size#*x} &
  controls=$!
  am start -n $game/.Main
  sleep 5
  echo "game is open" > /dev/ttyS1''')
W('android/run.sh',s)
s=R('package.nix'); s=sub(s,'desktopName = "Block Tank Wars";\n      comment = "Tank battles in a world of blocks";','desktopName = @NIXTITLE@;\n      comment = @NIXCOMMENT@;')
s=sub(s,'Plays the Android game Block Tank Wars on a PC','Plays the Android game @METATITLE@ on a PC').replace('BLOCKTANKWARS','@VAR@').replace('BlockTankWars','@FOLDER@').replace('block-tank-wars','@NAME@')
assert 'lock Tank' not in s; W('package.nix',s)
s=R('flake.nix').replace('Block Tank Wars, an Android game,','@METATITLE@, an Android game,').replace('block-tank-wars','@NAME@'); W('flake.nix',s)
s=R('module.nix'); print(s)
s=R('make-zip'); print(re.findall('.*lock.*',s))
