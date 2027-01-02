# crops.sh : icons cut from the games' own pictures (test screenshots in ~/.cache/scott/shots)
cd ~/.cache/scott/shots; export PATH=~/.cache/scott/tools/bin:$PATH; O=~/Projects/scott-cawthon-tools/icons
k() { [ -f "$2" ] || { echo "no $2"; return; }; magick "$2" -crop $3 +repage ${4:--filter Lanczos} -resize 256x256! -strip $O/$1.png; }
P="-filter point"
magick bogart-1.png -gravity center -crop 320x240+0+0 +repage nt_b1.png
k bogart W-bogart-1.png 384x384+212+18; k bogart-2 nt_bogart2.png 216x216+66+0 "$P"; k chups-quest nt_chup.png 150x150+28+85
k doomsday-picnic nt_dooms.png 150x150+245+330 "$P"; k flanville-2 nt_fv2.png 240x240+200+165
magick flanville-1.png -gravity center -crop 800x600+0+0 +repage nt_fv1a.png
magick nt_fv1a.png -crop 590x590+95+10 +repage \( nt_fv1.png -crop 590x225+95+115 +repage \) -geometry +0+105 -composite nt_fv1b.png; k flanville nt_fv1b.png 590x590+0+0
k the-desolate-hope nt_hope.png 520x520+560+120; k iffermoon nt_iff.png 400x400+260+170; k powermon nt_pm.png 120x120+455+330 "$P"
k junkyard-apocalypse nt_junk.png 330x330+161+95; k legacy-of-flan-3 nt_lof3.png 150x150+490+330; k legacy-of-flan-4-flan-rising nt_lof4.png 480x480+80+0
magick -size 190x190 xc:black \( nt_met2.png -crop 184x84+66+32 +repage \) -gravity center -composite nt_met3.png; k metroid-ripped-worlds nt_met3.png 190x190+0+0
k moon nt_moon.png 330x330+130+40; k moon-minions nt_mm.png 182x182+385+228; k the-desolate-room nt_room.png 220x220+108+250; k sigfreid-the-dark-elf nt_sig.png 150x150+310+5
k legacy-of-flan-2 nt_arena.png 140x140+405+420; k legacy-of-flan-arena nt_arena.png 170x170+935+660; k doofas doofas-2.png 400x400+640+110
k phantom-core W-phantom-core-1.png 190x190+437+242
# from full-size pictures of the installed games
k elemage F-elemage.png 640x640+270+20 "-brightness-contrast 15x25"; k stellar-gun F-stellar-gun.png 800x800+400+140; k war F-war.png 800x800+560+160; k legend-of-white-whale F-whale.png 340x340+842+400
k legacy-of-flan F-lof1.png 184x184+963+352; k the-fifth-paradox F-paradox.png 330x330+260+555; k the-pilgrims-progress F-pp.png 260x260+540+540; k the-pilgrims-progress-demo F-pp.png 260x260+540+540
# demos and editions have the same picture as the full game: tell them apart with a band
F=$(ls /nix/store/*liberation-fonts-2.1.5/share/fonts/truetype/LiberationSans-Bold.ttf | head -1)
# for pictures with a number at the bottom right: moved up, so that it stays above the band
raised() { magick "$2" -resize 256x256! -crop 256x204+0+52 +repage r.png; magick -size 256x256 xc:black r.png -composite r.png; band "$1" r.png "$3" "$4"; }
band() { magick "$2" -resize 256x256! -fill "$4" -draw 'rectangle 0,204 255,255' -font "$F" -pointsize ${5:-38} -fill white -gravity south -annotate +0+5 "$3" -strip $O/$1.png; }
own() { ls ~/.cache/scott/icons/$1/i/*256x256x32.png ~/.cache/scott/icons/$1/*256x256x32.png 2>/dev/null | head -1; }
band five-nights-at-freddys-demo "$(own five-nights-at-freddys-demo)" DEMO '#8c1f12'
raised five-nights-at-freddys-2-demo "$(own five-nights-at-freddys-2-demo)" DEMO '#8c1f12'
magick ~/.cache/scott/apkicons/"Five Nights at Freddy's 3 Demo.png" -resize 256x256 t3.png; raised five-nights-at-freddys-3-demo t3.png DEMO '#5a6b14'
raised five-nights-at-freddys-3-troll-game "$(own five-nights-at-freddys-3-troll-game)" TROLL '#5a6b14'
band five-nights-at-freddys-4-demo "$(own five-nights-at-freddys-4-demo)" DEMO '#8c1f12'
band five-nights-at-freddys-4-halloween-edition "$(own five-nights-at-freddys-4-halloween-edition)" HALLOWEEN '#c8641a' 34
band five-nights-at-freddys-sister-location-mature-audiences "$(own five-nights-at-freddys-sister-location-mature-audiences)" MATURE '#4a2a9c'
band fnaf-world-demo "$(own fnaf-world-demo)" DEMO '#8c1f12'
band fnaf-world-halloween-edition "$(own fnaf-world-halloween-edition)" HALLOWEEN '#c8641a' 34
band ultimate-custom-night-demo "$(own ultimate-custom-night-demo)" DEMO '#3a3a3a'
[ -f F-pp.png ] && magick $O/the-pilgrims-progress.png t4.png && band the-pilgrims-progress-demo t4.png DEMO '#6b3a1a'
cp ~/Projects/scott-cawthon-tools/icons/parts/slumberfish-ball.png t5.png; magick -size 256x256 gradient:'#2a1a5e-#0c0a24' \( t5.png -resize 200x200 \) -gravity center -composite $O/slumberfish.png
magick -size 256x256 gradient:'#2a1a5e-#0c0a24' \( t5.png -resize 200x200 \) -gravity north -geometry +0+4 -composite t6.png; band slumberfish-free t6.png FREE '#3a2a8c'
