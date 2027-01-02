# Changelog

Newest first. Versions follow `0.MINOR.PATCH`: MINOR for something new for the player, PATCH for corrections only.

## 0.3.0 (2027-01-02)

- HD textures stay after a save state is loaded: the original pictures came back until the next level load.
- HD water bubbles and tinted water, drawn by the game with palettes it changes.
- The shared engine of our latest ports.
- The kits no longer carry the memory card files of the engine's own tests.
- The HD pack is made again at the next start with the switch on.

## 0.2.0 (2026-12-29)

- HD textures under water too: the game draws a tinted copy of each texture there, which the pack lacked.
- HD title, loading, credits and end screens, to their right edge (a fix in the engine).
- HD textures in the cut scenes.
- HD on walls and lights that had stayed native: the first textures of each level's table were not read.
- The console's dot pattern (dithering) is off: it showed as a checkerboard. It can be turned on again in the settings.
- The HD pack is made again at the next start with the switch on. It is larger: 34,314 pictures, about 1.8 GB and 10 minutes on a Mac mini M4.
- A new kit unzipped over an older folder now asks for Generate & rebuild; the older game would have started without a word.

## 0.1.0 (2026-12-28)

- The game builds from your disc and starts with the OpenBIOS of the kit.
- CD music plays: psxrecomp answers GetlocP with the right track (the screen stayed black after Start Game).
- A game saved at a save crystal, or at the end of a level, is loaded after a restart, also from the title menu.
- HD textures of the levels made from your disc, on the launcher's switch.
- Tested by a script on macOS (Apple Silicon): the Caves, the end of the level and the start of the next one. Not tested: the rest of the game,
  Windows, Linux, a real controller.

## 0.0.1 - not released

- Project folder and settings. Nothing was built or played.
