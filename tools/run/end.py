#!/usr/bin/env python3
"""end.py: the end of the first level. New Game to the Caves; Lara is moved onto the level's finish square (a shortcut of the test: a memory write,
the square read from the disc by rooms.py), then the pad goes on: the level's statistics, the loading, the next level. Judge the pictures."""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
from rooms import Level
LARA = 0x80176844
def pos(): return struct.unpack('<iii', ram(LARA, 12))
def poke(address, data):
    for i, v in enumerate(data): call('write_ram', addr=hex(address + i), val=hex(v))
x, y, z, room = Level().finish()[0]
call('turbo', enabled=1); frames(1800)
reach('caves', lambda: pos() == (75264, 3072, 3584), keys='CROSS', limit=300, every=60, patience=300)
call('turbo', enabled=0); frames(300)
for _ in range(4): poke(LARA, struct.pack('<iii', x, y, z)); poke(LARA - 24, struct.pack('<h', room))
frames(120); shot('on-the-square'); frames(600); shot('after-10s')
for k in range(1, 9): press('CROSS', hold=8, after=420); shot(f'cross-{k}')
call('turbo', enabled=1); frames(1200); call('turbo', enabled=0)
shot('next'); press('UP', hold=90, after=30); shot('next-walked')
report(); print('ROUTE OK')
