<h1 align="center">Tomb Raider Recompiled</h1>

<p align="center"><img src="docs/logo.svg" width="420" alt=""></p>

<p align="center">
  <b>The 1996 PlayStation adventure, running as a native program on your computer.</b><br>
  The music of the disc, HD textures made on your computer, no BIOS to find. Built from <i>your own</i> disc.
</p>

> [!IMPORTANT]
> **You need your own copy of the game.** This project contains no game code or data from the disc. The game is built on your computer from your
> disc image.

## Contents

- [What works](#what-works)
- [Play in four steps](#play-in-four-steps)
- [Controls](#controls)
- [Troubleshooting](#troubleshooting)
- For developers: [build from source](#build-from-source), [framework](#framework), [repository layout](#repository-layout)
- [Credits](#credits), [license](#license) and [legal](#legal)

## What works

| | |
|---|---|
| **Levels** | The first level, the Caves, starts and Lara moves, draws her guns and fires. No level was played to its end. The rest of the game is not tested |
| **Sound** | Music from the disc's own tracks and sound effects |
| **Memory card** | A game saved at a save crystal, then loaded after a restart |
| **HD textures** | On by the launcher's switch: the textures of the disc, four times larger, made on your computer before the next start. In the Caves they replace 73 % of the textured draws; most of the rest are plain colours. The AI pass gives the grain of the snow soft marks that the original does not have |
| **BIOS** | None to find: the free OpenBIOS is built in |

This is an **early version**. A script played it on macOS (Apple Silicon); no person has played it yet, and a real controller, Windows, Linux,
the speed over a long play and the kits are not tested yet. [NOTES.md](NOTES.md) has every check with its figures. Tell us how far you get:
[open an issue](https://github.com/BenGlut/TombRaiderRecomp/issues) with your system and the place in the game.

## Play in four steps

### 1. Download the game for your system

Unzip the kit of your system from the [latest release page](https://github.com/BenGlut/TombRaiderRecomp/releases/latest) into a folder of its
own, for example `Documents/TombRaider`: `…-macos-arm64.zip` (Apple Silicon), `…-windows-x64.zip` (Windows 10 or 11) or `…-linux-x64.zip`.

### 2. Have your disc image ready

You need the **American disc, SLUS-00152** (the last pressing, "Rev 6"), as a `.cue` file with **all 57 `.bin` files** beside it. Tracks 2 to 57
are the music: if one is missing, the disc is refused. To make an image from your own disc, use
[redumper](https://github.com/superg/redumper) with a CD drive.

### 3. Install the build tools (once)

The game is compiled on your computer, so it needs a C compiler and a few tools.

| System | What to do |
|---|---|
| **macOS** | Open **Terminal** and run the two lines below. The first one opens an Apple installer: click *Install*. The second needs [Homebrew](https://brew.sh). |
| **Windows** | Nothing: the kit fetches its own tools. |
| **Linux** | Install `cmake`, `ninja`, `python3` (3.11 or newer) and `gcc`/`g++` (or `clang`) from your package manager. |

```bash
xcode-select --install
```

```bash
brew install cmake ninja python
```

### 4. Start the game and let it build itself

1. In the folder you unzipped, open **`Tomb_Raider`** (`Tomb_Raider.exe` on Windows).
2. In the setup window, click **Browse Disc** and choose your `.cue` file. Leave the BIOS as it is.
3. Click **Generate & rebuild…** and wait. The game is built on your computer.
4. The launcher opens by itself. Click **Confirm BIOS and Disc**, then **▶ PLAY**.

Your saves are the memory card files in the folder you unzipped: in **`saves`**, or in **`build-release/saves`** if you changed settings in the
setup window. Keep a copy of them before you change version.

> [!TIP]
> **macOS says the app "cannot be opened" or "is damaged"?** The download is not signed by Apple. In Terminal, run this once on the folder you
> unzipped (adjust the path), then open the game again:
> ```bash
> xattr -dr com.apple.quarantine ~/Documents/TombRaider
> ```

## Controls

The buttons of the original pad, on the keyboard, with the game's first control set:

| Pad | Key | In the game |
|:---:|:---:|---|
| D-pad | Arrow keys | Run, turn, step back |
| Cross | `X` | Action; fire; choose in the menus |
| Square | `Z` | Jump |
| Circle | `S` | Roll |
| Triangle | `A` | Draw or put away the guns |
| L1 / R1 | `Q` / `W` | Look around; walk |
| L2 / R2 | `E` / `R` | Step to the side |
| Select | Right `Shift` | Open the inventory and the save passport |

Every key can be changed in the launcher's **Controller** page. Saving is done at a save crystal.

## Troubleshooting

<details>
<summary><b>The build does not accept my disc</b></summary>

Only the American disc SLUS-00152 is supported. Choose the `.cue` file, not a `.bin`, and keep all 57 `.bin` files in the same folder, with
their names unchanged.
</details>

<details>
<summary><b>"No module named 'tomllib'", or the setup stops at once</b></summary>

Python is too old: it must be 3.11 or newer, and the one that comes with macOS is not. Install a newer one with `brew install python`, then open
the game from a new Terminal window.
</details>

<details>
<summary><b>I switched HD textures on during a game and nothing changed</b></summary>

The textures are taken when a level loads: load your save again, or restart the game.
</details>

<details>
<summary><b>Still stuck?</b></summary>

[Open an issue](https://github.com/BenGlut/TombRaiderRecomp/issues) with your system, the step where it stops and the last lines shown in the
terminal.
</details>

## Build from source

The kit is the simple way to play. To work on the project, with the tools of step 3:

```bash
git clone --recursive https://github.com/BenGlut/TombRaiderRecomp
```

```bash
cd TombRaiderRecomp
```

```bash
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc.cue"
```

```bash
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Tomb_Raider
```

## Framework

The game's MIPS code is translated to C ahead of time by [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp), then compiled for your
computer. The launcher is [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui). [NOTES.md](NOTES.md) explains the disc, the code, the
saves and the textures.

## Repository layout

| Path | Contents |
|---|---|
| `game.toml`, `aot/`, `seeds/` | Configuration of the game and list of its functions |
| `mods/` | The HD textures switch |
| `tools/` | Checks, the scripts that play the game, the texture maker |
| `packaging/`, `scripts/` | How the kits are made |
| `psxrecomp/`, `recomp-ui/` | Framework submodules |
| [`NOTES.md`](NOTES.md) | How the game works and what was tested |

## Credits

- **[psxrecomp and recomp-ui](https://github.com/RetroPortingToolKit)**: the recompiler, the runtime and the launcher.
- **[OpenBIOS](https://github.com/grumpycoders/pcsx-redux/tree/main/src/mips/openbios)** of the PCSX-Redux project (MIT): the free PlayStation BIOS.
- **[TRosettaStone](https://opentomb.github.io/TRosettaStone3/trosettastone.html)**: the community's description of the level files; the reading of
  the textures follows it.
- **[OpenLara](https://github.com/XProger/OpenLara)** and **[TRX](https://github.com/LostArtefacts/TRX)** studied and rebuilt this game before;
  none of their code is used here.

## License

[PolyForm Noncommercial 1.0.0](LICENSE) for this project's own work. The submodules keep their own licenses.

## Legal

This is an unofficial fan project, not affiliated with or endorsed by the owners of Tomb Raider. Names and pictures belong to their owners.
No game data is distributed here: use a disc you own, and keep the built game for yourself.
