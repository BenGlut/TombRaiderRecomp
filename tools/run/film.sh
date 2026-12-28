#!/bin/bash
# film.sh [take]: the measure program, the HD pack of build-release (tools/run/hd.sh) copied to it, the film at 4x, then the level's end.
# The frames stay where they are (logs/film/<take>/frames); logs/film/look holds one picture in 30, take.txt and inputs.txt.
source "$(dirname "$0")/env.sh"; T="${1:-take1}"; P=mods/texture-packs/SLUS-00152-dualpass
[ -f build-release/$P/made.txt ] || { echo "no pack: run tools/run/hd.sh first"; exit 1; }
tools/run/build.sh measure > logs/build-measure-run.txt 2>&1 || { tail -30 logs/build-measure-run.txt; exit 1; }
mkdir -p build-measure/mods/texture-packs; rm -rf build-measure/$P; cp -R build-release/$P build-measure/$P
printf 'format_version = 2\n\n[[package]]\nid = "tr1.hd-textures"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "tr1.hd-textures"\nid = "hd-textures"\nenabled = true\n' > build-measure/mods/state.toml
rm -rf logs/film; mkdir -p logs/film/look logs/film/end
IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-measure tools/run/film.py "logs/film/$T" > logs/film/film.txt 2>&1; rc=$?
grep -E "path |scene found|found|FILM|FAIL|caves reached" logs/film/film.txt | cut -c1-200
for f in $(ls "logs/film/$T/frames" 2>/dev/null | awk 'NR % 30 == 1'); do cp "logs/film/$T/frames/$f" logs/film/look/; done
cp "logs/film/$T/take.txt" "logs/film/$T/inputs.txt" logs/film/look/ 2>/dev/null
re=0; [ -n "$NOEND" ] && exit $rc
tools/run/run.sh build-release tools/run/end.py > logs/film/end.txt 2>&1; re=$?
cp logs/shots/*.png logs/film/end/ 2>/dev/null; grep -E "ROUTE|FAIL|unknown|interpreter|sound" logs/film/end.txt | cut -c1-200
exit $((rc + re))
