# Tomb Raider (USA (NTSC)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 57 tracks, 56 of them CD audio.
- Track 1: 343,417,872 bytes, MD5 786a284ef28e71336debce138e5376ae, SHA-1 204a8f248ef4b8a8ab0571b49427269938fd6a5f, CRC-32 93f4f732.
- Serial SLUS-00152, volume TOMBRAIDER. Program SLUS_001.52: load 0x80010000, entry 0x80013D6C, size 0x5800.

## Code

To be studied: other code files (`tools/study/scan_code.py`), overlays and their load addresses, frame step, pads.

- Overlays known ahead go in `aot/overlays.json` (psxrecomp docs/AOT_SHARDING.md); the build takes it when it is there.
- When one loads below 0x80015800, the end of the program, `[runtime] overlay_region_floor` in `game.toml` has to be lowered to its address.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4476. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh tombraider1-gen tools/run/generate.sh
tools/heavy_lock.sh tombraider1-build tools/run/build.sh
tools/heavy_lock.sh tombraider1-first tools/run/run.sh build-release tools/run/first_run.py
```
