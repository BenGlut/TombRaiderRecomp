#!/bin/bash
# take.sh kit <kit.zip> <new kit folder>  |  take.sh film <kit folder>: the site's film take (rule C24), two jobs (each under 45 minutes).
# kit: the kit set up as a player does it (kit.sh: save, HD pack), then the same sources built again with the debug tools (the sound dump needs them).
# film: take.py on that program, the pictures in hero/take-<version>/; only the log comes back.
source "$(dirname "$0")/env.sh"; MODE="$1"
if [ "$MODE" = kit ]; then
  tools/run/kit.sh "$2" "$3" || exit 1
  cd "$3" && "$PY" psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-measure --exe-basename Tomb_Raider --no-pgo \
    --no-toolchain-download "--cmake-extra=-DPython3_EXECUTABLE=$PY" --cmake-extra=-DPSX_DEBUG_TOOLS=ON > build-measure.log 2>&1 || { tail -30 build-measure.log; exit 1; }
  [ -x build-measure/Tomb_Raider ] && cp build-measure/Tomb_Raider build-release/Tomb_Raider && echo "TAKE KIT OK"; exit
fi
K="$2"; T="$W/hero/take-$(cat VERSION)"; rm -rf "$T"; mkdir -p "$T"/{hd,original,stills}
IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh "$K/build-release" tools/run/take.py "$T" > "$T/take.log" 2>&1; rc=$?
grep -E "TAKE|FAIL|picture|sound|still|same|unknown|state|level" "$T/take.log" | grep -v "loaded cd" | cut -c1-220
[ -n "$RUN_OUT" ] && cp "$T/take.log" "$T"/*.txt "$RUN_OUT/" 2>/dev/null; du -sh "$T"; exit $rc
