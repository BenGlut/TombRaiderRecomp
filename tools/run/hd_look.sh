#!/bin/bash
# hd_look.sh: pictures of the Caves at 4x with the HD pack of the build folder and without it (tools/run/hd.sh makes the pack).
source "$(dirname "$0")/env.sh"
[ -f build-release/mods/texture-packs/SLUS-00152-dualpass/made.txt ] || { echo "no pack: run tools/run/hd.sh first"; exit 1; }
rm -rf logs/hd-look; mkdir -p logs/hd-look; rc=0
for k in hd native; do
  rm -f build-release/mods/state.toml
  [ $k = hd ] && printf 'format_version = 2\n\n[[package]]\nid = "tr1.hd-textures"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "tr1.hd-textures"\nid = "hd-textures"\nenabled = true\n' > build-release/mods/state.toml
  IR=4x tools/run/run.sh build-release tools/run/hd_shots.py $k || rc=1
  cp logs/shots/*-$k.png logs/hd-look/
done
rm -f build-release/mods/state.toml
exit $rc
