#!/bin/bash
# kit.sh <kit.zip> <new folder>   the macOS kit as a new player gets it, by clicks in its windows (rule C80, after Crash Bandicoot 2's kit.sh):
#   unzip into an empty folder, open, "Generate & rebuild", "Confirm BIOS and Disc", PLAY; the Caves, a save at the crystal; quit; HD Textures on;
#   open again, PLAY (the launcher makes the pack), New Game, the save loaded, and the pack must replace draws. No file is copied by hand.
# SOAK=20 in the environment: then 20 minutes of play at the console's speed (soak.py, rule C88).
# LEVELS="2 3" in the environment: in place of the save and load, each of these levels is visited with HD on (levels.py), one opening each.
# UPDATE=<older kit.zip>: that kit is installed and played first (setup, a save, its HD pack), then <kit.zip> is unzipped over the same folder: the
#   setup window must name the old version (rule C53), Generate & rebuild must give the new one, the save loads and the HD pack replaces draws.
# The disc is given with --disc at the first opening: the system's file window cannot be scripted. Pictures and logs in logs/kit.
source "$(dirname "$0")/env.sh"; Z="$1"; K="$2"; L="$W/logs/kit"; CUE="$W/$(ls ISO/*.cue | head -1)"; rm -rf "$L"; mkdir -p "$L" logs/shots
[ -e "$K" ] && { echo "$K exists"; exit 2; }
busy() { lsof -nP -iTCP:4476 -sTCP:LISTEN >/dev/null 2>&1; }
R=""; stop() { [ -n "$R" ] && { kill $R 2>/dev/null; pkill -P $R 2>/dev/null; wait $R 2>/dev/null; }; R=""; }; trap stop EXIT
open_kit() {                       # open_kit <name> <seconds to wait for the game> <launcher script> [arguments]: what a double click does
  local name="$1" limit="$2" script="$3" t n=0; shift 3
  while busy && [ $n -lt 60 ]; do sleep 2; n=$((n + 1)); done; busy && { echo "FAILED: port 4476 stays taken"; exit 1; }; t=$(date +%s)
  ( cd "$K" && exec env -i HOME="$HOME" USER="$USER" TERM=xterm TMPDIR="$TMPDIR" PSX_VSYNC=0 LNG_TEST_HIDDEN=1 PSX_HIDDEN_WINDOW=1 PSX_DEBUG_SERVER=1 \
      PSX_X_INPUT_INJECT_FULL=1 SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy LNG_SCRIPT="$script" \
      zsh -lc 'PATH="/opt/homebrew/bin:$HOME/.local/bin:$PATH"; exec ./Tomb_Raider "$@"' kit "$@" ) > "$L/$name.log" 2>&1 & R=$!
  while [ $(( $(date +%s) - t )) -lt "$limit" ]; do
    sleep 2
    busy && { echo "$name: the game runs $(( $(date +%s) - t )) s after opening"; return 0; }
    kill -0 $R 2>/dev/null || break
  done
  echo "FAILED: $name: the game did not start"; grep -v audiodiag "$L/$name.log" | tail -25 | cut -c1-200; exit 1
}
# The first start with a mod switched on prepares it in a window that takes the clicks: PLAY is clicked again and again until the game runs.
# The pack of 34314 pictures takes about 9 minutes on a busy mini: the clicks go on for 13 minutes or more.
play() { local s="wait:120;shot:$L/$1-1.png;click:969,820;wait:600;shot:$L/$1-2.png" i; for i in $(seq 26); do s="$s;wait:1800;click:969,820"; done; echo "$s;wait:100000000"; }
setup="wait:120;shot:$L/open-1.png;click:374,783;wait:600;shot:$L/open-2.png;click:483,759;wait:600;shot:$L/open-3.png;click:969,820;wait:600;shot:$L/open-4.png;wait:100000000"
route() { "$PY" tools/run/caves.py "$1" > "$L/route-$1.txt" 2>&1; local rc=$?; mkdir -p "$L/$1"; cp -R logs/shots/. "$L/$1/"; rm -f logs/shots/*
  grep -E "ROUTE|FAILED|saved|loaded|over |unknown|interpreter|sound:|guns" "$L/route-$1.txt" | cut -c1-220; [ $rc = 0 ] || exit $rc; }
debug_port() {                     # the setup starts the game again without our arguments: the copy's game.toml names the scripts' port
"$PY" - "$K/game.toml" <<'PY' || exit 1
import re, sys
p = sys.argv[1]; s = open(p).read()
if not re.search(r'(?m)^debug_port\s*=', s):
    s, n = re.subn(r'(?m)^\[runtime\][ \t]*$', '[runtime]\ndebug_port = 4476', s, count=1)
    if not n: sys.exit('no [runtime] in ' + p)
    open(p, 'w').write(s)
PY
}
T=$(date +%s); mkdir -p "$K" && unzip -q "${UPDATE:-$Z}" -d "$K" || exit 1
debug_port
export CARD="$K/saves/card1.mcd:$K/build-release/saves/card1.mcd"
open_kit open 2400 "$setup" --disc "$CUE"
echo "set up and started $(( $(date +%s) - T )) s after unzip"
[ -n "$LEVELS" ] || route save
stop; sleep 3
M="$K/build-release/mods"; [ -d "$M" ] || { echo "FAILED: no $M"; exit 1; }
printf 'format_version = 2\n\n[[package]]\nid = "tr1.hd-textures"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "tr1.hd-textures"\nid = "hd-textures"\nenabled = true\n' > "$M/state.toml"
if [ -n "$LEVELS" ]; then
  cp tools/assets/*.py "$K/tools/assets/"    # the pack is made with the project's reader, newer than the kit's
  bad=""
  for n in $LEVELS; do
    for c in "$K"/build-release/mods/texture-packs/*/; do       # dumps of 16-bit textures too, once the pack is there (made by the first opening)
      [ -d "$c" ] && ! grep -qs DumpC16Textures "${c}config.yaml" && echo 'DumpC16Textures: true' >> "${c}config.yaml"; done
    open_kit "level-$n" 1500 "$(play "level-$n")"; rm -f logs/shots/*
    "$PY" tools/run/levels.py "$n" > "$L/level-$n.txt" 2>&1 || bad="$bad $n"
    mkdir -p "$L/level-$n"; cp -R logs/shots/. "$L/level-$n/"; rm -f logs/shots/*
    grep -E "dump |L[0-9][0-9] |ROUTE|FAILED|unknown|interpreter|sound:" "$L/level-$n.txt" | cut -c1-220; stop; sleep 3
    for d in "$K"/build-release/mods/texture-packs/*/dumps; do [ -d "$d" ] && mkdir -p "$L/level-$n/dumps" && mv "$d"/* "$L/level-$n/dumps/" 2>/dev/null; done
  done
  ls "$K"/build-release/mods/texture-packs/SLUS-00152-dualpass/replacements > "$L/pack-names.txt" 2>/dev/null
  find "$K" -name status.txt -path '*dualpass*' -exec cat {} \;
  [ -z "$bad" ] || { echo "FAILED levels:$bad"; exit 1; }
  echo "LEVELS OK"; exit 0
fi
hd() { "$PY" -c 'import sys; sys.path.insert(0, "tools/run"); from dbg import call; h = call("hd_textures"); print("HD:", {k: h.get(k) for k in ("replacement_count", "draw_queries", "applied_draws")}); sys.exit(0 if h.get("applied_draws") else "FAILED: the HD pack replaced nothing")'; }
if [ -n "$UPDATE" ]; then
  open_kit old-hd 1500 "$(play old-hd)"; route load; echo -n "before the update, same route: "; hd || exit 1; stop; sleep 3
  old=$(cat "$K/build-release/psx_game_version.txt"); unzip -oq "$Z" -d "$K" || exit 1; debug_port
  echo "unzipped $(cat "$K/VERSION") over the built $old"
  # the built game prepares the newer HD pack after its restart and then waits for PLAY: more clicks (the launcher reads 64 commands)
  u="$(echo "$setup" | sed "s/open-/update-/g; s/;wait:100000000$//")"; for i in $(seq 26); do u="$u;wait:1800;click:969,820"; done
  open_kit update 1800 "$u;wait:100000000"
  grep -m1 "codegen_setup: " "$L/update.log" || { echo "FAILED: the setup did not ask for the update"; exit 1; }
  new=$(cat "$K/build-release/psx_game_version.txt"); echo "the game running is $new"; [ "$new" = "$(cat "$K/VERSION")" ] || exit 1
  stop; sleep 3
fi
open_kit again 1500 "$(play again)"                # no --disc: the choice must have been kept
route load
hd || exit 1
if [ -n "$SOAK" ]; then "$PY" tools/run/soak.py "$SOAK" > "$L/soak.txt" 2>&1; rc=$?; mkdir -p "$L/soak"; cp logs/shots/*minute* "$L/soak/" 2>/dev/null
  grep -E "minute|soak:|counted|state (save|load)|after a state|audible|unknown|interpreter|sound:|ROUTE|FAIL" "$L/soak.txt" | cut -c1-220; [ $rc = 0 ] || exit $rc; fi
stop; find "$K" -name status.txt -path '*dualpass*' -exec cat {} \;
echo "KIT OK"
