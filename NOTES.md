# Tomb Raider (USA (NTSC)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 57 tracks, 56 of them CD audio.
- Track 1: 343,417,872 bytes, MD5 786a284ef28e71336debce138e5376ae, SHA-1 204a8f248ef4b8a8ab0571b49427269938fd6a5f, CRC-32 93f4f732.
- Serial SLUS-00152, volume TOMBRAIDER. Program SLUS_001.52: load 0x80010000, entry 0x80013D6C, size 0x5800.

## Disc: first look (2026-12-28, `tools/study/ls_disc.py` and `scan_code.py`, nothing run yet)

| program | loads at | size | what |
|---|---|---|---|
| SLUS_001.52 (= PSX.EXE, same bytes) | 0x80010000, entry 0x80013D6C | 0x5800 | the boot loader; no file name in it |
| MAIN.EXE | 0x80018000, entry 0x8001FE04, BSS 0x8004EF68 + 0x6800 | 0x37000 | names MENU.FF, CONTENTS.DAT, MOVIES/INTRO.STR and `cdrom:\TOMBRAID.EXE;1` |
| TOMBRAID.EXE | 0x80010000, entry 0x800603DC | 0x7A000 | the game: DELDATA pictures, FMV list, memory card texts |

- **Code files:** those four only (42 data files read, no code found in them; compressed code would not be seen). No overlay file: TOMBRAID.EXE replaces the loader.
- **Levels:** `PSXDATA/*.PSX` (21 files, 29 MB: GYM, TITLE, CUT1-4, LEVEL1 to LEVEL10C), data. `DEMODATA/*.DEM`: two recorded demos (levels 2 and 3A).
- **Films:** `FMV/*.FMV` (10, 225 MB of XA sectors), `MOVIES/*.STR` (4).
- **Music:** CD audio tracks 2 to 57, 30 min in all; 33 shorter than 15 s (jingles), 10 longer than a minute. Track 2 is 197 s. How the game picks them: not read.
- **Saves:** memory card file `bu00:BASLUS-00152TOMBRAID`. From knowledge of the game, not checked here: the PlayStation version saves only at save crystals, so
  mission 1's save needs a route to the first crystal of the first level (or to the end of a level).

## Code

- `aot/overlays.json`: MAIN.EXE and TOMBRAID.EXE compiled ahead (method `psx_exe`, PSX.EXE excluded as a copy).
- `[runtime] overlay_region_floor = "0x10000"` in `game.toml`, since TOMBRAID.EXE loads below the loader's end (0x80015800).
- Frame step, pads, video standard at run time: not studied.

## First run (2026-12-28, SKYNET, `tools/run/first_run.py`, hidden window, OpenBIOS)

- Generate, build and start work with MAIN.EXE and TOMBRAID.EXE compiled ahead (4 code extents). Seen: Eidos logo, the title with Lara, the main menu ring and its passport on "Start Game".
- 185 s, 60.2 VBlanks a second (debug run, not a speed measure); 0 unknown dispatches; interpreter 3.9 M instructions in 8,024 blocks, against 4.9 M static hits.
- Not seen yet: a level, sound, music, saves. `present_shot` wrote no file for 16 of 39 pictures, so a route uses `screenshot_file`.

## Black screen after Start Game: psxrecomp's GetlocP (2026-12-28)

- TOMBRAID.EXE's music code (state at `gp+10372`, around 0x800593B4-0x80059640): SeekP to the track, then GetlocP until it answers that track with index 0
  ten times, and only then Play. psxrecomp answered track 1, index 1 whenever the drive was stopped: the game waited for ever (`tools/run/diag.py`).
- Fix: commit 1d396b68 on branch `fix/getlocp-track-index` of the `psxrecomp` submodule, with `test_cdrom_getlocp_track` (fails without it). Local only; the pin
  in `framework_pins.txt` does not have it yet, so a kit would still hang.
- Proven the same day (SKYNET, `tools/run/level1.py`, debug run): film, loading screen, then Caves with Lara; CD state 0x82 (playing) over at least samples 31-49;
  audio taps `cd_in` 3,633,053 audible frames of 7,113,620, `spu_out` 2,787,047 of 11,677,220, `host` 2,607,954; 0 underruns; 0 unknown dispatches.
- Seen for later: 5.6 M instructions interpreted, 5.0 M of them at 0x800102FC (TOMBRAID.EXE below 0x80015800, where the runtime still compares with the loader's
  bytes: `text_native_blocked` 1,026,802). To be cured before any speed figure.

## Commands

Heavy jobs go to the Mac minis through `shared/pool.py <kind> <folder> tr1-... '<command>'` (rules C66, C69, C71), not run on this Mac. Debug port 4476. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh tombraider1-gen tools/run/generate.sh
tools/heavy_lock.sh tombraider1-build tools/run/build.sh
tools/heavy_lock.sh tombraider1-first tools/run/run.sh build-release tools/run/first_run.py
```
