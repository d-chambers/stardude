#!/bin/bash
# Plays the built game in several test browsers at once. Needs Playwright; PLAYWRIGHT can name a package.json that has it.
cd "$(dirname "$0")"; RUN="${LIMIT:-} node $PWD/run.mjs"; B=$PWD/build/shots; M="8 Space 3 Space 5"
timeout 85 $RUN $B/save $M Enter 4 Space 4 Space 2 ArrowDown ArrowDown Enter 1 Enter 2 Enter 2 t e s t Enter 4 files shot:0 1 reload $M ArrowDown Enter 4 shot:1 Enter 5 shot:2 > build/t-save.txt 2>&1 &
timeout 85 $RUN $B/hyper $M Enter 4 Space 4 hold:ArrowRight:2.4 shot:0 hold:ArrowUp:4 6 shot:1 hold:ArrowUp:2 shot:2 rate > build/t-hyper.txt 2>&1 &
VOICES=1 timeout 85 $RUN $B/voices 4 $M ArrowDown ArrowDown Enter 4 ArrowDown Enter 0.5 Enter 1 shot:0 ArrowUp Enter 3 Enter 4 shot:1 rate 12 shot:2 rate > build/t-voices.txt 2>&1 &
timeout 60 $RUN $B/quit $M ArrowUp shot:0 Enter 2 shot:1 ArrowLeft Enter 5 shot:2 > build/t-quit.txt 2>&1 &
${LIMIT:-} node $PWD/tabs.mjs > build/t-tabs.txt 2>&1 &
wait
echo "== tabs"; cat build/t-tabs.txt
for t in save hyper voices quit; do echo "== $t"; cut -c1-260 build/t-$t.txt; (cd $B/$t && ffmpeg -loglevel error -y -i 0.png -i 1.png -i 2.png -filter_complex "hstack=3,scale=1500:-1" ../$t.png); done
