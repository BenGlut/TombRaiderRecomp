#!/usr/bin/env python3
"""tr1_hdpack.py - make an HD texture pack for Tomb Raider (PS1, 1996, USA) from your own disc. Python 3, standard library only.

  tr1_hdpack.py <disc.cue | disc.bin> --out <pack dir> [--ai [<Real-ESRGAN dir>]] [--gpu N] [--jobs N]

The launcher runs it for you: Mods page, "HD Textures (from your disc)". This is the command line version.
Every texture of the level files is made 4 times larger. Keep the pack on your machine: it is made from the game's artwork. This tool contains
no game data. The two passes are explained in dualpass.py; pass 2 (--ai) needs a graphics card, pass 1 alone works without one."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tr1_textures as t
import dualpass as d
VERSION = 2      # raise it when the pictures or the pack's settings change: the launcher then makes the pack again
CONFIG = 'MaxVRAMWriteSplits: 1024\n'     # the engine's default forgets a page's textures as soon as the game rewrites a part of it

def read(source, only, say):
    found = sorted(t.textures(t.Disc(source), lambda i, n: say(.1 + .02 * i / n, 'Reading the disc: %d of %d levels' % (i, n))).items()); arts = []; names = []
    drawn = {}                                             # the levels share most drawings: one picture to make, several names
    for name, (w, h, semi, col) in found[::int(only or 1)]:
        n = drawn.get((w, h, tuple(col)))
        if n is None:
            pal = sorted(set(col)); at = {c: i for i, c in enumerate(pal)}
            n = drawn[w, h, tuple(col)] = len(arts); arts.append(d.texture(w, h, [at[c] for c in col], pal))
        names.append((name, n, None, semi))
    return arts, names

TOOL = d.Tool('Tomb Raider', 'tr1_hdpack.py', VERSION, 'replacements', read, __doc__, only=('--every', 'one texture in N, for a test'), few=500, config=CONFIG)
if __name__ == '__main__':
    d.run(TOOL)
