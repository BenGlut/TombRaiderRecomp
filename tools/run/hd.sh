#!/bin/bash
# hd.sh: make the HD pack (both passes) in the build folder, switch the mod on, play to the Caves and count the draws replaced.
source "$(dirname "$0")/env.sh"
P=build-release/mods/texture-packs/SLUS-00152-dualpass
A="$HOME/RecompWorker/_shared/realesrgan-ncnn-vulkan-20220424"; [ -d "$A" ] || A="$HOME/.cache/tr1-hd"
[ -f "$P/made.txt" ] && [ -z "$FRESH" ] || "$PY" tools/assets/tr1_hdpack.py ISO/*.cue --out "$P" --ai "$A" > logs/hdpack.txt 2>&1 || { tail -20 logs/hdpack.txt; exit 1; }
tail -6 logs/hdpack.txt; du -sh "$P"; ls "$P/replacements" | wc -l
rm -rf "$P/dumps"
printf 'format_version = 2\n\n[[package]]\nid = "tr1.hd-textures"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "tr1.hd-textures"\nid = "hd-textures"\nenabled = true\n' > build-release/mods/state.toml
tools/run/run.sh build-release tools/run/hd_count.py; rc=$?
rm -f build-release/mods/state.toml
ls "$P/dumps" 2>/dev/null > logs/hd-dumps.txt; ls "$P/replacements" > logs/hd-names.txt; rm -rf "$P/dumps"        # the dumps are game art
rm -rf logs/hd-shots; cp -R logs/shots logs/hd-shots; cp logs/game.log logs/game-hd.log
exit $rc
