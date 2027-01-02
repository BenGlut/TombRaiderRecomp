<h1 align="center">Tomb Raider Recompiled</h1>

<p align="center">
  <b>The 1996 PlayStation adventure, running as a native program on your computer.</b><br>
  The music of the disc, HD textures made on your computer, no BIOS to find. Built from <i>your own</i> disc.
</p>

<p align="center">
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/tomb-raider/"><img src="docs/readme/site.svg" width="460" alt="Visit the game page: videos, features and install guide"></a>
</p>

<p align="center">
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/tomb-raider/install/macos/"><img src="docs/readme/macos.svg" height="44" alt="Install on macOS"></a>
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/tomb-raider/install/windows/"><img src="docs/readme/windows.svg" height="44" alt="Install on Windows"></a>
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/tomb-raider/install/linux/"><img src="docs/readme/linux.svg" height="44" alt="Install on Linux"></a>
  <a href="https://discord.gg/Ad9BwSzctP"><img src="docs/readme/discord.svg" height="44" alt="Join the Discord"></a>
</p>

<p align="center">
  <a href="https://github.com/BenGlut/TombRaiderRecomp/releases/latest"><img src="https://img.shields.io/github/v/release/BenGlut/TombRaiderRecomp?label=version&color=2f9fe0" alt="Latest version"></a>
  <a href="https://github.com/BenGlut/TombRaiderRecomp/releases"><img src="https://img.shields.io/github/downloads/BenGlut/TombRaiderRecomp/total?color=555" alt="Downloads"></a>
</p>

<p align="center">
  <img src="docs/readme/hero.webp" alt="Lara runs through the snow of the Caves, guns drawn" width="760">
</p>

<p align="center"><sub>Recorded from this port, played by a script: every picture of the game, 4x the resolution of the console, HD textures on.</sub></p>

<div align="center">

| <img src="docs/readme/start.svg" width="36" height="36" alt=""> | <img src="docs/readme/hd.svg" width="36" height="36" alt=""> | <img src="docs/readme/resolution.svg" width="36" height="36" alt=""> | <img src="docs/readme/played.svg" width="36" height="36" alt=""> |
|:---:|:---:|:---:|:---:|
| **No BIOS to find** | **HD textures** | **High resolution** | **Music from your disc** |

</div>

<p align="center">
  The guide in your language:
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/tomb-raider/">English</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/fr/games/tomb-raider/">Français</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/de/games/tomb-raider/">Deutsch</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/es/games/tomb-raider/">Español</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/it/games/tomb-raider/">Italiano</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/pt/games/tomb-raider/">Português</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/pl/games/tomb-raider/">Polski</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/ru/games/tomb-raider/">Русский</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/zh/games/tomb-raider/">中文</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/ja/games/tomb-raider/">日本語</a>
</p>

> [!IMPORTANT]
> **You need your own copy of the game.** This project contains no game code or data from the disc. The game is built on your computer from your
> disc image.

## Contents

- [What it looks like](#what-it-looks-like)
- [What works](#what-works)
- [Play in four steps](#play-in-four-steps)
- [Controls](#controls)
- [Troubleshooting](#troubleshooting)
- For developers: [build from source](#build-from-source), [framework](#framework), [repository layout](#repository-layout)
- [Credits](#credits), [license](#license) and [legal](#legal)

## What it looks like

| | | |
|:---:|:---:|:---:|
| <img src="docs/screenshots/title.jpg" alt="The title screen and its ring menu"> | <img src="docs/screenshots/caves-start.jpg" alt="Lara at the start of the Caves"> | <img src="docs/screenshots/caves-run.jpg" alt="Lara runs through the snow towards a doorway"> |
| <img src="docs/screenshots/caves-hall.jpg" alt="A long hall of the Caves, guns drawn"> | <img src="docs/screenshots/statistics.jpg" alt="The statistics shown at the end of the Caves"> | <img src="docs/screenshots/caves-icicles.jpg" alt="Lara under icicles, before a stone arch"> |

<p align="center"><sub>Pictures from this port, played by a script. The four of the Caves in play: 4x the resolution of the console, HD textures on.</sub></p>

## What works

| | | |
|---|---|---|
| <img src="docs/readme/i-played.svg" width="24" height="24" alt=""> | **Levels** | The first level, the Caves, starts and is explored; its end screen, the save offered there and the next level, City of Vilcabamba, follow. The script did not walk the whole level: it was moved to the exit. Levels 3, 4, 7 and 9 were reached by a write in memory and drawn, not played. The rest of the game is not tested |
| <img src="docs/readme/i-played.svg" width="24" height="24" alt=""> | **Speed** | 20 minutes of play in the Caves from the kit, by a script that keeps Lara moving around one spot, on a Mac mini M4: 60.00 pictures a second sent to the screen, 59.99 in the slowest minute, no gap in the sound (silent test device; that spot has no music, so sound was heard for 61 s). The game itself draws up to 30 new pictures a second, as on the console |
| <img src="docs/readme/i-start.svg" width="24" height="24" alt=""> | **Sound** | Music from the disc's own tracks and sound effects |
| <img src="docs/readme/i-adds.svg" width="24" height="24" alt=""> | **Memory card** | A game saved at a save crystal and at the end of a level, then loaded after a restart, also from the title menu |
| <img src="docs/readme/i-hd.svg" width="24" height="24" alt=""> | **HD textures** | On by the launcher's switch: the textures of the levels (under water too), of the cut scenes and of the title, loading and end screens, four times larger, made on your computer before the next start (about 10 minutes and 1.8 GB on a Mac mini M4). Of the textured draws, 79 % are replaced in the Caves and 66 to 78 % in levels 3, 4, 7 and 9; most of the rest are faces in one flat colour. The water bubbles and a few water tints keep their original pictures. The second pass gives the grain of the snow soft marks that the original does not have |
| <img src="docs/readme/i-disc.svg" width="24" height="24" alt=""> | **BIOS** | None to find: the free OpenBIOS is built in |

This is an **early version**. A script played it on macOS (Apple Silicon); no person has played it yet, and a real
controller is not tested. On a Windows 11 PC (Core i5-6500, Intel HD Graphics 530) a script built the 0.3.0 kit and started the game; with the
0.1.0 kit it ran Lara through the start of the Caves; speed and sound were not measured there. On Linux: installed from the kit on a fresh Ubuntu 24.04 (x86-64) with the packages below; the game starts. Speed,
sound and a graphics card were not tested there. [NOTES.md](NOTES.md) has every check with its figures. Tell us how far you get:
[open an issue](https://github.com/BenGlut/TombRaiderRecomp/issues) with your system and the place in the game.

## Play in four steps

### 1. Download the game for your system

Unzip the kit of your system from the [latest release page](https://github.com/BenGlut/TombRaiderRecomp/releases/latest) into a folder of its
own, for example `Documents/TombRaider`: `…-macos-arm64.zip` (Apple Silicon), `…-windows-x64.zip` (Windows 10 or 11) or `…-linux-x64.zip`.

### 2. Have your disc image ready

You need the **American disc, SLUS-00152** (the last pressing; its usual name is `Tomb Raider (USA) (Rev 6)`), as a `.cue` file with **all 57 `.bin` files** beside it. Tracks 2 to 57
are the music: if one is missing, the disc is refused. To make an image from your own disc, use
[redumper](https://github.com/superg/redumper) with a CD drive.

### 3. Install the build tools (once)

The game is compiled on your computer, so it needs a C compiler and a few tools.

| System | What to do |
|---|---|
| **macOS** | Open **Terminal** and run the two lines below. The first one opens an Apple installer: click *Install*. The second needs [Homebrew](https://brew.sh). |
| **Windows** | Nothing: the kit fetches its own tools. |
| **Linux** | A compiler, CMake, Ninja, Python 3.11 or newer and some libraries: the Ubuntu 24.04 command below installs them. On another system, install the same packages under the names they have there. |

```bash
xcode-select --install
```

```bash
brew install cmake ninja python
```

**Ubuntu 24.04:**

```bash
sudo apt install build-essential cmake ninja-build pkg-config python3 zlib1g-dev \
  libgl1-mesa-dev libopengl0 libx11-dev libxext-dev libxrandr-dev libxcursor-dev \
  libxfixes-dev libxi-dev libxss-dev libxtst-dev libxkbcommon-dev libwayland-dev \
  wayland-protocols libdecor-0-dev libasound2-dev libpulse-dev libudev-dev
```

### 4. Start the game and let it build itself

1. In the folder you unzipped, open **`Tomb_Raider`** (`Tomb_Raider.exe` on Windows).
2. In the setup window, click **Browse Disc** and choose your `.cue` file. Leave the BIOS as it is.
3. Click **Generate & rebuild…** and wait: about 2 to 4 minutes on an Apple Silicon Mac. The game is built on your computer.
4. The launcher opens by itself. Click **Confirm BIOS and Disc**, then **▶ PLAY**.

Your saves are the memory card files in the folder you unzipped: in **`saves`**, or in **`build-release/saves`** if you changed settings in the
setup window. Keep a copy of them before you change version.

**To update:** close the game, unzip the new kit over the same folder and replace the files, then open **`Tomb_Raider`**: the window names the
version it found. Click **Generate & rebuild** again; it compiles the whole game again (some minutes). Your memory cards, save states and settings
stay, and the HD pack is made again at the next start if the new version changed it. If you moved or renamed the folder after installing it, unzip
into a new one.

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

<!-- retcomm-readme-raid -->
---

<p align="center">
  <sub><b>R.A.I.D. — Retro AI Development</b> · a Discord for AI-assisted retro reverse-engineering, decomp &amp; recomp</sub>
</p>

<p align="center">
  <a href="https://discord.gg/Ad9BwSzctP"><img src=".github/raid-discord.png" alt="Join the Retro AI Development (R.A.I.D.) Discord" width="200"></a>
</p>
<!-- /retcomm-readme-raid -->
