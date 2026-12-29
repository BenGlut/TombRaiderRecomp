#!/usr/bin/env python3
"""levels.py <level>: go to any level from a new game and look at it. level = the game's own number: 0 Lara's Home, 1 Caves, ... 15 the Great Pyramid.
The way there is a shortcut of the test, two memory writes in the Caves: the current level is set to the one before the wanted one, then Lara is put
on the Caves' finish square; the statistics, the film or cut scene and the loading then run as in play. Judge the pictures. Says how many draws the
HD pack replaced over 10 s of standing still. Addresses: USA Rev 6 (SLUS-00152). One run of the game per level (kit.sh with LEVELS).
levels.py dump: the screens from the start to the first level, one press at a time. The first title screen also writes down the textures it draws (the
pack's dumps) and takes one picture with the pack off."""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
from rooms import Level
LARA, START = 0x80176844, (75264, 3072, 3584)
CURRENT = 0x80087668                                    # the level being played; the loader reads the file name of this number
def current(): return struct.unpack('<i', ram(CURRENT, 4))[0]
def poke(address, data):
    for i, v in enumerate(data): call('write_ram', addr=hex(address + i), val=hex(v))
def counts(): h = call('hd_textures'); return h.get('applied_draws', 0), h.get('draw_queries', 0)

def drawn(n):                                           # textured draws over n VBlanks: (replaced, asked); films ask for none
    a = counts(); frames(n); b = counts(); return b[0] - a[0], b[1] - a[1]
def written(): call('hd_textures', dump=1); frames(120); call('hd_textures', dump=0); frames(60)    # names and pictures of what is drawn now

if sys.argv[1] == 'dump':                               # CROSS from screen to screen: the advertisement, the title, the passport, the loading
    call('turbo', enabled=1); frames(600); call('turbo', enabled=0); compared = False
    for k in range(8):
        frames(300); replaced, asked = drawn(300)
        say(f'dump screen {k}: level number {current()}, HD draws replaced {replaced} of {asked} over 5 s'); shot(f'screen-{k}')
        if asked and current() == 20 and not compared:    # the title, once: after the pack is off, nothing is replaced until textures are sent again
            compared = written() or True; call('hd_textures', replacements=0); frames(60); shot(f'screen-{k}-original'); call('hd_textures', replacements=1); frames(60)
        press('CROSS', hold=8, after=0)
    report(); print('ROUTE OK'); sys.exit(0)
want = int(sys.argv[1]); name = f'L{want:02d}'
call('turbo', enabled=1); frames(1800)
reach('caves', lambda: struct.unpack('<iii', ram(LARA, 12)) == START, keys='CROSS', limit=300, every=60, patience=300)
call('turbo', enabled=0); frames(300)
if current() != 1: fail(f'the level number in memory is {current()} in the Caves, not 1')
if want != 1:
    x, y, z, room = Level().finish()[0]
    poke(CURRENT, struct.pack('<i', want - 1))
    for _ in range(4): poke(LARA, struct.pack('<iii', x, y, z)); poke(LARA - 24, struct.pack('<h', room))
    seen = []
    for k in range(40):
        frames(420); now = current()
        if now == want: break
        if now not in seen or now >= 16:
            if now not in seen: seen.append(now)
            shot(f'{name}-on-the-way-{now}')
        press('CROSS', hold=8, after=0)
    else: fail(f'level {want} never came: the level number is {current()}')
    say(name, 'asked for after', k, 'waits; numbers seen on the way', seen)
    call('turbo', enabled=1); frames(2400); call('turbo', enabled=0); frames(300)
before = call('hd_textures')
say(name, 'level number', current(), 'HD draws replaced %d of %d over 10 s' % drawn(600))
after = call('hd_textures')                             # matched: the pack has a picture; ready: it was there in time; applied: drawn
say(name, 'counts', ' '.join('%s %d' % (k, after.get(k, 0) - before.get(k, 0)) for k in ('draw_queries', 'matched_draws', 'ready_draws', 'applied_draws', 'decode_evictions')),
    'decoded MiB %d' % (after.get('decoded_bytes', 0) >> 20))
def lights(kind):                                       # under water the light moves: a picture is judged against several of them
    for k in range(8): shot(f'{name}-{kind}-{k}'); frames(16)
shot(f'{name}-start'); lights('hd')
for mode in (0, 1, 2): call('dithering', mode=mode); frames(16); shot(f'{name}-dither-{mode}')        # rule C92
written()
call('hd_textures', replacements=0); frames(60); lights('original')    # back on, nothing is replaced until the level sends its textures again
report()
print('ROUTE OK')
