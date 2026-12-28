#!/bin/bash
# caves.sh: the first level with sound, a save, a new start, the save loaded. Figures in logs/caves-*.txt, pictures in logs/caves-*/.
# The test card is set aside first, never deleted.
source "$(dirname "$0")/env.sh"
[ -d saves-test ] && mv saves-test "logs/saves-before-$(date +%Y%m%d-%H%M%S)"
for m in save load; do
  tools/run/run.sh build-release tools/run/caves.py $m > logs/caves-$m.txt 2>&1; rc=$?
  cp logs/game.log logs/caves-$m-game.log; rm -rf logs/caves-$m; cp -R logs/shots logs/caves-$m
  grep -v '^ *$' logs/caves-$m.txt | grep -v look | head -60
  [ $rc = 0 ] || exit $rc
done
