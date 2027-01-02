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

- `aot/overlays.json`: MAIN.EXE and TOMBRAID.EXE compiled ahead (method `fixed_address_extents`, code only; the three programs in `generic_exclude_files`; `psx_exe` fails the audit on the strings between functions).
- `[runtime] overlay_region_floor = "0x10000"` in `game.toml`, since TOMBRAID.EXE loads below the loader's end (0x80015800).
- Frame step, pads, video standard at run time: not studied.

## First run (2026-12-28, SKYNET, `tools/run/first_run.py`, hidden window, OpenBIOS)

- Generate, build and start work with MAIN.EXE and TOMBRAID.EXE compiled ahead (4 code extents). Seen: Eidos logo, the title with Lara, the main menu ring and its passport on "Start Game".
- 185 s, 60.2 VBlanks a second (debug run, not a speed measure); 0 unknown dispatches; interpreter 3.9 M instructions in 8,024 blocks, against 4.9 M static hits.
- Not seen yet: a level, sound, music, saves. `present_shot` wrote no file for 16 of 39 pictures, so a route uses `screenshot_file`.

## Black screen after Start Game: psxrecomp's GetlocP (2026-12-28)

- TOMBRAID.EXE's music code (state at `gp+10372`, around 0x800593B4-0x80059640): SeekP to the track, then GetlocP until it answers that track with index 0
  ten times, and only then Play. psxrecomp answered track 1, index 1 whenever the drive was stopped: the game waited for ever.
- Fixed in the engine: `psxrecomp` kit-common-next 042dc5e (pinned), test `test_cdrom_getlocp_track`.
- Proven the same day (SKYNET, a blind CROSS route, debug run): film, loading screen, then Caves with Lara; CD state 0x82 (playing) over at least samples 31-49;
  audio taps `cd_in` 3,633,053 audible frames of 7,113,620, `spu_out` 2,787,047 of 11,677,220, `host` 2,607,954; 0 underruns; 0 unknown dispatches.
- Seen for later: 5.6 M instructions interpreted, 5.0 M of them at 0x800102FC (TOMBRAID.EXE below 0x80015800, where the runtime still compares with the loader's
  bytes: `text_native_blocked` 1,026,802). To be cured before any speed figure.

## Save and load (2026-12-28, SKYNET, engine 042dc5e, `tools/run/caves.sh`, hidden window, debug run)

- New Game, Caves; Lara is then moved by a memory write before the save crystal (room 20; a shortcut of the test, not the player's walk) and saves through the
  game's own dialog: the card holds `BASLUS-00152TOMBRAID`. After a new start, the in-level passport's Load Game brings her back to that spot.
- Sound, 30 s of play each (audible 44.1 kHz frames, of about 1.33 M): at the start `spu_out` 392,214, `cd_in` 661,689, `host` 378,089; after the save 150,024,
  261,540, 144,695; 0 underruns. CD state 0x82.
- After the load, Lara standing still: silence, the CD is not playing (0x02, `cd_in` 0 frames). Drawing and firing the pistols is heard (`spu_out` 119,755).
  Read as the game's own design (inference, not compared with a console): the Caves music at the start is track 5 (120 s), and only floor triggers start tracks
  (code around 0x80021A20); none lies at the crystal.
- 0 unknown dispatches; 35 and 29 instructions interpreted. These runs reused what earlier runs had compiled on that machine: a first run on a clean one is not
  measured, so the interpreted zone below the loader's end is not closed.
- Loading from the title menu, and the walk to the crystal by hand, are not tested.
- One frame shows a black rectangle at the lower left with the pistols drawn (`caves-load/018-guns.png`): a missing polygon or a fault, not compared.

## Faces the reader missed (found on level 9, 2026-12-29)

A level's table of faces (a u32 count, then 16-byte records) opens with hundreds of faces of one colour, mixed with real ones, and holds faces of kind 2
(added light). Both broke the run that tables() follows, so the first textures of the table, walls among them, had no picture: level 9 showed 20 % of
its draws in HD. Checked against every counted table found (20 files): no face missed now. tools/study/unmatched.py sorts a level's dumps; a dumped name
is the union of the rectangles of one palette, so read it with the pack's rectangles, not as one texture.

## Dithering (rule C92, 2026-12-29)

Compared with the debug command `dithering` (levels.py, shots `Lxx-dither-0/1/2`), HD on, 4x. "on" (1) is a checkerboard on the snow of the Caves and on
the walls under water (level 9); "fine" (2) still shows dots in dark walls; "off" (0) is clean, no bands seen. game.toml: `dithering = "off"`.

The HD pack's version is VERSION in tr1_hdpack.py, read by CMakeLists.txt. It was written twice until 6857810: the pack was then made again at every
start (about 11 minutes on a Mac mini M4).

## Commands

Heavy jobs go to the Mac minis through `shared/pool.py <kind> <folder> tr1-... '<command>'` (rules C66, C69, C71), not run on this Mac. Debug port 4476. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh tombraider1-gen tools/run/generate.sh
tools/heavy_lock.sh tombraider1-build tools/run/build.sh
tools/heavy_lock.sh tombraider1-first tools/run/run.sh build-release tools/run/first_run.py
tools/heavy_lock.sh tombraider1-route tools/run/caves.sh
```

## HD textures (DualPass, C73)

A level file holds 13 pages of 4bpp textures (256x256, uploaded raw), then 1024 palettes of 16 colours; faces and sprites are 16-byte records
(tools/assets/tr1_textures.py). tools/assets/tr1_hdpack.py makes the pack from the player's disc: 14,530 names, 6,540 drawings, 698 MB, 102 s on
SKYNET (M6). The mod tr1.hd-textures makes it before the start and loads it.

Measured in the Caves (tools/run/hd.sh, 30 s standing at the start): 426,022 of 582,705 texture draws replaced, 73.1 %, unknown code 0,
sound underruns 0. In one frame's polygons (tools/study/prims.py, 912 textured): 637 (69.8 %) inside a rectangle of the pack, 257 (28.2 %) use a
single texel as a flat colour (palettes 244-246: nothing to redraw), 18 (2.0 %) from pages or palettes outside the level's. Not checked: other
levels, the title and inventory screens.
Not read: MENU.FF (the start menu that advertises other games, MDEC pictures decoded by the console) and CACKLOGO.RAW (a logo).

Look at 4x (tools/run/hd_look.sh, two views at the start of the Caves, one run with the pack and one without; 28,397 and 53,376 draws replaced
over 120 VBlanks with it, 0 without): no seam seen between tiles; footprints and ice come out smoother; the AI pass turns the grain of the snow into
soft leaf-like marks that the original does not have. The tool is the common one (hdtool/dualpass.py, no setting for grain): not changed here.
Switching the pack on or off during a game replaces nothing until the level uploads its textures again.

Scene by scene (tools/run/hd_scenes.sh, docs/hd-coverage.json, applied / textured draws): films at the start 0 %, title with ring and passport
7.8 % (its background is a full screen picture), Caves standing 73.1 %, inventory 28.8 % (behind it, the screen of the game again), Caves running
and firing 82.2 %. Unknown code 0, sound underruns 0.

Since 0.1.0 (work-0.2.0, 2026-12-29), read too:
- Water. Under water the game asks for the same rectangle with the palette 512 further on (the second half of the palettes is the first, tinted).
  The pack names both: 31,104 names, 14 s to read. Level 7 went from 1,748 of 278,731 draws replaced to 173,399 of 278,743; level 9 from 3,946 of
  173,144 to 34,469 of 173,132.
- Cutscenes: CUT1-4.PSX (no sound bank: 8 zero bytes).
- Full screens DELDATA/*.RAW (RNC method 2, tools/assets/rnc.py): 384x256 of 15 bits, sent from their 9th line plus 8 empty lines, drawn as a texture
  of 16 bits in two pieces, 256 and 128 dots wide: the pack names both.
- The second piece needed the engine: the pictures sit at the right edge of video memory, the page of the 128 dot piece hangs over it, and the
  matcher refused such a page (engine branch tr1-wide-picture-20261229, 78f7830, test `edge_page`). Title: right strip 0.53 mean difference with
  and without the pack before, 2.67 after; no seam seen.
- Under water, HD and original are equally bright: the mean of eight pictures of level 7, 16 VBlanks apart, is 58.6 / 118.5 / 92.6 with the pack and
  59.3 / 119.7 / 93.5 without (the light moves: single pictures range from 52 to 67 in red both ways).

Every level: tools/run/levels.py <n> writes the level number (0x80087668) one short and puts Lara on the Caves' finish square; `levels.py dump` walks
the screens from the start. Run them with `LEVELS="7 dump" tools/run/kit.sh <kit.zip> <folder>`.

## The 0.2.0 proofs (2026-12-29, scripts on a Mac mini M4, kit of d46f47c)

- Update over 0.1.0 (`UPDATE=<0.1.0 zip> tools/run/kit.sh`): "This folder holds version 0.1.0. Click Generate & rebuild to update to 0.2.0"; the game
  running is 0.2.0 709 s after that opening (rebuild and new pack); the save loads; 2,398,583 of 3,047,872 draws in HD.
- Fresh install, `SOAK=20`: set up and started 188 s after unzip; the HD opening 601 s (the pack is made); 20.0 minutes, 60.00 pictures a second,
  slowest minute 59.99, 0 sound gaps, 0 unknown dispatches.
- The same, run again with the test of rule C98 (Lara's life and place read every half minute): played 20.0 of 20.0 minutes, 0 deaths, sound heard
  61 s, 60.00 a second, slowest minute 59.99, 0 sound gaps. One picture every two minutes looked at: alive and in the level in all. The 0.1.0 test
  of 30 minutes, same spot: its minute lines show a new place each minute (heard 88 s); its pictures were not kept.
- `LEVELS="9 3 4 7"`: level 9 115,230 of 173,684 draws in HD (20 % before the face reader was fixed), level 3 129,644 of 184,680, level 4 131,673 of
  187,538, level 7 215,664 of 277,804; 0 decode evictions, 0 unknown dispatches. Sound underruns over the whole script run: 0, 1, 1, 1.
- What stays native: of 34,314 textures that the reader finds, all are in the pack. The level dumps' names absent from the pack are joins of packed
  faces (checked on the disc), except four pictures whose palette as drawn matches no level file byte for byte although its visible colours do (bubble:
  palettes 86 or 332; water tints: 548 and 598): the game changes some entries at run time. Done in 0.3.0: on the visible entries they equal the disc's palettes 88, 86, 582, 548 and 519, so the pack
  names the five hashes as the game asks for them (tools/assets/tr1_textures.py, RUNTIME), 161 names over all levels.
- Half size copies for far surfaces (Tomb Raider II has them at 128 + u/2, 128 + v/2): not here. 11 of 584, 6 of 523 and 10 of 563 rectangles of
  levels 1, 2 and 7A resemble their would-be copy, and the level dumps ask for no such name (checked 2027-01-02).

## The 0.3.0 proofs (2027-01-02, kit of 1856e1c, engine 1acccd5c)

- BB8 (M4), `UPDATE=<0.2.0 zip> SOAK=2 tools/run/kit.sh` (0.2.0 kit built again from its tag): same route 2,403,627 of 3,052,893 draws in HD before,
  2,401,187 of 3,057,053 after; pack 34,314 -> 34,453; setup 176 s, old HD opening 563 s, update and new pack 647 s; 2.0 minutes, slowest minute
  59.99, 0 sound gaps, 0 underruns; after a state load 364,113 of 427,407 draws replaced.
- Same folder: New Game, CD music audible (661,689 samples of 30 s), 1 underrun at the start; level 7 216,384 of 278,724, level 9 115,266 of 173,730
  (as 0.2.0: the new water pictures are not in these 10 s views). The bubble and tint pictures of the pack were looked at: right.
- The three kits hold no memory card nor save state (the engine's test sources are there).
- Windows (R2D2): built by `win_build.sh` (generate 118 s, build 155 s), started, title screens seen. GitHub's smoke test passed.
- Linux (JARVIS): built in 603 s from a fresh Ubuntu 24.04, played to frame 6539, 100 % of instructions native (26 interpreted). The shared script
  says "runs slowly, its code is not compiled" and exits 1 for a game with nothing to compile while it runs. Give it `CLICK_Y=781` for this window.

## The 0.2.0 film take (2026-12-29, tools/run/take.sh)

On BB8, `hero/take-0.2.0/` (not in git): `hd/` and `original/` f0000-f0449 (1280x720, same play), `sound.wav` (30 s), 8 `stills/`, `take.txt`.

## The 0.1.0 proofs (2026-12-28, scripts on a Mac mini M6)

- Title, Load Game (tools/run/title.py): the passport's Load Game lists Caves and City of Vilcabamba and loads the save made at the end of the Caves
  (pictures looked at; the script's own assertion expects a save made in the Caves).
- End of the Caves (tools/run/end.py): Lara is moved to the finish square by a memory write; the statistics, the save screen, the loading and City of
  Vilcabamba follow.
- Film (tools/run/film.sh): 30 s from New Game, 4x, HD textures, 900 pictures, sound of the same play, unknown code 0.
- The long test (`tools/run/kit.sh`, kit of bce1983, alone on a Mac mini M4): set up by the launcher's buttons, saved, loaded after a restart, then 30.0 minutes in the Caves: 108,000 VBlanks, 60.00 a
  second, slowest minute 59.99, 0 sound gaps (`host` read 5,730,796 audible samples of the whole run), 0 unknown code, 29 instructions interpreted. Lara moved in one part of the level all that time.
