#!/bin/bash
# hd_scenes.sh: hd_scenes.py with the HD mod on (the pack of hd.sh must be in the build folder).
source "$(dirname "$0")/env.sh"
[ -f build-release/mods/texture-packs/SLUS-00152-dualpass/made.txt ] || { echo "no HD pack: run tools/run/hd.sh first"; exit 1; }
printf 'format_version = 2\n\n[[package]]\nid = "tr1.hd-textures"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "tr1.hd-textures"\nid = "hd-textures"\nenabled = true\n' > build-release/mods/state.toml
tools/run/run.sh build-release tools/run/hd_scenes.py; rc=$?
rm -f build-release/mods/state.toml; rm -rf build-release/mods/texture-packs/SLUS-00152-dualpass/dumps
rm -rf logs/hd-scenes; cp -R logs/shots logs/hd-scenes; cp logs/hd-scenes.json logs/hd-scenes/ 2>/dev/null
exit $rc
