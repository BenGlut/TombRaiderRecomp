# Tomb Raider Recompiled

Tomb Raider for the PlayStation (USA (NTSC), disc SLUS-00152), translated to native code for macOS, Windows and Linux with
[psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp).

**Early work: there is nothing to download, and the game was not started yet.** [NOTES.md](NOTES.md) says what is known.

You need your own copy of the game. No code, picture or sound from the disc is stored here: the game is built on your computer from your
own disc image, a `.cue` file with **all** its 57 `.bin` files (the music is on 56 of them).

## Build from source (not tested yet)

```bash
git clone --recursive <this repository>
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc.cue"
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Tomb_Raider
```

It needs a C and C++ compiler, CMake, Ninja and Python 3.11 or newer.

Unofficial fan project. Tomb Raider belongs to its owners. Licence: [LICENSE](LICENSE).
